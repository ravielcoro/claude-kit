const {chromium}=require('playwright');const fs=require('fs');const O='out/';
const F='data:font/woff2;base64,'+fs.readFileSync('b.woff2').toString('base64');
const css=`<style>@font-face{font-family:B;src:url(${F})}*{margin:0}body{font-family:B;overflow:hidden}svg{display:block}</style>`;
const K='#0d0b12';
const ht=(id,c,s,r,cx=500,cy=500)=>{let o='';for(let y=-10;y<1010/(s*.87);y++)for(let x=-1;x<1010/s;x++){const X=x*s+(y%2?s/2:0),Y=y*s*.87;const d=Math.hypot(X-cx,Y-cy)/640;const q=Math.max(0,Math.min(1,(d-.45)*1.6))*s*r;if(q>1)o+=`<circle cx="${X.toFixed(1)}" cy="${Y.toFixed(1)}" r="${q.toFixed(1)}"/>`}return `<g fill="${c}">${o}</g>`};
const rays=(c,n=18,cx=500,cy=520)=>{let o='';for(let i=0;i<n;i++){const a=i*2*Math.PI/n,b=a+Math.PI/n;o+=`<path d="M${cx} ${cy}L${cx+1100*Math.cos(a)} ${cy+1100*Math.sin(a)}L${cx+1100*Math.cos(b)} ${cy+1100*Math.sin(b)}Z"/>`}return `<g fill="${c}">${o}</g>`};

const grad=(id,a,b,c)=>`<radialGradient id="${id}" cx=".5" cy=".8" r=".8"><stop offset="0" stop-color="${a}"/><stop offset=".5" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></radialGradient>`;
const hood=(c1,c2,hi)=>`<defs><linearGradient id="h${c1.slice(1)}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
<path d="M500 110C330 120 235 270 238 455C240 560 205 640 95 760L95 1010L905 1010L905 760C795 640 760 560 762 455C765 270 670 120 500 110Z" fill="url(#h${c1.slice(1)})" stroke="${K}" stroke-width="24" stroke-linejoin="round"/>
<path d="M500 112C560 150 640 250 668 400C690 520 720 600 800 690C745 610 762 560 762 455C765 270 670 120 500 110Z" fill="${hi}"/>
<path d="M500 225C385 235 318 335 322 465C326 590 395 690 500 700C605 690 674 590 678 465C682 335 615 235 500 225Z" fill="${K}"/>`;
const eyes=`<path d="M352 420C395 395 445 415 470 462C435 492 380 490 352 420Z" fill="#fff"/><path d="M648 400C602 372 552 405 530 462C570 495 628 482 648 400Z" fill="#fff"/>`;
const grin=c=>`<path d="M385 540C440 580 565 582 628 515C622 590 565 635 500 635C440 635 398 595 385 540Z" fill="${c}"/><path d="M440 563L436 623M500 570L500 635M560 560L566 620M398 572C450 608 560 608 616 558" fill="none" stroke="${K}" stroke-width="9"/>`;
const hand=(x,y,c,f)=>`<g transform="translate(${x} ${y}) scale(${f*.72} .72)" fill="${c}" stroke="${K}" stroke-width="16" stroke-linejoin="round"><rect x="-22" y="-62" width="96" height="42" rx="21"/><rect x="-22" y="-22" width="106" height="42" rx="21"/><rect x="-22" y="18" width="92" height="42" rx="21"/></g>`;
const word=(t,x,y,f,fill,w,ex='')=>`<text x="${x}" y="${y}" font-size="${f}" text-anchor="middle" fill="${fill}" stroke="${K}" stroke-width="${w}" stroke-linejoin="round" paint-order="stroke" ${ex}>${t}</text>`;
// 1: capas do gibi aberto, nome dividido GIBI / ZEIRA
const A=`<defs>${grad('g1','#ffc21a','#e2571b','#3a0f3f')}</defs><rect width="1000" height="1000" fill="url(#g1)"/>${ht('a','#1c0a26',30,.62,500,640)}
${hood('#4b2a7a','#1d1233','#6d42ad')}${eyes}${grin('#ffd21f')}
<g stroke="${K}" stroke-width="22" stroke-linejoin="round"><path d="M500 700C400 655 285 655 165 690L195 910C300 885 405 890 500 930Z" fill="#ffd21f"/><path d="M500 700C600 655 715 655 835 690L805 910C700 885 595 890 500 930Z" fill="#ff4a3d"/></g>
<g transform="rotate(3 340 800) skewY(3)">${word('GIBI',345,820,158,'#fff',26)}</g><g transform="rotate(-3 660 800) skewY(-3)">${word('ZEIRA',655,876,132,'#fff',26)}</g>
${hand(188,868,'#6d42ad',1)}${hand(812,868,'#6d42ad',-1)}`;
// 2: rosto escondido atrás do gibi fechado, nome inteiro
const B=`<defs>${grad('g2','#ff7ab8','#c2186b','#330a3a')}</defs><rect width="1000" height="1000" fill="url(#g2)"/>${ht('b','#0a0c28',30,.62,500,600)}
<g transform="translate(0 -28)">${hood('#138a72','#06302f','#2fd6ad')}<g transform="translate(0 -10) translate(500 440) scale(1.12) translate(-500 -440)">${eyes}</g></g>
<g transform="rotate(-4 500 740)"><rect x="150" y="545" width="700" height="400" rx="14" fill="#fff" stroke="${K}" stroke-width="22" transform="translate(16 14)"/><rect x="150" y="545" width="700" height="400" rx="14" fill="#ffd21f" stroke="${K}" stroke-width="22"/>
<g opacity=".55"><clipPath id="q"><rect x="161" y="556" width="678" height="378"/></clipPath><g clip-path="url(#q)">${rays('#ff9d1c',22,500,745)}</g></g>
${word('GIBIZEIRA',500,745,168,'#ff2e45',28)}
<g transform="translate(500 800) scale(.95)"><path d="M-125 0C-60 34 65 34 130 -8C122 62 62 100 0 100C-60 100 -112 62 -125 0Z" fill="${K}"/><path d="M-106 15C-50 40 60 40 110 5L98 38C50 64 -48 66 -90 42Z" fill="#fff"/></g></g>
${hand(180,868,'#2fd6ad',1)}${hand(858,820,'#2fd6ad',-1)}`;
// 3: fantasminha de máscara
const C=`<defs>${grad('g3','#a45cff','#4b1d9e','#150a33')}</defs><rect width="1000" height="1000" fill="url(#g3)"/>${ht('c','#0c0522',30,.62,500,600)}
<path d="M500 85C310 85 205 235 205 430C205 620 180 760 120 1010L880 1010C820 760 795 620 795 430C795 235 690 85 500 85Z" fill="#f4f1ff" stroke="${K}" stroke-width="24"/>
<path d="M590 100C705 150 750 290 750 430C750 640 780 800 830 1005L880 1005C820 760 795 620 795 430C795 250 710 115 590 100Z" fill="#c3b4ee"/>
<path d="M222 340C330 275 430 300 500 345C570 300 670 275 778 340C792 420 760 500 670 508C600 512 545 480 500 438C455 480 400 512 330 508C240 500 208 420 222 340Z" fill="${K}"/>
<path d="M292 388C340 350 410 372 440 425C395 465 320 458 292 388Z" fill="#ffd21f"/><path d="M708 375C655 345 590 370 560 425C605 465 685 455 708 375Z" fill="#ffd21f"/>
<path d="M375 552C450 590 580 585 655 525C650 615 580 655 505 655C435 652 385 615 375 552Z" fill="${K}"/><path d="M396 572C460 604 575 598 636 553L624 585C570 622 455 624 408 596Z" fill="#fff"/>
<g stroke="${K}" stroke-width="22" stroke-linejoin="round"><path d="M500 715C400 675 285 675 165 705L195 925C300 900 405 905 500 945Z" fill="#ff2e55"/><path d="M500 715C600 675 715 675 835 705L805 925C700 900 595 905 500 945Z" fill="#ff7a1c"/></g>
<g transform="rotate(3 340 800) skewY(3)">${word('GIBI',345,836,158,'#ffe14a',26)}</g><g transform="rotate(-3 660 800) skewY(-3)">${word('ZEIRA',655,892,132,'#ffe14a',26)}</g>
${hand(188,883,'#f4f1ff',1)}${hand(812,883,'#f4f1ff',-1)}`;
const S=(x,w=1000)=>`<svg width="${w}" height="${w}" viewBox="0 0 1000 1000">${x}</svg>`;
// capa: moldura + faixa, palavra-chave gigante
const capa=(p,x)=>`${css}<body style="background:transparent"><svg width="1080" height="1920"><defs><linearGradient id="f" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${K}" stop-opacity="0"/><stop offset=".45" stop-color="${K}" stop-opacity=".88"/><stop offset="1" stop-color="${K}"/></linearGradient><clipPath id="c"><circle cx="500" cy="500" r="500"/></clipPath></defs>
<rect y="820" width="1080" height="1100" fill="url(#f)"/>
<g text-anchor="middle" stroke-linejoin="round" paint-order="stroke" transform="rotate(-4 540 1200)"><text x="540" y="1150" font-size="190" fill="#fff" stroke="${K}" stroke-width="34">ELE SURTOU</text><text x="540" y="1375" font-size="250" fill="${p[0]}" stroke="${K}" stroke-width="38">DE VEZ</text></g>
<g transform="translate(540 1500)"><rect x="-190" y="-42" width="380" height="96" rx="48" fill="${p[1]}" stroke="${K}" stroke-width="8"/><text y="32" text-anchor="middle" font-size="68" fill="#fff">CAPÍTULO 1</text></g>
</svg></body>`;
(async()=>{const b=await chromium.launch();const s=async(h,w,H,f,t)=>{const p=await b.newPage({viewport:{width:w,height:H}});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:O+f,omitBackground:!!t});await p.close()};
const L={A,B,C},P={A:['#ffd21f','#6d42ad'],B:['#ffd21f','#138a72'],C:['#ffd21f','#7a35d6']};
const u=f=>'data:image/png;base64,'+fs.readFileSync(O+f).toString('base64');let col='',i=0;
for(const k in L){i++;await s(css+S(L[k]),1000,1000,`foto-${i}.png`);await s(capa(P[k]),1080,1920,`capa-${i}.png`,1);
col+=`<div style="width:340px;text-align:center"><div style="font-size:64px;color:#fff">${i}</div><img src="${u(`foto-${i}.png`)}" width=340 style="border-radius:50%"><div style="margin:16px"><img src="${u(`foto-${i}.png`)}" width=56 style="border-radius:50%"></div><img src="${u(`capa-${i}.png`)}" width=150 style="background:linear-gradient(#8a93b5,#5a5f80);border-radius:14px"></div>`}
await s(css+`<body style="background:#23222b;display:flex;gap:20px;padding:16px 20px">${col}`,1100,800,'opcoes.png');await b.close()})()
