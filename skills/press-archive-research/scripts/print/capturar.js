#!/usr/bin/env node
// Uso: node capturar.js <URL | arquivo.html> [--saida pasta] [--altura-max 4000] [--seletor "h1.titulo"]
// Print de materia em formato celular (360x640 @3x = 1080x1920). Nao contorna paywall, login nem captcha.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { pathToFileURL } = require('url');

const args = process.argv.slice(2), opt = {}; let alvo;
for (let i = 0; i < args.length; i++) args[i].startsWith('--') ? opt[args[i].slice(2)] = args[++i] : alvo = args[i];
if (!alvo) { console.error('Uso: node capturar.js <URL|arquivo.html> [--saida pasta] [--altura-max 4000] [--seletor css]'); process.exit(1); }
const W = 360, H = 640, E = 3;
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const falha = (m, c = 2) => { const e = new Error(m); e.codigo = c; throw e; };

// Roda na pagina: esconde cookies/anuncios sobrepostos; NUNCA esconde paywall/login.
function limpar() {
  const txt = e => (e.innerText || '').toLowerCase();
  const rot = e => ((e.id || '') + ' ' + (e.getAttribute('class') || '') + ' ' + (e.getAttribute('aria-label') || '')).toLowerCase();
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 5 && r.height > 5 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0; };
  const rePay = /paywall|muro-?pag|barreira|regwall|loginwall/;
  const reTxtPay = /assine (já|agora|para|e )|assinante|exclusivo para|fa[çc]a (seu )?login|cadastre-se para|continue lendo|subscribe to|log in to|sign in to/;
  const reCookie = /cookie|lgpd|consent|gdpr|onetrust|privacidade|privacy/;
  const reAd = /(^|[\s_-])(ads?|adv|advert\w*|banner|publicidade|anuncio|google_ads\w*|adsbygoogle|sticky-?ad|interstitial)([\s_-]|$)/;
  const rePush = /notifica[çc][õo]es|newsletter/;
  const removidos = [], indicios = [];
  for (const s of document.querySelectorAll('script[type="application/ld+json"]'))
    if (/"isAccessibleForFree"\s*:\s*"?false/i.test(s.textContent)) indicios.push('JSON-LD isAccessibleForFree=false');
  for (const e of [...document.querySelectorAll('body *')]) {
    if (!vis(e)) continue;
    const s = getComputedStyle(e), r = e.getBoundingClientRect(), area = r.width * r.height / (innerWidth * innerHeight);
    if (rePay.test(rot(e))) { indicios.push('elemento: ' + rot(e).trim().slice(0, 80)); continue; }
    if (s.position !== 'fixed' && s.position !== 'sticky') continue;
    if (e.querySelector('h1') || e.closest('header') || e.closest('[class*=paywall],[id*=paywall]')) continue;
    const t = txt(e);
    if (reTxtPay.test(t) && area > .2) { indicios.push('camada: ' + t.slice(0, 80)); continue; }
    const tipo = reCookie.test(rot(e)) || (reCookie.test(t) && t.length < 3000) ? 'cookie'
      : reAd.test(rot(e)) || (e.matches('iframe') || e.querySelector('iframe[src*="ads"],ins.adsbygoogle')) ? 'anuncio'
      : rePush.test(t) && t.length < 600 ? 'aviso/newsletter' : null;
    if (tipo) { e.style.setProperty('display', 'none', 'important'); removidos.push({ tipo, elemento: rot(e).trim().slice(0, 80) || e.tagName }); }
  }
  if (!indicios.length) for (const e of [document.documentElement, document.body])
    if (getComputedStyle(e).overflowY === 'hidden') e.style.setProperty('overflow', 'visible', 'important');
  return { removidos, indicios: [...new Set(indicios)] };
}

function extrair(seletor) {
  const meta = (...n) => { for (const k of n) { const m = document.querySelector(`meta[property="${k}"],meta[name="${k}"],meta[itemprop="${k}"]`); if (m?.content) return m.content.trim(); } return null; };
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 20 && r.height > 8 && getComputedStyle(e).visibility !== 'hidden'; };
  let ld = [];
  const anda = o => { if (Array.isArray(o)) o.forEach(anda); else if (o && typeof o === 'object') { ld.push(o); if (o['@graph']) anda(o['@graph']); } };
  for (const s of document.querySelectorAll('script[type="application/ld+json"]')) try { anda(JSON.parse(s.textContent)); } catch {}
  const art = ld.find(o => /Article|NewsArticle|Report/.test(String(o['@type']))) || {};
  const og = meta('og:title') || art.headline || document.title;
  const norm = s => (s || '').toLowerCase().replace(/\s+/g, ' ').trim();
  const cand = [...document.querySelectorAll(seletor || 'h1')].filter(vis).map(e => {
    let p = parseFloat(getComputedStyle(e).fontSize); if (e.closest('article,main')) p += 10;
    if (norm(e.innerText) && norm(og).includes(norm(e.innerText).slice(0, 40))) p += 40; return { e, p };
  }).sort((a, b) => b.p - a.p);
  const h = cand[0]?.e; if (!h) return { erro: 'nenhum h1 visivel; use --seletor' };
  const abs = r => ({ x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height });
  const hr = abs(h.getBoundingClientRect());
  const perto = e => { if (e === h || !vis(e) || e.contains(h) || h.contains(e)) return false; const r = abs(e.getBoundingClientRect()); return r.y > hr.y - 120 && r.y < hr.y + hr.h + 330 && r.h < 260; };
  const depois = e => h.compareDocumentPosition(e) & Node.DOCUMENT_POSITION_FOLLOWING;
  const ach = (q, f = () => true) => [...document.querySelectorAll(q)].filter(perto).find(f);
  const sub = ach('[itemprop=alternativeHeadline],[class*=subtit i],[class*=subhead i],[class*=linha-fina i],[class*=standfirst i],[class*=dek i],[class*=excerpt i]', depois)
    || ach('h2', e => depois(e) && abs(e.getBoundingClientRect()).y < hr.y + hr.h + 60);
  const dt = ach('time,[itemprop=datePublished],[class*=publish i],[class*=date i],[class*=data-pub i]', e => /\d/.test(e.innerText));
  const rs = [h, sub, dt].filter(Boolean).map(e => abs(e.getBoundingClientRect()));
  const y0 = Math.max(0, Math.min(...rs.map(r => r.y)) - 16), y1 = Math.max(...rs.map(r => r.y + r.h)) + 16;
  // Palavras -> linhas (coordenadas reais de renderizacao)
  const pal = [], tw = document.createTreeWalker(h, NodeFilter.SHOW_TEXT); let n;
  while (n = tw.nextNode()) for (const m of n.data.matchAll(/\S+/g)) {
    const g = document.createRange(); g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length);
    const r = g.getClientRects()[0]; if (r && r.width > 1) pal.push({ t: m[0], ...abs(r) });
  }
  const linhas = [];
  for (const p of pal) { const l = linhas.at(-1); if (l && Math.abs(l[0].y - p.y) < p.h * .5) l.push(p); else linhas.push([p]); }
  const coberta = linhas.some(l => { const p = l[0], X = p.x + p.w / 2 - scrollX, Y = p.y + p.h / 2 - scrollY; if (Y < 0 || Y > innerHeight) return false; const e = document.elementFromPoint(X, Y); return e && !h.contains(e) && !e.contains(h); });
  const t = document.querySelector('time[datetime]')?.getAttribute('datetime');
  const datas = [['json-ld', art.datePublished], ['meta', meta('article:published_time', 'datePublished', 'date', 'DC.date')], ['time[datetime]', t], ['texto visivel', dt?.innerText.trim()]].find(d => d[1]) || [null, null];
  const pub = Array.isArray(art.publisher) ? art.publisher[0] : art.publisher;
  return {
    titulo: h.innerText.replace(/\s+/g, ' ').trim(), subtitulo: sub?.innerText.trim() || null, data_visivel: dt?.innerText.trim() || null,
    veiculo: meta('og:site_name') || pub?.name || null, data_publicacao: datas[1], data_origem: datas[0],
    autor: [].concat(art.author || []).map(a => a.name || a).filter(x => typeof x === 'string').join(', ') || meta('author'),
    canonical: document.querySelector('link[rel=canonical]')?.href || null,
    coberta, bloco: { x: 0, y: y0, w: innerWidth, h: y1 - y0 }, linhas, tituloPagina: document.title,
    altura: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)
  };
}

(async () => {
  const local = !/^https?:\/\//i.test(alvo);
  let url = alvo, fonte = null;
  if (local) {
    if (!fs.existsSync(alvo)) falha('Arquivo nao encontrado: ' + alvo);
    fonte = fs.readFileSync(alvo, 'utf8'); url = pathToFileURL(path.resolve(alvo)).href;
  }
  const br = await chromium.launch();
  try {
    const ctx = await br.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: E, isMobile: true, hasTouch: true, locale: 'pt-BR', timezoneId: 'America/Sao_Paulo',
      userAgent: `Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/${br.version().split('.')[0]}.0.0.0 Mobile Safari/537.36` });
    const pg = await ctx.newPage();
    const bloqueados = new Set();
    pg.on('requestfailed', r => { if (/TUNNEL|PROXY/.test(r.failure()?.errorText || '')) bloqueados.add(new URL(r.url()).hostname); });
    if (local) await ctx.route(/^https?:/, r => r.abort()); // HTML local e aberto sem internet
    let resp;
    try { resp = await pg.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); }
    catch (e) { falha(/TUNNEL|PROXY/.test(e.message) ? `BLOQUEADO pela rede desta maquina: ${new URL(url).hostname}. Use o print do celular (importar.js).` : 'Falha ao abrir: ' + e.message.split('\n')[0], 3); }
    const st = local ? null : resp?.status();
    if (st >= 400) falha(`O site respondeu HTTP ${st}; nenhum print gerado.`, 4);
    await pg.waitForLoadState('load', { timeout: 15000 }).catch(() => {});
    if (/just a moment|attention required|verificando.*(navegador|humano)|are you a robot|captcha/i.test(await pg.title())) falha('Pagina de verificacao/captcha; nao sera contornada.', 5);
    const max = +(opt['altura-max'] || 4000);
    await pg.evaluate(async m => { for (let y = 0; y < Math.min(m, document.body.scrollHeight); y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); await document.fonts.ready; }, max);
    await pg.waitForTimeout(800);
    const l = await pg.evaluate(limpar);
    await pg.waitForTimeout(200);
    const d = await pg.evaluate(extrair, opt.seletor || null);
    if (d.erro) falha(d.erro, 6);
    const agora = new Date(), id = agora.toISOString().replace(/[:.]/g, '-').slice(0, 19) + '_' + d.titulo.normalize('NFD').replace(/\p{M}/gu, '').replace(/[^\w]+/g, '-').toLowerCase().slice(0, 40);
    const dir = path.resolve(opt.saida || path.join(__dirname, 'saida'), id); fs.mkdirSync(dir, { recursive: true });
    const R = Math.round;
    // alinha em pixel inteiro para a coordenada bater com a imagem
    const b = { x: 0, y: Math.floor(d.bloco.y), w: W, h: Math.ceil(d.bloco.h + 1) }, hp = Math.min(d.altura, max);
    const pagina = await pg.screenshot({ path: path.join(dir, 'pagina.png'), fullPage: true, clip: { x: 0, y: 0, width: W, height: hp } });
    const manchete = await pg.screenshot({ path: path.join(dir, 'manchete.png'), fullPage: true, clip: { x: b.x, y: b.y, width: b.w, height: b.h } });
    const html = Buffer.from(fonte ?? await pg.content()); if (!local) fs.writeFileSync(path.join(dir, 'pagina.html'), html);
    const px = (r, oy) => ({ x: R(r.x * E), y: R((r.y - oy) * E), w: R(r.w * E), h: R(r.h * E) });
    const linhas = d.linhas.map(ps => {
      const x = Math.min(...ps.map(p => p.x)), y = Math.min(...ps.map(p => p.y)), u = { x, y, w: Math.max(...ps.map(p => p.x + p.w)) - x, h: Math.max(...ps.map(p => p.y + p.h)) - y };
      return { texto: ps.map(p => p.t).join(' '), em_manchete_png: px(u, b.y), em_pagina_png: px(u, 0), palavras: ps.map(p => ({ t: p.t, ...px(p, b.y) })) };
    });
    const sf = fonte?.slice(0, 5000).match(/Page saved with SingleFile[\s\S]*?url:\s*(\S+)[\s\S]*?saved date:\s*([^\n]+)/);
    const avisos = [];
    if (l.indicios.length) avisos.push('Possivel paywall/login: nada foi contornado; confira se a manchete esta visivel.');
    if (d.coberta) avisos.push('MANCHETE PARCIALMENTE ENCOBERTA por outra camada: nao usar este print.');
    if (!d.data_publicacao) avisos.push('Data de publicacao nao encontrada: preencher a mao.');
    if (local) avisos.push('Origem: arquivo HTML local, que pode ter sido editado. Confira na URL original antes de publicar.');
    if (bloqueados.size) avisos.push('A rede bloqueou recursos da pagina; o visual pode estar incompleto.');
    const json = {
      url: sf ? sf[1] : local ? null : pg.url(), url_pedida: alvo, canonical: d.canonical, origem: local ? (sf ? 'singlefile_local' : 'html_local') : 'web',
      titulo: d.titulo, subtitulo: d.subtitulo, veiculo: d.veiculo || (local ? null : new URL(pg.url()).hostname), autor: d.autor || null,
      data_publicacao: d.data_publicacao, data_publicacao_origem: d.data_origem, data_visivel: d.data_visivel, data_captura: agora.toISOString(), salvo_em_singlefile: sf ? sf[2].trim() : null, http_status: st,
      arquivos: { pagina: { nome: 'pagina.png', largura: W * E, altura: pagina.readUInt32BE(20), sha256: sha(pagina), cortada: d.altura > max }, manchete: { nome: 'manchete.png', largura: manchete.readUInt32BE(16), altura: manchete.readUInt32BE(20), sha256: sha(manchete) }, html_sha256: sha(html) },
      grifo: { unidade: 'pixels da imagem', linhas }, removidos: l.removidos, indicios_paywall: l.indicios, recursos_bloqueados: [...bloqueados], avisos
    };
    fs.writeFileSync(path.join(dir, 'dados.json'), JSON.stringify(json, null, 2));
    // conferencia: mostra o grifo calculado sobre o print
    const p2 = await (await br.newContext({ viewport: { width: W * E, height: json.arquivos.manchete.altura } })).newPage();
    await p2.setContent(`<body style="margin:0"><img src="data:image/png;base64,${manchete.toString('base64')}">` + linhas.map(({ em_manchete_png: r }) => `<i style="position:absolute;mix-blend-mode:multiply;background:#ffe100;left:${r.x - 6}px;top:${r.y}px;width:${r.w + 12}px;height:${r.h}px"></i>`).join(''));
    await p2.screenshot({ path: path.join(dir, 'conferir-grifo.png') });
    console.log(dir); console.log(JSON.stringify({ titulo: json.titulo, subtitulo: json.subtitulo, veiculo: json.veiculo, data: json.data_publicacao, removidos: json.removidos, indicios_paywall: json.indicios_paywall, bloqueados: json.recursos_bloqueados, avisos, linhas: linhas.map(x => x.texto) }, null, 1));
  } finally { await br.close(); }
})().catch(e => { console.error('ERRO: ' + e.message); process.exit(e.codigo || 1); });
