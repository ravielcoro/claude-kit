const {chromium}=require('playwright');const fs=require('fs');const O='out/';
const F='data:font/woff2;base64,'+fs.readFileSync('b.woff2').toString('base64');
const css=`<style>@font-face{font-family:B;src:url(${F})}*{margin:0}body{font-family:B;overflow:hidden}svg{display:block}</style>`;
const K='#0d0b12';
const ht=(id,c,s,r,cx=500,cy=500)=>{let o='';for(let y=-10;y<1010/(s*.87);y++)for(let x=-1;x<1010/s;x++){const X=x*s+(y%2?s/2:0),Y=y*s*.87;const d=Math.hypot(X-cx,Y-cy)/640;const q=Math.max(0,Math.min(1,(d-.45)*1.6))*s*r;if(q>1)o+=`<circle cx="${X.toFixed(1)}" cy="${Y.toFixed(1)}" r="${q.toFixed(1)}"/>`}return `<g fill="${c}">${o}</g>`};
const rays=(c,n=18,cx=500,cy=520)=>{let o='';for(let i=0;i<n;i++){const a=i*2*Math.PI/n,b=a+Math.PI/n;o+=`<path d="M${cx} ${cy}L${cx+1100*Math.cos(a)} ${cy+1100*Math.sin(a)}L${cx+1100*Math.cos(b)} ${cy+1100*Math.sin(b)}Z"/>`}return `<g fill="${c}">${o}</g>`};
// A: narrador encapuzado lendo gibi que brilha
const A=`<defs><radialGradient id="g" cx=".5" cy=".86" r=".75"><stop offset="0" stop-color="#ffc21a"/><stop offset=".45" stop-color="#e2571b"/><stop offset="1" stop-color="#3a0f3f"/></radialGradient>
<linearGradient id="h" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#4b2a7a"/><stop offset="1" stop-color="#1d1233"/></linearGradient></defs>
<rect width="1000" height="1000" fill="url(#g)"/>${ht('a','#1c0a26',30,.62,500,640)}
<path d="M500 110C330 120 235 270 238 455C240 560 205 640 95 760L95 1010L905 1010L905 760C795 640 760 560 762 455C765 270 670 120 500 110Z" fill="url(#h)" stroke="${K}" stroke-width="24" stroke-linejoin="round"/>
<path d="M500 112C560 150 640 250 668 400C690 520 720 600 800 690C745 610 762 560 762 455C765 270 670 120 500 110Z" fill="#6d42ad"/>
<path d="M500 225C385 235 318 335 322 465C326 590 395 690 500 700C605 690 674 590 678 465C682 335 615 235 500 225Z" fill="${K}"/>
<path d="M352 420C395 395 445 415 470 462C435 492 380 490 352 420Z" fill="#fff"/><path d="M648 400C602 372 552 405 530 462C570 495 628 482 648 400Z" fill="#fff"/>
<path d="M385 560C440 600 565 602 628 535C622 610 565 655 500 655C440 655 398 615 385 560Z" fill="#ffd21f"/>
<path d="M440 583L436 643M500 590L500 655M560 580L566 640M398 592C450 628 560 628 616 578" fill="none" stroke="${K}" stroke-width="9"/>
<g stroke="${K}" stroke-width="22" stroke-linejoin="round"><path d="M500 760C410 705 290 700 175 740L215 1010L500 1010Z" fill="#ffd21f"/><path d="M500 760C590 705 710 700 825 740L785 1010L500 1010Z" fill="#ff4a3d"/></g>
<path d="M330 790L350 838L402 822L374 868L420 900L366 906L362 960L328 918L282 944L300 894L254 866L308 858Z" fill="#fff" stroke="${K}" stroke-width="12" stroke-linejoin="round"/>
<g fill="none" stroke="${K}" stroke-width="16" stroke-linecap="round"><path d="M560 800L740 778M565 860L735 840M570 920L690 906"/></g>
<g fill="#6d42ad" stroke="${K}" stroke-width="18"><path d="M140 850C190 815 250 850 240 900C232 945 170 950 140 920Z"/><path d="M860 850C810 815 750 850 760 900C768 945 830 950 860 920Z"/></g>`;
// B: balão de fala gargalhando
const B=`<rect width="1000" height="1000" fill="#e8202e"/>${rays('#c20f22')}${ht('b','#7d0716',30,.6)}
<g stroke-linejoin="round"><path id="bb" d="M505 135C735 120 880 265 875 455C870 640 730 755 540 762C470 830 385 885 265 905C320 850 340 800 335 735C195 690 122 580 125 450C130 270 290 145 505 135Z" fill="${K}" transform="translate(20 24)" stroke="${K}" stroke-width="26"/>
<path d="M505 135C735 120 880 265 875 455C870 640 730 755 540 762C470 830 385 885 265 905C320 850 340 800 335 735C195 690 122 580 125 450C130 270 290 145 505 135Z" fill="#fff" stroke="${K}" stroke-width="26"/></g>
<g fill="none" stroke="${K}" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"><path d="M270 295L400 355L275 410"/><path d="M730 280L600 345L728 398"/></g>
<path d="M240 465C400 500 610 498 765 450C770 610 650 700 505 702C365 700 248 610 240 465Z" fill="${K}" stroke="${K}" stroke-width="16" stroke-linejoin="round"/>
<path d="M268 484C410 512 600 510 738 470C736 500 730 520 722 540C590 575 415 576 283 548C274 528 270 506 268 484Z" fill="#fff"/>
<path d="M360 640C400 575 490 580 515 612C545 575 620 575 655 620C615 665 560 684 505 685C445 684 395 668 360 640Z" fill="#ff5a4d"/>
<path d="M170 395C110 400 85 450 115 480C150 505 190 455 170 395Z M832 380C890 385 918 432 890 465C855 492 812 440 832 380Z" fill="#39c2ff" stroke="${K}" stroke-width="14"/>`;
// C: monograma GZ estilo gibi
let st='';for(let i=0;i<32;i++){const a=i*Math.PI/16-.1,r=i%2?345:(i%4?430:468);st+=`${(500+r*Math.cos(a)).toFixed(0)},${(500+r*Math.sin(a)*.95).toFixed(0)} `}
const T=(f,s,w,dx=0)=>`<g transform="translate(${500+dx} ${675+dx}) rotate(-7) skewX(-6)" font-size="500" text-anchor="middle" fill="${f}" stroke="${s}" stroke-width="${w}" stroke-linejoin="round" paint-order="stroke"><text x="-10" y="0" letter-spacing="-6">GZ</text></g>`;
const C=`<rect width="1000" height="1000" fill="#12101c"/><g opacity=".9">${rays('#1d1a30',20)}</g>${ht('c','#2de2c5',30,.5)}
<polygon points="${st}" fill="${K}" transform="translate(18 20)"/><polygon points="${st}" fill="#ffd21f" stroke="${K}" stroke-width="22" stroke-linejoin="round"/>
${T(K,K,56,22)}${T('#ff2e55',K,56)}${T('#ff2e55','#fff',14)}`;
const S=(x,w=1000)=>`<svg width="${w}" height="${w}" viewBox="0 0 1000 1000">${x}</svg>`;
// capa: moldura + faixa, palavra-chave gigante
const capa=(p,x)=>`${css}<body style="background:transparent"><svg width="1080" height="1920"><defs><linearGradient id="f" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="${K}" stop-opacity="0"/><stop offset=".45" stop-color="${K}" stop-opacity=".88"/><stop offset="1" stop-color="${K}"/></linearGradient><clipPath id="c"><circle cx="500" cy="500" r="500"/></clipPath></defs>
<rect y="820" width="1080" height="1100" fill="url(#f)"/>
<g text-anchor="middle" stroke-linejoin="round" paint-order="stroke" transform="rotate(-4 540 1200)"><text x="540" y="1150" font-size="190" fill="#fff" stroke="${K}" stroke-width="34">ELE SURTOU</text><text x="540" y="1375" font-size="250" fill="${p[0]}" stroke="${K}" stroke-width="38">DE VEZ</text></g>
<g transform="translate(540 1500)"><rect x="-190" y="-42" width="380" height="96" rx="48" fill="${p[1]}" stroke="${K}" stroke-width="8"/><text y="32" text-anchor="middle" font-size="68" fill="#fff">CAPÍTULO 1</text></g>
</svg></body>`;
(async()=>{const b=await chromium.launch();const s=async(h,w,H,f,t)=>{const p=await b.newPage({viewport:{width:w,height:H}});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:O+f,omitBackground:!!t});await p.close()};
const L={A,B,C},P={A:['#ffd21f','#6d42ad'],B:['#ff3b46','#e8202e'],C:['#ffd21f','#ff2e55']};
const u=f=>'data:image/png;base64,'+fs.readFileSync(O+f).toString('base64');let col='',i=0;
for(const k in L){i++;await s(css+S(L[k]),1000,1000,`foto-${i}.png`);await s(capa(P[k]),1080,1920,`capa-${i}.png`,1);
col+=`<div style="width:340px;text-align:center"><div style="font-size:64px;color:#fff">${i}</div><img src="${u(`foto-${i}.png`)}" width=320 style="border-radius:50%"><div style="margin:16px"><img src="${u(`foto-${i}.png`)}" width=56 style="border-radius:50%"></div><img src="${u(`capa-${i}.png`)}" width=300 style="background:linear-gradient(#8a93b5,#5a5f80);border-radius:14px"></div>`}
await s(css+`<body style="background:#23222b;display:flex;gap:20px;padding:16px 20px">${col}`,1100,1100,'opcoes.png');await b.close()})()
