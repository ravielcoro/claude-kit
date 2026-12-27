// node render.mjs <caso> [--still quadro arquivo.jpg]... : grava uma parte por cena e reaproveita as que nao mudaram
import {bundle} from '@remotion/bundler';
import {selectComposition, renderMedia, renderStill} from '@remotion/renderer';
import {createHash} from 'node:crypto';
import {existsSync, readFileSync, readdirSync, renameSync, mkdirSync, writeFileSync, rmSync} from 'node:fs';
import {availableParallelism} from 'node:os';
import path from 'node:path';

const here = import.meta.dirname, dir = path.resolve(process.argv[2]);
const props = JSON.parse(readFileSync(path.join(dir, 'work/props.json'), 'utf8'));
const parts = path.join(dir, 'work/parts');
mkdirSync(parts, {recursive: true});
const exe = process.env.REMOTION_BROWSER || null;
const code = [props.comp === 'HQ' ? 'src/HQ.jsx' : 'src/Dossier.jsx', 'src/theme.js', 'render.mjs'].map((f) => readFileSync(path.join(here, f))).join('');
const serveUrl = await bundle({entryPoint: path.join(here, 'src/index.jsx'), publicDir: path.join(dir, 'work/public')});
const common = {serveUrl, inputProps: props, browserExecutable: exe, chromeMode: 'headless-shell'};
const video = {codec: 'h264', muted: true, crf: 16, x264Preset: 'medium', pixelFormat: 'yuv420p', colorSpace: 'bt709', imageFormat: 'jpeg', jpegQuality: 98, logLevel: 'error', concurrency: Math.max(1, +(process.env.DOSSIER_CONCURRENCY || Math.min(8, availableParallelism())))};
const composition = await selectComposition({...common, id: props.comp || 'Dossier'});
if (process.argv[3] === '--range') { // previa rapida em 720p: --range inicio fim arquivo.mp4
  const [a, b, dst] = process.argv.slice(4);
  await renderMedia({...common, ...video, scale: 2 / 3, crf: 26, composition, outputLocation: path.resolve(dst), frameRange: [+a, Math.min(+b, props.total - 1)]});
  process.exit(0);
}
if (process.argv[3] === '--sample') { // cronometra 30 quadros da cena com mais tomadas de video
  const w = (s) => s.shots.filter((x) => x.kind === 'video').length * 10 + s.shots.length;
  const s = [...props.scenes].sort((a, b) => w(b) - w(a))[0], n = Math.min(30, s.dur), t = Date.now();
  await renderMedia({...common, ...video, composition, outputLocation: path.join(dir, 'work/amostra.mp4'), frameRange: [s.from, s.from + n - 1]});
  console.log(`SEGUNDOS_POR_QUADRO=${((Date.now() - t) / 1000 / n).toFixed(3)}`);
  process.exit(0);
}
const stills = process.argv.slice(3).filter((a) => a !== '--still');
if (stills.length) {
  for (let i = 0; i < stills.length; i += 2) await renderStill({...common, composition, frame: +stills[i], output: stills[i + 1], imageFormat: 'jpeg', jpegQuality: 88});
  process.exit(0);
}
const list = [];
for (const [n, s] of props.scenes.entries()) {
  const last = n === props.scenes.length - 1;
  const media = s.shots.filter((x) => x.src).map((x) => createHash('sha256').update(readFileSync(path.join(dir, 'work/public', x.src))).digest('hex'));
  const h = createHash('sha256').update(code + JSON.stringify([s, media, props.brand, last && props.total])).digest('hex').slice(0, 12);
  const file = path.join(parts, `${String(n).padStart(2, '0')}_${s.id}_${h}.mp4`), tmp = file.replace('.mp4', '.tmp.mp4');
  list.push(file);
  if (existsSync(file)) { console.log(`${s.id}: reaproveitada`); continue; }
  const t = Date.now();
  await renderMedia({...common, ...video, composition, outputLocation: tmp, frameRange: [s.from, s.from + s.dur - 1]});
  renameSync(tmp, file);
  console.log(`${s.id}: ${s.dur} quadros em ${Math.round((Date.now() - t) / 1000)}s`);
}
for (const f of readdirSync(parts)) if (f.endsWith('.mp4') && !list.includes(path.join(parts, f))) rmSync(path.join(parts, f));
writeFileSync(path.join(dir, 'work/parts.txt'), list.map((f) => `file '${f.replaceAll("'", "'\\''")}'`).join('\n') + '\n');
