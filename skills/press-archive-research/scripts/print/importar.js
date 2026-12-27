#!/usr/bin/env node
// Uso: node importar.js print.png URL [--titulo "..."] [--veiculo "..."] [--data AAAA-MM-DD]
//   [--topo px] [--base px]        corte manual (senao, automatico)
//   [--so-status sim]              corta so a barra de status, mantem a barra do navegador
//   [--manchete x,y,largura,altura] regiao da manchete NO recorte -> manchete.png + linhas do grifo
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const args = process.argv.slice(2), opt = {}, pos = [];
for (let i = 0; i < args.length; i++) args[i].startsWith('--') ? opt[args[i].slice(2)] = args[++i] : pos.push(args[i]);
const [img, url] = pos;
if (!img || !/^https?:\/\//.test(url || '')) { console.error('Uso: node importar.js <imagem> <URL http(s) da materia> [opcoes]'); process.exit(1); }
const sha = b => crypto.createHash('sha256').update(b).digest('hex');

async function processar({ src, o }) {
  const im = new Image(); im.src = src; await im.decode();
  const W = im.naturalWidth, H = im.naturalHeight, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
  const D = g.getImageData(0, 0, W, H).data, dp = W / 392;
  // "borda" = linha em que a largura quase toda muda de cor ao mesmo tempo
  const muda = y => { let n = 0, t = 0; for (let x = 0; x < W; x += 4) { const a = (y * W + x) * 4, b = a - W * 4; t++; if (Math.abs(D[a] - D[b]) + Math.abs(D[a + 1] - D[b + 1]) + Math.abs(D[a + 2] - D[b + 2]) > 18) n++; } return n / t; };
  const bordas = (a, b) => { const r = []; for (let y = Math.max(1, Math.round(a)); y < Math.min(H, b); y++) if (muda(y) > .9) r.push(y); return r; };
  let topo, base, mt, mb; const longo = H / W > 2.6;
  if (o.topo != null) { topo = +o.topo; mt = 'manual'; }
  else if (longo) { topo = 0; mt = 'captura longa: sem corte'; }
  else { const b = o['so-status'] ? bordas(20 * dp, 50 * dp)[0] : bordas(20 * dp, 112 * dp).at(-1); topo = b ?? Math.round((o['so-status'] ? 28 : 84) * dp); mt = b != null ? 'detectado' : 'estimado'; }
  if (o.base != null) { base = +o.base; mb = 'manual'; }
  else { const b = bordas(H - 60 * dp, H - 12 * dp)[0]; base = b != null ? H - b : longo ? 0 : Math.round(24 * dp); mb = b != null ? 'detectado' : longo ? 'captura longa: sem corte' : 'estimado'; }
  const h = H - topo - base; if (!(h > 50)) throw new Error('corte invalido');
  const rec = (x, y, w, h) => { const k = document.createElement('canvas'); k.width = w; k.height = h; k.getContext('2d').drawImage(c, x, y, w, h, 0, 0, w, h); return k.toDataURL('image/png').split(',')[1]; };
  const out = { W, H, topo, base, mt, mb, h, recorte: rec(0, topo, W, h), linhas: [] };
  if (o.manchete) {
    const [x, y, w, a] = o.manchete.split(',').map(Number);
    if (![x, y, w, a].every(Number.isFinite) || x < 0 || y < 0 || x + w > W || y + a > h || w < 1 || a < 1) throw new Error('--manchete fora do recorte ' + W + 'x' + h);
    out.reg = { x, y, w, h: a }; out.manchete = rec(x, y + topo, w, a);
    const px = (i, j) => { const k = ((y + topo + j) * W + x + i) * 4; return [D[k], D[k + 1], D[k + 2]]; };
    const cont = {}; for (let j = 0; j < a; j += 3) for (let i = 0; i < w; i += 3) { const k = px(i, j).map(v => v >> 4).join(); cont[k] = (cont[k] || 0) + 1; }
    const fundo = Object.entries(cont).sort((p, q) => q[1] - p[1])[0][0].split(',').map(v => v * 16 + 8);
    const tinta = (i, j) => px(i, j).reduce((s, v, k) => s + Math.abs(v - fundo[k]), 0) > 150;
    let l = null; const min = Math.round(8 * dp), vao = Math.round(1.5 * dp);
    for (let j = 0; j <= a; j++) {
      let x0 = -1, x1 = -1; if (j < a) for (let i = 0; i < w; i++) if (tinta(i, j)) { if (x0 < 0) x0 = i; x1 = i; }
      if (x0 >= 0) { l = l ? { y0: l.y0, y1: j, x0: Math.min(l.x0, x0), x1: Math.max(l.x1, x1) } : { y0: j, y1: j, x0, x1 }; }
      else if (l && (j - l.y1 > vao || j === a)) { if (l.y1 - l.y0 >= min) out.linhas.push({ em_manchete_png: { x: l.x0, y: l.y0, w: l.x1 - l.x0 + 1, h: l.y1 - l.y0 + 1 }, em_recorte_png: { x: x + l.x0, y: y + l.y0, w: l.x1 - l.x0 + 1, h: l.y1 - l.y0 + 1 } }); l = null; }
    }
  }
  return out;
}
(async () => {
  const buf = fs.readFileSync(img), mime = buf[0] === 0x89 ? 'png' : buf[0] === 0xff ? 'jpeg' : 'webp';
  const br = await chromium.launch();
  try {
    const pg = await br.newPage(), r = await pg.evaluate(processar, { src: `data:image/${mime};base64,${buf.toString('base64')}`, o: opt });
    const agora = new Date(), dir = path.resolve(opt.saida || path.join(__dirname, 'saida'), agora.toISOString().replace(/[:.]/g, '-').slice(0, 19) + '_celular'); fs.mkdirSync(dir, { recursive: true });
    const orig = 'original' + path.extname(img); fs.writeFileSync(path.join(dir, orig), buf);
    const rec = Buffer.from(r.recorte, 'base64'); fs.writeFileSync(path.join(dir, 'recorte.png'), rec);
    const man = r.manchete && Buffer.from(r.manchete, 'base64'); if (man) fs.writeFileSync(path.join(dir, 'manchete.png'), man);
    const n = path.basename(img).match(/(20\d\d)(\d\d)(\d\d)[-_]?(\d\d)(\d\d)(\d\d)/), avisos = ['Print enviado pelo usuario: a ligacao entre imagem e URL foi declarada, nao verificada.'];
    if (r.mt === 'estimado' || r.mb === 'estimado') avisos.push('Corte estimado: confira recorte.png e, se preciso, use --topo/--base em pixels.');
    if (/longa/.test(r.mt)) avisos.push('Captura longa nao e cortada no topo automaticamente; se aparecer barra do celular, use --topo.');
    for (const k of ['titulo', 'veiculo', 'data']) if (!opt[k]) avisos.push('Falta --' + k);
    if (opt.manchete && !r.linhas.length) avisos.push('Nenhuma linha de texto achada na regiao informada.');
    const json = { url, origem: 'print_celular', titulo: opt.titulo || null, veiculo: opt.veiculo || null, dominio: new URL(url).hostname, data_publicacao: opt.data || null,
      data_captura: n ? `${n[1]}-${n[2]}-${n[3]}T${n[4]}:${n[5]}:${n[6]} (horario do celular, pelo nome do arquivo)` : null, data_importacao: agora.toISOString(),
      arquivos: { original: { nome: orig, largura: r.W, altura: r.H, sha256: sha(buf) }, recorte: { nome: 'recorte.png', largura: r.W, altura: r.h, sha256: sha(rec) }, ...(man && { manchete: { nome: 'manchete.png', largura: r.reg.w, altura: r.reg.h, sha256: sha(man) } }) },
      corte: { topo: r.topo, metodo_topo: r.mt, base: r.base, metodo_base: r.mb }, grifo: { unidade: 'pixels da imagem', regiao: r.reg || null, linhas: r.linhas }, avisos };
    fs.writeFileSync(path.join(dir, 'dados.json'), JSON.stringify(json, null, 2));
    if (man) { const p = await br.newPage({ viewport: { width: r.reg.w, height: r.reg.h } });
      await p.setContent(`<body style="margin:0"><img src="data:image/png;base64,${r.manchete}">` + r.linhas.map(({ em_manchete_png: q }) => `<i style="position:absolute;mix-blend-mode:multiply;background:#ffe100;left:${q.x - 6}px;top:${q.y - 6}px;width:${q.w + 12}px;height:${q.h + 12}px"></i>`).join(''));
      await p.screenshot({ path: path.join(dir, 'conferir-grifo.png') }); }
    console.log(dir); console.log(JSON.stringify({ corte: json.corte, linhas: r.linhas.map(l => l.em_manchete_png), avisos }, null, 1));
  } finally { await br.close(); }
})().catch(e => { console.error('ERRO: ' + e.message.split('\n')[0]); process.exit(1); });
