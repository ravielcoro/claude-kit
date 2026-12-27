import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import {C, T, BAND, SAFE, CAPTION_PX, CAPTION_LH} from './theme.js';

const lerp = (f, a, b, o = {}) => interpolate(f, a, b, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', ...o});
const out = Easing.out(Easing.cubic);
const SH = '0 3px 14px #000d, 0 0 3px #000';
const COVER = {width: '100%', height: '100%', objectFit: 'cover', display: 'block'};
const FULL = ['full', 'blur'];

// Movimento lento: a referencia aproxima cerca de 2,4% por segundo
const move = (kind, f, d) => {
  const p = lerp(f, [0, d], [0, 1]), k = 0.024 * (d / 30);
  return [[1.01 + k * p, 0, 0], [1.01 + k * (1 - p), 0, 0], [1.09, 28 - 56 * p, 0], [1.05 + k * p, 0, -10], [1.03, 0, 0]][kind];
};

const Media = ({s, bg, style}) => s.kind === 'video'
  ? <OffthreadVideo muted src={staticFile(bg ? s.bg : s.src)} trimBefore={s.trim} style={{...COVER, ...style}} />
  : <Img src={staticFile(bg ? s.bg : s.src)} style={{...COVER, ...style}} />;

const Label = ({s, top, left = 34}) => {
  const f = useCurrentFrame();
  return s.label ? <div style={{position: 'absolute', left, top, maxWidth: 900, display: 'flex', alignItems: 'center', gap: 12, background: '#0009', padding: '11px 14px 5px', font: `26px/1 ${T}`, letterSpacing: 3, color: C.ink, opacity: lerp(f, [4, 12], [0, 1])}}>
    <i style={{width: 12, height: 12, borderRadius: 6, background: C.button, marginTop: -6, flex: 'none'}} />{s.label}</div> : null;
};

const Scan = () => <AbsoluteFill style={{background: 'repeating-linear-gradient(#0000 0 2px, #0000002b 2px 4px)'}} />;

const Focus = ({p, r = 230}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: lerp(f, [5, 16], [0, 1]), background: `radial-gradient(circle ${r * 1.12}px at ${p.x * 100}% ${p.y * 100}%, #0000 86%, #000000d6 100%)`}} />;
};

// Foto presa com fita, cai girando
const Polaroid = ({s}) => {
  const f = useCurrentFrame(), w = 800, ih = Math.min(560, 744 / s.aspect);
  const tape = (l, r) => <div style={{position: 'absolute', top: -26, left: l, width: 190, height: 50, background: '#d9cba4b8', transform: `rotate(${r}deg)`}} />;
  return <div style={{position: 'absolute', left: 140, top: 957 - (ih + 126) / 2, width: w, padding: '28px 28px 0', boxSizing: 'border-box', height: ih + 126, background: C.paper, boxShadow: '0 26px 70px #000d',
    transform: `translateY(${lerp(f, [0, 8], [-160, 0], {easing: out})}px) rotate(${lerp(f, [0, 8], [-11, -2.5], {easing: out})}deg) scale(${lerp(f, [0, 8], [1.35, 1], {easing: out}) + f * 0.0004})`}}>
    <div style={{height: ih, overflow: 'hidden', filter: 'grayscale(1) contrast(1.15) sepia(.12)'}}><Media s={s} /></div>
    <div style={{font: `38px/1 ${T}`, color: C.paperInk, textAlign: 'center', marginTop: 34}}>{s.caption || s.label}</div>
    {tape(50, -4)}{tape(560, 5)}
  </div>;
};

// Print de materia: papel inteiro na faixa e marca-texto linha por linha
const clip = (s) => { const w = Math.min(910, 690 * s.aspect); return [w, w / s.aspect]; };
const Clipping = ({s}) => {
  const f = useCurrentFrame(), [w, h] = clip(s);
  return <div style={{position: 'absolute', left: 540 - w / 2, top: BAND.top + BAND.height / 2 - h / 2, width: w, height: h, background: '#fff', boxShadow: '0 20px 70px #000e',
    transform: `rotate(${lerp(f, [0, 10], [-3, -0.8], {easing: out})}deg) scale(${lerp(f, [0, 10], [1.08, 1], {easing: out}) + Math.min(0.045, f * 0.0004)})`}}>
    <Media s={s} style={{filter: 'sepia(.18) contrast(1.02)'}} />
    {(s.marks || []).map((m, i) => <div key={i} style={{position: 'absolute', left: `${m.x * 100 - 0.6}%`, top: `${m.y * 100 - 0.4}%`, height: `${m.h * 100 + 0.8}%`, width: `${lerp(f, [14 + i * 9, 23 + i * 9], [0, m.w * 100 + 1.2])}%`, background: '#ff6b70', mixBlendMode: 'multiply', opacity: 0.75}} />)}
  </div>;
};

const Shot = ({s}) => {
  const f = useCurrentFrame();
  const [z, x, y] = move(s.move, f, s.dur);
  const tf = {transform: `translate(${x}px, ${y}px) scale(${z * (s.zoom || 1)})`};
  if (FULL.includes(s.layout)) return <AbsoluteFill>
    <AbsoluteFill style={tf}><Media s={s} bg={s.layout === 'blur'} /></AbsoluteFill>
    <Scan />
    {s.layout !== 'blur' && s.focus && <Focus p={s.focus} r={300} />}
    {s.layout !== 'blur' && <Label s={s} top={150} />}
  </AbsoluteFill>;
  return <AbsoluteFill>
    <AbsoluteFill style={{transform: s.real ? `scale(${1.02 + 0.0006 * f}) translateX(${s.move % 2 ? 8 - f * 0.08 : f * 0.08 - 8}px)` : 'scale(1.08)'}}><Media s={s} bg /></AbsoluteFill>
    {s.layout === 'polaroid' ? <Polaroid s={s} /> : s.layout === 'print' ? <><Clipping s={s} /><Label s={s} left={540 - clip(s)[0] / 2 + 4} top={Math.min(BAND.top + BAND.height / 2 + clip(s)[1] / 2 + 24, 1340)} /></> :
      <div style={{position: 'absolute', left: 0, right: 0, top: BAND.top, height: BAND.height, overflow: 'hidden', background: '#000', boxShadow: '0 -1px 0 #ffffff1f, 0 1px 0 #ffffff1f'}}>
        <AbsoluteFill style={tf}><Media s={s} style={{objectPosition: s.position}} /></AbsoluteFill>
        <Scan />
        {s.focus && <Focus p={s.focus} />}
        <Label s={s} top={18} />
      </div>}
  </AbsoluteFill>;
};

// Chicote: entra de lado com rastro em 5 quadros. Clarao: some em 8. Fusao: escurece e volta.
const Enter = ({kind, children}) => {
  const f = useCurrentFrame();
  const whip = kind === 'whip' && f < 6;
  return <AbsoluteFill style={kind === 'fade' ? {opacity: lerp(f, [0, 6], [0, 1])} : whip ? {transform: `translateX(${lerp(f, [0, 5], [820, 0], {easing: out})}px)`, filter: `blur(${lerp(f, [0, 5], [22, 0])}px)`} : undefined}>
    {children}
    {kind === 'flash' && f < 9 && <AbsoluteFill style={{background: '#ffe9e4', opacity: lerp(f, [0, 8], [0.75, 0])}} />}
  </AbsoluteFill>;
};

const Type = ({text, from = 6, cps = 17, style, cursor}) => {
  const f = useCurrentFrame(), n = Math.floor(lerp(f, [from, from + (text.length / cps) * 30], [0, text.length]));
  return <div style={style}>{text.slice(0, n)}{cursor && <span style={{opacity: n < text.length || f % 24 < 12 ? 1 : 0, position: 'absolute'}}>_</span>}<span style={{opacity: 0}}>{text.slice(n)}</span></div>;
};

const Rule = ({w = 238, from = 8, style}) => <div style={{height: 5, width: lerp(useCurrentFrame(), [from, from + 12], [0, w], {easing: out}), background: C.rule, ...style}} />;

const size = (t, big, w = 846) => Math.min(big, Math.floor(w / Math.max(5, Math.max(...t.split(' ').map((x) => x.length)) * 0.6)));

const Chapter = ({text}) => {
  const f = useCurrentFrame();
  return <div style={{display: 'flex', alignItems: 'center', gap: 14, font: `36px/1 ${T}`, letterSpacing: 5, color: C.ink, marginBottom: 26, textShadow: SH}}>
    <i style={{width: 16, height: 16, borderRadius: 8, background: C.button, marginTop: -6, opacity: f % 40 < 28 ? 1 : 0.35}} />{text}</div>;
};

const Overlay = ({s, brand}) => {
  const f = useCurrentFrame(), st = s.style, title = s.title;
  const center = {position: 'absolute', left: 70, right: 70, textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center'};
  if (st === 'title_card' && title) return <div style={{...center, top: 760}}>
    <div style={{font: `32px/1 ${T}`, letterSpacing: 8, color: C.dim, opacity: lerp(f, [0, 8], [0, 1])}}>{brand} APRESENTA</div>
    <Type text={title} style={{font: `${size(title, 140, 900)}px/1 ${T}`, color: C.ink, textShadow: SH, margin: '36px 0 22px'}} />
    <Rule w={520} from={20} />
    {s.kicker && <div style={{font: `38px/1 ${T}`, letterSpacing: 6, color: C.red, marginTop: 34, opacity: lerp(f, [26, 36], [0, 1])}}>{s.kicker}</div>}
  </div>;
  if (st === 'quote' && title) return <div style={{...center, top: 720}}>
    <Type text={title} cps={20} style={{font: `${size(title, 102, 900)}px/1.18 ${T}`, color: C.ink, textShadow: SH}} />
    {s.kicker && <div style={{font: `34px/1.2 ${T}`, letterSpacing: 4, color: C.ink, marginTop: 40, textShadow: SH}}>{s.kicker}</div>}
  </div>;
  if (st === 'cta' && title) return <div style={{...center, top: 560}}>
    <Type text={title} cursor={f >= (s.delay || 0)} from={(s.delay || 0) + 6} style={{font: `${size(title, 117, 820)}px/1.16 ${T}`, color: C.ink, textShadow: SH, padding: '0 40px'}} />
    <Rule from={(s.delay || 0) + 8} style={{margin: '26px 0 40px'}} />
    {s.cta && <div style={{padding: '30px 44px 20px', background: C.button, color: '#fff', font: `54px/1 ${T}`, transform: `scale(${1 + 0.018 * Math.sin(f / 7)})`, opacity: lerp(f, [s.ctaAt, s.ctaAt + 8], [0, 1])}}>{s.cta}</div>}
    {s.support && <div style={{marginTop: 50, font: `36px/1.35 ${T}`, color: C.ink, textShadow: SH, maxWidth: 800, opacity: lerp(f, [s.ctaAt, s.ctaAt + 12], [0, 1])}}>{s.support}</div>}
  </div>;
  if (st === 'name_card' && title) return <div style={{position: 'absolute', left: 70, right: SAFE.right, top: 1358}}>
    {s.kicker && <div style={{display: 'inline-block', background: C.paper, color: C.paperInk, font: `32px/1 ${T}`, letterSpacing: 5, padding: '12px 16px 5px', opacity: lerp(f, [2, 9], [0, 1])}}>{s.kicker}</div>}
    <Type text={title} from={8} style={{font: `${size(title, 82)}px/1.1 ${T}`, color: C.ink, textShadow: SH, marginTop: 18}} />
  </div>;
  if (st === 'stamp' && title) {
    const g = f - s.at;
    if (g < 0) return null;
    const px = size(title.replaceAll(' ', '.'), 170, 860);
    return <><AbsoluteFill style={{background: '#ff9a94', opacity: lerp(g, [0, 8], [0.42, 0])}} />
      <div style={{position: 'absolute', top: BAND.top, height: BAND.height, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
        <div style={{whiteSpace: 'nowrap', transform: `rotate(-9deg) scale(${lerp(g, [0, 5], [2.2, 1], {easing: out})})`, opacity: lerp(g, [0, 3], [0, 0.94]), border: `9px solid ${C.rule}`, outline: `4px solid ${C.rule}`, outlineOffset: 7, background: '#0a0506b8', WebkitTextStroke: `2px ${C.button}`,
          padding: '30px 34px 8px', font: `${px}px/1 ${T}`, color: '#e02a4f', WebkitMaskImage: `url(${staticFile('stamp.png')})`, WebkitMaskSize: '900px 500px'}}>{title}</div></div></>;
  }
  // titulos pequenos: crescem para cima a partir da faixa, sem invadir a imagem
  if (!s.chapter && (!title || ['none', 'stamp'].includes(st))) return null;
  const big = {hook: 150, date: 126, counter: 126, document: 88, fact: 92, list: 66}[st] || 92;
  const d = s.delay || 0; // o cartao espera a voz; o capitulo nao
  const n = s.count && Math.round(lerp(f, [d + 8, d + 38], [s.count.from ?? 1, s.count.to]));
  return <div style={{position: 'absolute', left: SAFE.left, right: SAFE.right, bottom: 1920 - BAND.top + 26, maxHeight: 420}}>
    {s.chapter && <Chapter text={s.chapter} />}
    {s.kicker && st !== 'none' && <div style={{font: `34px/1 ${T}`, letterSpacing: 4, color: C.ink, textShadow: SH, opacity: lerp(f, [d, d + 6], [0, 1])}}>{s.kicker}</div>}
    {title && st !== 'none' && <><Rule from={d + 8} style={{margin: '10px 0 24px'}} />
      {st === 'counter' && s.count ? <div style={{font: `${big}px/1 ${T}`, color: n >= s.count.to ? C.red : C.ink, textShadow: SH, opacity: lerp(f, [d, d + 6], [0, 1])}}>{n} {title}</div>
        : <Type text={title} from={d + 6} style={{font: `${size(title, big)}px/1.06 ${T}`, color: C.ink, textShadow: SH}} />}</>}
    {st === 'list' && (s.items || []).map((t, i) => <div key={i} style={{font: `56px/1.35 ${T}`, color: C.ink, textShadow: SH, opacity: lerp(f, [s.itemsAt[i], s.itemsAt[i] + 7], [0, 1])}}>{i + 1}. {t}</div>)}
  </div>;
};

// Letra a letra, 30 por segundo, comecando cada palavra junto com a voz
const Captions = ({caps}) => {
  const f = useCurrentFrame();
  const c = caps.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  return <div style={{position: 'absolute', left: SAFE.captionLeft, width: SAFE.captionWidth, boxSizing: 'border-box', top: SAFE.captionTop, background: '#080707d9', borderLeft: `10px solid ${C.bar}`, padding: '29px 28px 22px 42px', minHeight: 127}}>
    <div style={{font: `${CAPTION_PX}px/${CAPTION_LH}px ${T}`, color: C.ink}}>
      {c.words.filter((w) => f >= w.at).map((w, i) => { const n = f - w.at + 1; return <React.Fragment key={i}>{i ? ' ' : ''}<span style={{whiteSpace: 'nowrap'}}>{w.t.slice(0, n)}<span style={{opacity: 0}}>{w.t.slice(n)}</span></span></React.Fragment>; })}
    </div>
  </div>;
};

const Scene = ({s, brand}) => {
  const st = s.style, veil = ['title_card', 'cta'].includes(st) ? 0.42 : st === 'quote' ? 0.62 : 0;
  const wide = s.shots.some((x) => FULL.includes(x.layout));
  return <AbsoluteFill style={{background: C.bg}}>
    {s.shots.map((x, i) => <Sequence key={i} from={x.from} durationInFrames={x.dur + (i < s.shots.length - 1 ? 6 : 0)}><Enter kind={x.enter}><Shot s={x} /></Enter></Sequence>)}
    <AbsoluteFill style={{background: '#050404', opacity: veil}} />
    {wide && !veil && <AbsoluteFill style={{background: 'linear-gradient(#050404b0, #05040400 34%, #05040400 58%, #050404b0)'}} />}
    <Overlay s={s} brand={brand} />
    {!['title_card', 'cta', 'name_card', 'quote'].includes(st) && <Captions caps={s.captions} />}
    {st === 'cta' && s.delay > 0 && <Captions caps={s.captions.filter((c) => c.from < s.delay - 4).map((c) => ({...c, to: Math.min(c.to, s.delay)}))} />}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 68% at 50% 48%, #0000 62%, #0000008c 100%)'}} />
  </AbsoluteFill>;
};

export const Dossier = ({scenes, brand, total}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: C.bg}}>
    {scenes.map((s) => <Sequence key={s.id} from={s.from} durationInFrames={s.dur}><Scene s={s} brand={brand} /></Sequence>)}
    <Img src={staticFile('grain.png')} style={{position: 'absolute', width: 1400, height: 2240, left: -((f * 97) % 300), top: -((f * 61) % 300), opacity: 0.04}} />
    <AbsoluteFill style={{background: '#000', opacity: lerp(f, [total - 20, total - 1], [0, 1])}} />
  </AbsoluteFill>;
};
