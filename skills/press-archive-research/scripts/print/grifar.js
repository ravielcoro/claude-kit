#!/usr/bin/env node
// Uso: node grifar.js <pagina.html | URL> --frase "trecho exato" --saida pasta [--url URL_original] [--veiculo "..."] [--data AAAA-MM-DD]
// Recorta o paragrafo real da materia e marca onde a frase esta. O texto da pagina nunca e alterado; se a frase nao existir, falha.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto'), { pathToFileURL } = require('url');
const a = process.argv.slice(2), o = {}; let alvo;
for (let i = 0; i < a.length; i++) a[i].startsWith('--') ? o[a[i].slice(2)] = a[++i] : alvo = a[i];
if (!alvo || !o.frase || !o.saida) { console.error('Uso: node grifar.js <pagina.html|URL> --frase "..." --saida pasta'); process.exit(1); }
(async () => {
  const b = await chromium.launch(), E = 3;
  const p = await b.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: E, javaScriptEnabled: true });
  const url = /^https?:/.test(alvo) ? alvo : pathToFileURL(path.resolve(alvo)).href;
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 40000 });
  await p.waitForTimeout(2500);
  const r = await p.evaluate(frase => {
    const limpo = s => s.replace(/\s/g, ' ');
    const els = [...document.querySelectorAll('p,h1,h2,h3,li,blockquote,div')].filter(e => limpo(e.textContent).includes(frase));
    const el = els.sort((x, y) => x.textContent.length - y.textContent.length)[0];
    if (!el) return null;
    el.scrollIntoView({ block: 'center' });
    for (const e of document.querySelectorAll('body *')) if (/fixed|sticky/.test(getComputedStyle(e).position)) e.style.visibility = 'hidden';
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nos = []; let t = '', n;
    while ((n = w.nextNode())) { nos.push([t.length, n]); t += n.data; }
    const i = limpo(t).indexOf(frase), em = k => { const [s, x] = nos.filter(([s]) => s <= k).pop(); return [x, k - s]; };
    const g = document.createRange(); g.setStart(...em(i)); const f = em(i + frase.length - 1); g.setEnd(f[0], f[1] + 1);
    const linhas = [];
    for (const q of g.getClientRects()) { if (q.width < 2) continue; const u = linhas.find(l => Math.abs(l.y - q.y) < 6);
      if (u) { const d = Math.max(u.x + u.w, q.right); u.x = Math.min(u.x, q.x); u.w = d - u.x; } else linhas.push({ x: q.x, y: q.y, w: q.width, h: q.height }); }
    const c = el.getBoundingClientRect(), lh = parseFloat(getComputedStyle(el).lineHeight) || linhas[0].h * 1.4;
    const passo = linhas.length > 1 ? linhas[1].y - linhas[0].y : lh, meio = (passo - linhas[0].h) / 2;
    const y0 = Math.max(c.top - 6, linhas[0].y - meio - passo * 2), y1 = Math.min(c.bottom + 6, linhas[linhas.length - 1].y + linhas[0].h + meio + passo * 2);
    return { linhas, y0: y0 + scrollY, h: y1 - y0, dy: y0, titulo: document.title };
  }, o.frase);
  if (!r) { console.error('frase nao encontrada na pagina: nada foi gerado'); await b.close(); process.exit(2); }
  fs.mkdirSync(o.saida, { recursive: true });
  const f = path.join(o.saida, 'manchete.png');
  await p.screenshot({ path: f, clip: { x: 0, y: r.y0, width: 360, height: r.h }, fullPage: true });
  await b.close();
  const buf = fs.readFileSync(f), W = buf.readUInt32BE(16), H = buf.readUInt32BE(20);
  fs.writeFileSync(path.join(o.saida, 'dados.json'), JSON.stringify({ url: o.url || url, titulo: r.titulo, veiculo: o.veiculo || null, data_publicacao: o.data || null, frase: o.frase,
    arquivos: { manchete: { nome: 'manchete.png', largura: W, altura: H, sha256: crypto.createHash('sha256').update(buf).digest('hex') } },
    grifo: { linhas: r.linhas.map(l => ({ em_manchete_png: { x: l.x * E, y: (l.y - r.dy) * E, w: l.w * E, h: l.h * E } })) }, avisos: [] }, null, 1));
  console.log('ok', f, W + 'x' + H, r.linhas.length, 'linha(s)');
})().catch(e => { console.error(String(e)); process.exit(1); });
