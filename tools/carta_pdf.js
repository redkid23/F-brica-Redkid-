// Carta de presentación en PDF (carta, 1 página, inglés) para un taller.
//   NODE_PATH=$(npm root -g) node tools/carta_pdf.js datos.json salida.pdf
// datos.json (vive en out/, fuera de git): { empresa, gancho, remitente, telefono, correo, fecha }
// Diseño: 60 grafito/blanco · 30 azul acero · 10 naranja. Sin barras laterales, íconos dibujados, sombras suaves.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [cfgPath, outPdf] = process.argv.slice(2);
const C = JSON.parse(fs.readFileSync(cfgPath, 'utf8')), ROOT = path.resolve(__dirname, '..');
const T = (k, d) => (C.textos && C.textos[k]) || d;   // textos por rubro (por defecto: talleres hidráulicos)
const url = p => 'file://' + path.resolve(p);
const check = `<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7" fill="none" stroke="#ff7a1a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const contacto = [C.remitente, C.telefono, C.correo].filter(Boolean).join(' · ');
const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>
@font-face{font-family:Anton;src:url(${url(ROOT + '/engine3d/fonts/Anton.woff2')})}
@font-face{font-family:Inter;font-weight:400;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf)}
@font-face{font-family:Inter;font-weight:600;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
@font-face{font-family:Inter;font-weight:800;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf)}
@page{size:Letter;margin:0}*{box-sizing:border-box}
body{margin:0;font-family:Inter;color:#1b1f24;font-size:11pt;line-height:1.55;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:8.5in;height:11in;position:relative;overflow:hidden}
.top{background:#14181d;color:#f2f2ee;padding:.5in .75in .4in}
.brand{display:flex;justify-content:space-between;font-weight:600;font-size:9pt;color:#9fb4c6;letter-spacing:.04em}
.logo{font-family:Anton;font-size:30pt;letter-spacing:.01em;margin-top:.18in;line-height:1}
.logo em{font-style:normal;color:#ff7a1a}
.sub{color:#c8d4de;font-size:10.5pt;margin-top:.06in}
.body{padding:.45in .75in 0}
p{margin:0 0 .14in}
h2{font-family:Anton;font-weight:400;font-size:17pt;margin:.22in 0 .08in;color:#14181d}
ul{list-style:none;padding:0;margin:0 0 .1in}
li{display:flex;gap:.1in;align-items:flex-start;margin:.05in 0}li svg{flex:none;margin-top:4px}
.box{margin-top:.2in;background:#eef2f5;border-radius:12px;padding:.18in .24in;color:#1b1f24}
.box b{color:#4b6a84}
.firma{margin-top:.3in}.firma b{font-size:12pt;display:block}.firma span{color:#55606b;font-size:10pt}
.foot{position:absolute;left:.75in;right:.75in;bottom:.45in;display:flex;justify-content:space-between;font-size:8.5pt;color:#7b8691;border-top:1px solid #dfe3e7;padding-top:.1in}
</style></head><body><section class="page">
<div class="top"><div class="brand"><span>COVER LETTER</span><span>${C.fecha}</span></div>
<div class="logo">REDKID <em>MEDIA</em></div><div class="sub">Videos and 3D animation for repair shops</div></div>
<div class="body">
<p>Dear ${C.empresa} team,</p>
<p>My name is ${C.remitente}. ${T('quien', 'I create short videos and 3D animations for hydraulic and equipment repair shops in South Florida.')} ${C.gancho}</p>
<p>${T('porque', 'Today, most customers look a shop up online before they call. A clear video of how you repair a cylinder shows your quality and builds trust before the first phone call.')}</p>
<p>To show you what I mean, <b>I made a free sample video with your company's name on it</b>. ${T('muestra', 'It shows the full repair process in one continuous walk through the shop:')}</p>
<ul>
<li>${check}<span>${T('p1', 'Disassembly, inspection and honing of the barrel')}</span></li>
<li>${check}<span>${T('p2', 'Rod polishing and re-chroming, new seals in the exact size')}</span></li>
<li>${check}<span>${T('p3', 'Reassembly and pressure test with zero leaks, ending with your name and phone')}</span></li>
</ul>
<h2>What's enclosed</h2>
<ul>
<li>${check}<span><b>Your sample video</b> ${T('video', '(preview version, 34 seconds, vertical for Instagram, Facebook and TikTok)')}.</span></li>
<li>${check}<span><b>A short proposal</b> with simple monthly plans and a starter offer.</span></li>
</ul>
<div class="box">If you like it, I can deliver the full-quality video and start making regular videos with your own shop's clips. <b>No long-term contract.</b></div>
<p style="margin-top:.24in">I would be happy to talk for 10 minutes, by phone or in person at your shop. Thank you for your time.</p>
<div class="firma">Sincerely,<b>${C.remitente}</b><span>RedKid Media · ${[C.telefono, C.correo].filter(Boolean).join(' · ')}</span></div>
</div>
<div class="foot"><span>${contacto}</span><span>RedKid Media</span></div>
</section></body></html>`;
(async () => {
  const tmp = path.join(path.dirname(outPdf), '.carta.html'); fs.writeFileSync(tmp, html);
  const b = await chromium.launch(); const p = await b.newPage(); await p.goto('file://' + path.resolve(tmp)); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: outPdf, format: 'Letter', printBackground: true }); await b.close(); fs.unlinkSync(tmp); console.log('PDF listo:', outPdf);
})();
