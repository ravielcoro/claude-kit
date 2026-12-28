import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';

// Tema de quadrinho: cor original, quadro com borda de nanquim e legenda grande, palavra por palavra.
const B = "'Bangers', sans-serif", YEL = '#ffd91a', RED = '#d8141c', INK = '#0b0909';
const lerp = (f, a, b, o = {}) => interpolate(f, a, b, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', ...o});
const out = Easing.out(Easing.cubic), io = Easing.inOut(Easing.sin);
const stroke = (n) => ({WebkitTextStroke: `${n}px ${INK}`, paintOrder: 'stroke fill'});
const DOTS = {backgroundImage: 'radial-gradient(#0008 26%, #0000 29%)', backgroundSize: '16px 16px'};

// A imagem ja vem recortada; so se move o que sobra dela em volta da janela
const Pan = ({s}) => {
  const f = useCurrentFrame(), p = lerp(f, [0, s.dur], [0, 1]), wide = s.imgW > s.w * 1.12;
  const q = lerp(f, [0, s.dur], [0, 1], {easing: io});
  const z = s.mov === 'parada' ? 1 + 0.015 * p : wide ? 1.02 : s.mov === 'recuar' ? 1.13 - 0.1 * p : 1.02 + 0.11 * p;
  const x = !wide ? -(s.imgW - s.w) / 2 : -(s.imgW - s.w) * (s.mov === 'esquerda' ? 1 - q : q);
  return <Img src={staticFile(s.src)} style={{position: 'absolute', width: s.imgW, height: s.imgH, left: x, top: -(s.imgH - s.h) / 2, transform: `scale(${z})`, transformOrigin: `${(s.w / 2 - x) / s.imgW * 100}% 45%`}} />;
};

const Shot = ({s, n}) => {
  const f = useCurrentFrame(), hit = s.enter === 'flash';
  const shake = hit && f < 11 ? (11 - f) * 1.9 : 0;
  const sx = Math.sin(f * 2.9) * shake, sy = Math.cos(f * 3.7) * shake;
  const white = hit && f < 7 && <AbsoluteFill style={{background: '#fff', opacity: lerp(f, [0, 6], [0.85, 0])}} />;
  if (s.full) return <AbsoluteFill style={{background: INK}}>
    <AbsoluteFill style={{transform: `translate(${sx}px,${sy}px) scale(${hit ? 1.03 : 1})`}}><Pan s={s} /></AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(#0006, #0000 16%, #0000 58%, #000a 88%)'}} />{white}
  </AbsoluteFill>;
  const pop = lerp(f, [0, 6], [hit ? 1.22 : 1.07, 1], {easing: out}), side = s.enter === 'whip' ? lerp(f, [0, 6], [n % 2 ? 900 : -900, 0], {easing: out}) : 0;
  return <AbsoluteFill style={{background: INK}}>
    <Img src={staticFile(s.bg)} style={{position: 'absolute', width: 1240, height: 2200, left: -80, top: -140, transform: `scale(${1.02 + f * 0.0006})`}} />
    <AbsoluteFill style={DOTS} />
    <div style={{position: 'absolute', left: (1080 - s.w) / 2, top: s.top, width: s.w, height: s.h, overflow: 'hidden', background: INK, boxShadow: `0 0 0 9px ${INK}, 0 0 0 19px #fff, 0 0 0 24px ${INK}, 0 34px 80px 14px #000c`,
      transform: `translate(${side + sx}px,${sy}px) rotate(${s.mov === 'parada' ? 0 : (n % 2 ? 1 : -1) * 0.8}deg) scale(${pop})`}}><Pan s={s} /></div>{white}
  </AbsoluteFill>;
};

// Faixa amarela torta, como letreiro de capa
const Card = ({text, at, dur}) => {
  const g = useCurrentFrame() - at;
  if (g < 0 || g > dur) return null; // sai antes de cansar
  const px = Math.min(150, Math.floor(1560 / Math.max(8, text.length + 1)));
  return <div style={{position: 'absolute', left: 0, right: 0, top: 1168, display: 'flex', justifyContent: 'center'}}>
    <div style={{background: YEL, border: `9px solid ${INK}`, boxShadow: `12px 12px 0 ${RED}`, padding: '16px 36px 10px', font: `${px}px/1 ${B}`, letterSpacing: 3, color: INK, whiteSpace: 'nowrap',
      transform: `rotate(-3deg) scale(${lerp(g, [0, 5, 8], [1.9, 0.94, 1])})`, opacity: lerp(g, [0, 2, dur - 6, dur], [0, 1, 1, 0])}}>{text}</div></div>;
};

const Captions = ({caps}) => {
  const f = useCurrentFrame(), c = caps.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  const now = c.words.reduce((k, w, i) => (f >= w.at ? i : k), 0);
  return <div style={{position: 'absolute', left: 70, right: 130, top: c.alta ? 1110 : 1376, height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{font: `88px/1.12 ${B}`, letterSpacing: 2, textAlign: 'center', textTransform: 'uppercase', color: '#fff', transform: `scale(${lerp(f - c.from, [0, 4], [0.86, 1], {easing: out})})`, filter: 'drop-shadow(0 7px 0 #000a)'}}>
      {c.words.map((w, i) => <React.Fragment key={i}>{i ? ' ' : ''}<span style={{...stroke(17), color: i === now ? YEL : '#fff', whiteSpace: 'nowrap'}}>{w.t}</span></React.Fragment>)}
    </div></div>;
};

// Marca do canal: foto do perfil redonda, nome e a parte do video. Fica o video inteiro, sem tapar o quadro
const Marca = ({m}) => !m || !(m.logo || m.nome || m.selo) ? null : <div style={{position: 'absolute', left: 48, top: 132, display: 'flex', alignItems: 'center', gap: 18, opacity: 0.92}}>
  {m.logo ? <Img src={staticFile(m.logo)} style={{width: 104, height: 104, borderRadius: 52, border: '5px solid #fff', boxShadow: `0 0 0 4px ${INK}, 0 6px 18px #000a`}} /> : null}
  <div>
    {m.nome ? <div style={{font: `46px/1 ${B}`, letterSpacing: 2, color: '#fff', ...stroke(10)}}>{m.nome}</div> : null}
    {m.selo ? <div style={{display: 'flex', alignItems: 'center', gap: 10, marginTop: 6, font: `34px/1 ${B}`, letterSpacing: 2, color: YEL, ...stroke(9)}}><span style={{width: 16, height: 16, borderRadius: 8, background: RED, boxShadow: `0 0 0 3px ${INK}`}} />{m.selo}</div> : null}
  </div></div>;

const Scene = ({s, base}) => <AbsoluteFill style={{background: INK}}>
  {s.shots.map((x, i) => <Sequence key={i} from={x.from} durationInFrames={x.dur}><Shot s={x} n={base + i} /></Sequence>)}
  {s.cards.map((c, i) => <Card key={i} {...c} />)}
  <Captions caps={s.captions} />
</AbsoluteFill>;

export const HQ = ({scenes, total, brand}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: INK}}>
    {scenes.map((s, i) => <Sequence key={s.id} from={s.from} durationInFrames={s.dur}><Scene s={s} base={i} /></Sequence>)}
    <Marca m={brand} />
    <AbsoluteFill style={{background: '#000', opacity: lerp(f, [total - 14, total - 1], [0, 1])}} />
  </AbsoluteFill>;
};
