const {chromium}=require('playwright');const fs=require('fs');const O=process.argv[2];
const F='data:font/woff2;base64,'+fs.readFileSync('b.woff2').toString('base64');
const css=`<style>@font-face{font-family:B;src:url(${F})}*{margin:0}body{font-family:B;overflow:hidden}svg{display:block}</style>`;
const dots=(id,c,s)=>`<pattern id="${id}" width="${s}" height="${s}" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="${s/2}" cy="${s/2}" r="${s*.2}" fill="${c}"/></pattern>`;
const book=`<g stroke="#17131f" stroke-width="20" stroke-linejoin="round" stroke-linecap="round">
<path d="M500 300C410 235 290 225 190 262L190 690C290 655 410 665 500 730Z" fill="#ffd21f"/><path d="M500 300C590 235 710 225 810 262L810 690C710 655 590 665 500 730Z" fill="#ffe36b"/>
<path d="M190 690C290 655 410 665 500 730C590 665 710 655 810 690L810 735C710 700 590 712 500 775C410 712 290 700 190 735Z" fill="#fff"/>
<path d="M500 300L500 470" fill="none" stroke-width="12"/>
<circle cx="370" cy="415" r="82" fill="#fff"/><circle cx="636" cy="400" r="98" fill="#fff"/></g>
<circle cx="392" cy="432" r="32" fill="#17131f"/><circle cx="612" cy="418" r="40" fill="#17131f"/><circle cx="404" cy="420" r="10" fill="#fff"/><circle cx="626" cy="404" r="13" fill="#fff"/>
<path d="M330 545C420 590 590 590 690 525C690 640 590 690 500 690C410 690 345 640 330 545Z" fill="#17131f"/><path d="M430 672C450 610 560 600 600 655C570 685 530 692 500 690C475 690 450 684 430 672Z" fill="#ff4d5e"/>
<path d="M352 556C430 588 585 588 670 541L664 575C590 612 430 612 360 586Z" fill="#fff"/>
<path d="M300 318C335 296 385 298 425 322" fill="none" stroke="#17131f" stroke-width="24" stroke-linecap="round"/>`;
const foto=`${css}<svg width="1000" height="1000"><defs>${dots('d','#7b45d6',44)}</defs><rect width="1000" height="1000" fill="#5b2bb5"/><rect width="1000" height="1000" fill="url(#d)"/><g transform="translate(500 500) scale(1.02) rotate(-6) translate(-500 -500)">${book}</g></svg>`;
const capa=(t,n)=>`${css}<body style="background:transparent"><svg width="1080" height="1920"><defs>${dots('e','#7b45d6',40)}</defs>
<g transform="rotate(-4 540 1150)"><rect x="110" y="985" width="860" height="330" rx="18" fill="#17131f"/><rect x="95" y="965" width="860" height="330" rx="18" fill="#ffd21f" stroke="#17131f" stroke-width="12"/>${t.map((l,i)=>`<text x="525" y="${1105+i*135}" text-anchor="middle" font-size="140" fill="#17131f">${l}</text>`).join('')}</g>
<g transform="rotate(-4 540 1150)"><rect x="130" y="875" width="330" height="110" rx="14" fill="#5b2bb5" stroke="#17131f" stroke-width="10"/><text x="295" y="955" text-anchor="middle" font-size="76" fill="#fff">${n}</text></g></svg>`;
(async()=>{const b=await chromium.launch();const s=async(h,w,H,f,t)=>{const p=await b.newPage({viewport:{width:w,height:H}});await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:f,omitBackground:!!t})};
await s(foto,1000,1000,O+'/foto-perfil.png');
await s(capa(['ELE SURTOU','DE VEZ'],'CAP. 1'),1080,1920,O+'/capa-cap-1.png',1);
const i=f=>'data:image/png;base64,'+fs.readFileSync(O+'/'+f).toString('base64');
await s(`<body style="margin:0;background:#222;display:flex;gap:40px;align-items:center;padding:20px"><img src="${i('foto-perfil.png')}" width=420 style="border-radius:50%"><img src="${i('foto-perfil.png')}" width=60 style="border-radius:50%"><img src="${i('capa-cap-1.png')}" height=800 style="background:#667">`,1100,850,'check.png');await b.close()})()
