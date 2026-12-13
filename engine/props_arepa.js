// Props for Venezuelan recipes (arepas & co.)
const AREPA = { raw: '#F2E3C0', rawSide: '#E3CC9A', toast: '#EAC889', toastSide: '#D2A55E', fill: '#D2DF9A', fillD: '#9DB25A', shred: '#EED6AE', shredD: '#C9A676' };

function disc(x, y, r, h, top, side, spots = 0, seed = 1) {
  const ry = r * 0.42;
  ctx.beginPath(); ctx.moveTo(x - r, y); ctx.lineTo(x - r, y + h); ctx.ellipse(x, y + h, r, ry, 0, Math.PI, 0, true); ctx.lineTo(x + r, y); ctx.closePath(); fs(side, C.ink, 7);
  ell(x, y, r, ry); fs(top, C.ink, 7);
  if (spots > 0) for (let i = 0; i < 14; i++) {
    const a = rnd(i + seed) * 6.28, d = Math.sqrt(rnd(i + seed + 20)) * .78;
    ell(x + Math.cos(a) * r * d, y + Math.sin(a) * ry * d, 10 + 12 * rnd(i + seed + 40), 5 + 5 * rnd(i + seed + 60), rnd(i) * 2);
    fs(`rgba(120,60,15,${0.45 * spots})`);
  }
}
function arepaDisc(x, y, r, toast = 0, seed = 1) {
  disc(x, y, r, r * 0.3, mix(AREPA.raw, AREPA.toast, toast), mix(AREPA.rawSide, AREPA.toastSide, toast), toast, seed);
}
function flecks(cx, cy, rx, ry, n, seed) {
  for (let i = 0; i < n; i++) {
    const a = rnd(i + seed) * 6.28, d = Math.sqrt(rnd(i + seed + 3)) * .85, x = cx + Math.cos(a) * rx * d, y = cy + Math.sin(a) * ry * d;
    if (i % 3 === 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rnd(i) * 3); rr(-14, -3, 28, 7, 3); fs(AREPA.shred, AREPA.shredD, 2); ctx.restore(); }
    else if (i % 3 === 1) { circ(x, y, 5); fs('#3E8E41'); }
    else { circ(x, y, 7); fs('#7FAE45'); }
  }
}
// open: 0 closed .. 1 wide open ; fill: 0..1 amount of filling
function arepaOpen(x, y, s, open, fill, toast = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const r = 150, h = 24;
  disc(0, 40, r, h, mix(AREPA.raw, '#F6EBD2', .5), mix(AREPA.rawSide, AREPA.toastSide, toast), 0);
  if (fill > 0) {
    const ry = 16 + 46 * fill;
    ell(0, 40 - ry * .35, r * (.86 + .12 * fill), ry); fs(AREPA.fill, C.ink, 6);
    ctx.save(); ell(0, 40 - ry * .35, r * (.86 + .12 * fill), ry); ctx.clip(); flecks(0, 40 - ry * .35, r * .9, ry, Math.floor(46 * fill), 3); ctx.restore();
  }
  ctx.save(); ctx.translate(-r, 40 - h - (fill > 0 ? 20 + 40 * fill : 0)); ctx.rotate(-open * 0.9);
  disc(r, 0, r, h, mix(AREPA.raw, AREPA.toast, toast), mix(AREPA.rawSide, AREPA.toastSide, toast), toast, 9);
  ctx.restore();
  ctx.restore();
}
function arepaStuffed(x, y, s) { arepaOpen(x, y, s, 0.32, 1); }
function budare(cx, cy, r) {
  const ry = r * 0.42, d = 20;
  ctx.beginPath(); ctx.moveTo(cx - r, cy); ctx.lineTo(cx - r, cy + d); ctx.ellipse(cx, cy + d, r, ry, 0, Math.PI, 0, true); ctx.lineTo(cx + r, cy); ctx.closePath(); fs('#232326', C.ink, 8);
  ell(cx, cy, r, ry); fs('#38383D', C.ink, 8);
  ctx.beginPath(); ctx.ellipse(cx, cy, r * .9, ry * .86, 0, Math.PI * 1.1, Math.PI * 1.45); ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 6; ctx.stroke();
}
function bowl(cx, cy, r, inner) {
  const ry = r * 0.32;
  ctx.beginPath(); ctx.moveTo(cx - r, cy); ctx.bezierCurveTo(cx - r, cy + r * .95, cx + r, cy + r * .95, cx + r, cy); ctx.closePath(); fs('#FFFFFF', C.ink, 8);
  ctx.save(); ctx.beginPath(); ctx.moveTo(cx - r, cy); ctx.bezierCurveTo(cx - r, cy + r * .95, cx + r, cy + r * .95, cx + r, cy); ctx.closePath(); ctx.clip();
  ctx.beginPath(); ctx.moveTo(cx - r, cy + r * .28); ctx.bezierCurveTo(cx - r * .6, cy + r * .5, cx + r * .6, cy + r * .5, cx + r, cy + r * .28);
  ctx.strokeStyle = '#3D7BE0'; ctx.lineWidth = 22; ctx.stroke(); ctx.strokeStyle = C.red; ctx.lineWidth = 8; ctx.stroke(); ctx.restore();
  ell(cx, cy, r, ry); fs('#ECE6DD', C.ink, 8);
  if (inner) { ctx.save(); ell(cx, cy, r - 6, ry - 4); ctx.clip(); inner(cx, cy, r - 6, ry - 4); ctx.restore(); ell(cx, cy, r, ry); fs(null, C.ink, 8); }
}
function fork(x, y, rot, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rr(-9, -200, 18, 150, 9); fs('#C9CCD1', C.ink, 5); rr(-26, -60, 52, 26, 10); fs('#C9CCD1', C.ink, 5);
  for (let i = -1; i <= 1; i++) { rr(i * 17 - 5, -40, 10, 60, 5); fs('#C9CCD1', C.ink, 4); }
  ctx.restore();
}
function shredPile(cx, cy, w, h, n, seed) {
  for (let i = 0; i < n; i++) {
    const x = cx + (rnd(i + seed) - .5) * w * (0.5 + .5 * rnd(i + 7)), y = cy + (rnd(i + seed + 5) - .5) * h - rnd(i + 9) * h * .3;
    ctx.save(); ctx.translate(x, y); ctx.rotate((rnd(i + seed + 2) - .5) * 1.6);
    ctx.beginPath(); ctx.moveTo(-30, 0); ctx.bezierCurveTo(-10, -10, 10, 10, 30, 0);
    ctx.lineCap = 'round'; ctx.strokeStyle = AREPA.shredD; ctx.lineWidth = 15; ctx.stroke(); ctx.strokeStyle = AREPA.shred; ctx.lineWidth = 9; ctx.stroke();
    ctx.restore();
  }
}
function flourBag(x, y, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  rr(-80, -110, 160, 230, 10); fs('#FFF7E2', C.ink, 7);
  ctx.beginPath(); ctx.moveTo(-80, -110); ctx.lineTo(-60, -140); ctx.lineTo(60, -140); ctx.lineTo(80, -110); fs('#F3E7C8', C.ink, 6);
  rr(-80, -40, 160, 80, 0); fs(C.red); ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = '36px Anton'; ctx.fillText('HARINA', 0, -2); ctx.font = '22px Anton'; ctx.fillText('DE MAÍZ', 0, 28);
  rr(-80, -110, 160, 230, 10); fs(null, C.ink, 7);
  ctx.restore();
}
function glass(x, y, rot, level = .7) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.beginPath(); ctx.moveTo(-55, -90); ctx.lineTo(55, -90); ctx.lineTo(42, 90); ctx.lineTo(-42, 90); ctx.closePath(); fs('rgba(220,238,248,0.6)', C.ink, 6);
  ctx.save(); ctx.clip(); ctx.fillStyle = '#9FD0EA'; ctx.fillRect(-60, 90 - 180 * level, 120, 200); ctx.restore();
  ctx.beginPath(); ctx.moveTo(-55, -90); ctx.lineTo(55, -90); ctx.lineTo(42, 90); ctx.lineTo(-42, 90); ctx.closePath(); fs(null, C.ink, 6);
  ctx.restore();
}
function avocado(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const egg = (k) => { ctx.beginPath(); ctx.moveTo(0, -90 * k); ctx.bezierCurveTo(45 * k, -90 * k, 70 * k, 20 * k, 65 * k, 45 * k); ctx.bezierCurveTo(55 * k, 95 * k, -55 * k, 95 * k, -65 * k, 45 * k); ctx.bezierCurveTo(-70 * k, 20 * k, -45 * k, -90 * k, 0, -90 * k); };
  egg(1); fs('#3F6B2A', C.ink, 6); egg(.85); fs('#CFE38A'); egg(.6); fs('#E9F2B0');
  circ(0, 30, 30); fs('#8A5A2B', C.ink, 5); circ(-8, 20, 8); fs('rgba(255,255,255,0.4)');
  ctx.restore();
}
function mayoJar(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rr(-60, -60, 120, 150, 26); fs('#FFFDF6', C.ink, 7);
  rr(-52, -92, 104, 38, 10); fs('#3D7BE0', C.ink, 6);
  rr(-60, -10, 120, 56, 0); fs('#F5C542'); ctx.textAlign = 'center'; ctx.fillStyle = C.ink; ctx.font = '34px Anton'; ctx.fillText('MAYO', 0, 30);
  rr(-60, -60, 120, 150, 26); fs(null, C.ink, 7);
  ctx.restore();
}
function onion(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(0, -85); ctx.bezierCurveTo(20, -50, 75, -30, 70, 15); ctx.bezierCurveTo(65, 70, -65, 70, -70, 15); ctx.bezierCurveTo(-75, -30, -20, -50, 0, -85); fs('#E9C7D9', C.ink, 6);
  ctx.strokeStyle = 'rgba(150,70,110,0.45)'; ctx.lineWidth = 4; for (const k of [-30, 0, 30]) { ctx.beginPath(); ctx.moveTo(k * .2, -70); ctx.quadraticCurveTo(k * 1.6, 0, k * .8, 58); ctx.stroke(); }
  ctx.restore();
}
function lime(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  circ(0, 0, 70); fs('#5AA83C', C.ink, 6); circ(0, 0, 58); fs('#D8EC8A');
  ctx.strokeStyle = '#F4FAD0'; ctx.lineWidth = 6; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * 54, Math.sin(a) * 54); ctx.stroke(); }
  circ(0, 0, 8); fs('#F4FAD0');
  ctx.restore();
}
function arepaPlate(cx, cy, s) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(60,30,10,0.25)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  ell(0, 60, 380, 165); fs('#fff'); ctx.shadowColor = 'transparent';
  ell(0, 60, 380, 165); fs(null, C.ink, 9); ell(0, 60, 290, 118); fs('#F7F5F2', 'rgba(29,29,31,0.15)', 5);
  lime(-250, 70, .45, .3); parsley(250, 80, .5);
  arepaStuffed(-115, -10, .82); arepaStuffed(130, 25, .88);
  ctx.restore();
}
