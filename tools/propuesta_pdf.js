// Propuesta para cliente en PDF (carta, 2 páginas), con imágenes de las muestras.
//   NODE_PATH=$(npm root -g) node tools/propuesta_pdf.js out/cliente/propuesta-datos.json   (datos reales, fuera de git)
//   o la plantilla: propuestas/hidraulica.json out/cliente/img out/cliente/Propuesta.pdf
// Diseño: 60 grafito/blanco · 30 azul acero · 10 naranja. Reglas de Impeccable: sin barras laterales, sin glifos como íconos,
// una sola familia de texto + una de titulares, sombras suaves.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [cfgPath, imgDir, outPdf] = process.argv.slice(2);
const C = JSON.parse(fs.readFileSync(cfgPath, 'utf8')), ROOT = path.resolve(__dirname, '..');
const url = p => 'file://' + path.resolve(p);
const img = n => url(path.join(imgDir, n));
const check = `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7" fill="none" stroke="#ff7a1a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const money = n => '$' + n.toLocaleString('en-US');
const html = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>
@font-face{font-family:Anton;src:url(${url(ROOT + '/engine3d/fonts/Anton.woff2')})}
@font-face{font-family:Inter;font-weight:400;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf)}
@font-face{font-family:Inter;font-weight:600;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf)}
@font-face{font-family:Inter;font-weight:800;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf)}
@page{size:Letter;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Inter;color:#1b1f24;font-size:10.5pt;line-height:1.45;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:8.5in;height:11in;position:relative;overflow:hidden;page-break-after:always}
.hero{background:#14181d;color:#f2f2ee;padding:.55in .6in .45in}
.brand{display:flex;justify-content:space-between;font-weight:600;font-size:9pt;color:#9fb4c6;letter-spacing:.02em}
h1{font-family:Anton;font-weight:400;font-size:40pt;line-height:1.02;margin:.26in 0 .1in;letter-spacing:-.005em}
h1 em{font-style:normal;color:#ff7a1a}
.lead{font-size:12pt;color:#c8d4de;max-width:5.6in;margin:0}
.samples{display:grid;grid-template-columns:1fr 1fr 1fr;gap:.18in;padding:.3in .6in .05in}
.samples figure{margin:0}
.samples img{width:100%;aspect-ratio:9/11.2;object-fit:cover;object-position:center 30%;border-radius:10px;box-shadow:0 8px 22px rgba(20,24,29,.28);display:block}
figcaption{font-size:8.5pt;color:#55606b;margin-top:.07in}
figcaption b{color:#1b1f24;display:block;font-size:9.5pt}
.body{padding:.18in .6in 0}
h2{font-family:Anton;font-weight:400;font-size:20pt;margin:.2in 0 .08in;color:#14181d;letter-spacing:.005em}
p{margin:0 0 .08in}
.two{display:grid;grid-template-columns:1fr 1fr;gap:.3in}
.foot{position:absolute;left:.6in;right:.6in;bottom:.4in;display:flex;justify-content:space-between;font-size:8.5pt;color:#7b8691;border-top:1px solid #dfe3e7;padding-top:.1in}
.offer{background:#14181d;color:#f2f2ee;border-radius:14px;padding:.3in .35in;margin:.45in .6in 0;display:grid;grid-template-columns:2.2in 1fr;gap:.3in;box-shadow:0 10px 26px rgba(20,24,29,.25)}
.price{font-family:Anton;font-size:56pt;line-height:1;color:#ff7a1a}
.price small{display:block;font-family:Inter;font-size:9.5pt;color:#9fb4c6;margin-top:.08in}
.price s{color:#9fb4c6}
.offer h3{margin:0 0 .1in;font-size:13pt;font-weight:800}
ul.ck{list-style:none;padding:0;margin:0}
ul.ck li{display:flex;gap:.08in;align-items:flex-start;margin:.045in 0}
ul.ck li svg{flex:none;margin-top:2px}
.bonus{margin-top:.12in;padding:.1in .14in;border:1.5px solid rgba(255,122,26,.7);border-radius:10px;font-size:9.5pt;color:#f2f2ee}
table{width:100%;border-collapse:collapse;font-size:10pt}
th{text-align:left;font-weight:600;color:#55606b;font-size:8.5pt;letter-spacing:.03em;text-transform:uppercase;border-bottom:1.5px solid #14181d;padding:.06in .05in}
td{padding:.08in .05in;border-bottom:1px solid #e3e7eb;vertical-align:top}
td.n{font-weight:800;white-space:nowrap}
td.p{font-weight:800;white-space:nowrap;color:#4b6a84}
ol{margin:0;padding-left:.22in}
ol li{margin:.03in 0}
.extras{font-size:9pt;color:#55606b;margin-top:.06in}
.cta{margin:.28in .6in 0;border:1.5px solid #d5dbe0;border-radius:14px;padding:.2in .3in;display:flex;justify-content:space-between;align-items:center}
.cta b{font-size:13pt}
.btn{background:#ff7a1a;color:#1a0d03;font-weight:800;border-radius:999px;padding:.11in .26in;font-size:11pt;white-space:nowrap}
</style></head><body>
<section class="page">
  <div class="hero">
    <div class="brand"><span>PROPUESTA DE VIDEO PROFESIONAL</span><span>${C.fecha}</span></div>
    <h1>Videos que muestran<br>la calidad de <em>su taller</em></h1>
    <p class="lead">${C.cliente === "su empresa" ? "Videos" : "Para " + C.cliente + ": videos"} de reparación y mantenimiento de cilindros hidráulicos, listos para redes sociales, su página web y Google.</p>
  </div>
  <div class="samples">
    <figure><img src="${img('anim0.jpg')}"><figcaption><b>Muestra 1 · Animación 3D</b>El cilindro por dentro: barril, vástago, pistón, sellos y aceite.</figcaption></figure>
    <figure><img src="${img('anim1.jpg')}"><figcaption><b>Proceso de reparación</b>Desarmado, inspección, pulido y cromado, sellos nuevos y prueba de presión.</figcaption></figure>
    <figure><img src="${img(fs.existsSync(path.join(imgDir, 'reel.jpg')) ? 'reel.jpg' : 'anim2.jpg')}"><figcaption><b>Muestra 2 · Reel antes y después</b>Se arma con los videos de su propio taller, grabados con el celular.</figcaption></figure>
  </div>
  <div class="body two">
    <div><h2>Por qué video</h2>
      <p>Quien busca reparar un cilindro elige al taller que le da confianza. Un video del cilindro <b>antes y después</b> demuestra la calidad del trabajo mejor que un anuncio de texto.</p>
      <p>Pocos talleres del sector publican videos, así que su empresa se distingue desde el primer mes.</p></div>
    <div><h2>Qué incluye cada video</h2>
      <ul class="ck">
        <li>${check}<span>Su logo, colores, teléfono y botón de “Cotiza hoy”.</span></li>
        <li>${check}<span>Subtítulos animados en español; versión en inglés opcional.</span></li>
        <li>${check}<span>Música original, sin problemas de derechos de autor.</span></li>
        <li>${check}<span>Formato vertical para Instagram, Facebook y TikTok, y horizontal para web y YouTube.</span></li>
      </ul></div>
  </div>
  <div class="foot"><span>${C.remitente} · ${C.telefono}${C.correo ? ' · ' + C.correo : ''}</span><span>1 / 2</span></div>
</section>
<section class="page">
  <div class="offer">
    <div class="price">${money(C.precio_inicio)}<small>primer mes · precio normal <s>${money(C.precio_normal)}</s><br>sin contrato a largo plazo</small></div>
    <div><h3>Oferta de arranque</h3>
      <ul class="ck">
        <li>${check}<span>4 reels cortos de 15 a 30 segundos: antes y después, proceso de reparación y consejos de mantenimiento.</span></li>
        <li>${check}<span>Edición completa, su marca en cada video y entrega lista para publicar.</span></li>
        <li>${check}<span>Hasta 2 rondas de cambios por video.</span></li>
      </ul>
      <div class="bonus"><b>Bono:</b> la animación 3D del cilindro, personalizada con su logo y datos (valor de $500), si confirma antes del ${C.valida_hasta}.</div></div>
  </div>
  <div class="body">
    <h2>Planes mensuales después del primer mes</h2>
    <table><thead><tr><th>Plan</th><th>Precio por mes</th><th>Incluye</th></tr></thead><tbody>
      ${C.planes.map(([n, p, d]) => `<tr><td class="n">${n}</td><td class="p">${money(p)}</td><td>${d}</td></tr>`).join('')}
    </tbody></table>
    <p class="extras">Extras opcionales: ${C.extras}.</p>
    <div class="two">
      <div><h2>Cómo trabajamos</h2><ol>
        <li>El taller graba clips cortos con el celular: el cilindro al llegar, el proceso y el resultado.</li>
        <li>Nos los envía por WhatsApp o en una carpeta compartida.</li>
        <li>Editamos: cortes, subtítulos, música, logo y formatos.</li>
        <li>Entregamos en 3 a 5 días hábiles, listos para publicar.</li></ol></div>
      <div><h2>Condiciones</h2><ul class="ck">
        <li>${check}<span>50% al empezar el mes y 50% a la entrega. Cancelación con 15 días de aviso.</span></li>
        <li>${check}<span>Los videos son de su empresa y los puede usar donde quiera.</span></li>
        <li>${check}<span>Su material es privado. Solo se muestra en un portafolio con su permiso por escrito.</span></li>
        <li>${check}<span>No incluye publicar en sus redes ni el costo de anuncios pagados.</span></li></ul></div>
    </div>
  </div>
  <div class="cta"><div><b>Para empezar:</b> su confirmación, su logo y los primeros clips del taller.<br><span style="color:#55606b">${C.remitente} · ${C.telefono}${C.correo ? ' · ' + C.correo : ''}</span></div><span class="btn">Empezamos el lunes</span></div>
  <div class="foot"><span>Propuesta válida hasta el ${C.valida_hasta}</span><span>2 / 2</span></div>
</section></body></html>`;
(async () => {
  const tmp = path.join(path.dirname(outPdf), '.propuesta.html'); fs.writeFileSync(tmp, html);
  const b = await chromium.launch(); const p = await b.newPage(); await p.goto('file://' + path.resolve(tmp)); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: outPdf, format: 'Letter', printBackground: true });
  if (process.env.PREVIEW) { await p.setViewportSize({ width: 816, height: 1056 * 2 }); await p.screenshot({ path: process.env.PREVIEW, fullPage: true }); }
  await b.close(); fs.unlinkSync(tmp); console.log('PDF listo:', outPdf);
})();
