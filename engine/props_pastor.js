// Props for Mexican recipes (tacos al pastor & co.)
const PASTOR = {
  raw: '#F4A9A0', fat: '#FDE6DE', adobo: '#B8321E', sear: '#8E2A14', char: '#4A160A', grey: '#B9A49C',
  meat: ['#C8401E', '#D9582A', '#B3321A', '#E06A2C'], meatLine: '#6A1E0E',
  pine: '#F7D046', pineGold: '#E3A033', rind: '#B5823A', core: '#FBEBA6',
  tort: '#F3DC8E', tortD: '#D9B860', tortSpot: 'rgba(150,90,20,0.45)', chile: '#7A1C1A', chileD: '#4E0F0E',
  onion: '#FFFFFF', cil: '#3E9B47'
};

// Filete de cerdo. adobo 0..1 (crudo rosado -> rojo adobo), sear 0..1 (dorado + bordes oscuros)
function porkSlice(x, y, w, h, adobo = 0, sear = 0, rot = 0, seed = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  const path = () => { ctx.beginPath(); const N = 14;
    for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2, k = 1 + (rnd(i % N + seed) - .5) * .16;
      const px = Math.cos(a) * w / 2 * k, py = Math.sin(a) * h / 2 * k + Math.sin(a * 3 + seed) * h * .04;
      i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.closePath(); };
  let col = mix(PASTOR.raw, PASTOR.adobo, adobo); if (sear > 0) col = mix(PASTOR.adobo, '#C9491F', sear);
  path(); fs(col);
  ctx.save(); path(); ctx.clip();
  // veta de grasa
  ctx.beginPath(); ctx.moveTo(-w * .42, -h * .05); ctx.bezierCurveTo(-w * .15, -h * .35, w * .1, h * .25, w * .42, -h * .1);
  ctx.strokeStyle = sear > 0 ? mix('#E8806A', '#F08A3C', sear) : mix(PASTOR.fat, '#E8806A', adobo * .8); ctx.lineCap = 'round'; ctx.lineWidth = h * .13; ctx.stroke();
  if (sear > 0) {
    // bordes oscuros caramelizados
    path(); ctx.strokeStyle = `rgba(74,22,10,${.85 * sear})`; ctx.lineWidth = h * .2; ctx.stroke();
    for (let i = 0; i < 7; i++) { ell((rnd(i + seed + 30) - .5) * w * .7, (rnd(i + seed + 40) - .5) * h * .6, w * .06 + 6, h * .05 + 3, rnd(i) * 3); fs(`rgba(74,22,10,${.6 * sear})`); }
  }
  ctx.restore();
  path(); fs(null, C.ink, 6);
  ctx.restore();
}

function chile(x, y, s = 1, rot = 0, toast = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-70, -6); ctx.bezierCurveTo(-60, -30, 20, -30, 70, -4); ctx.bezierCurveTo(40, 6, 0, 26, -60, 22); ctx.bezierCurveTo(-78, 16, -78, 4, -70, -6); ctx.closePath();
  fs(mix('#A32A1C', '#6A1A12', toast), C.ink, 6);
  ctx.strokeStyle = 'rgba(0,0,0,0.3)'; ctx.lineWidth = 4;
  for (const k of [-30, 0, 30]) { ctx.beginPath(); ctx.moveTo(k - 8, -14); ctx.quadraticCurveTo(k + 4, 0, k - 4, 14); ctx.stroke(); }
  ell(-30, -12, 20, 5, -.1); fs('rgba(255,255,255,0.25)');
  rr(-92, -8, 26, 18, 6); fs('#7A8A3A', C.ink, 5);
  ctx.restore();
}
function achiote(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-50, -20); ctx.lineTo(-30, -38); ctx.lineTo(60, -38); ctx.lineTo(40, -20); ctx.closePath(); fs('#E0552C', C.ink, 6);
  ctx.beginPath(); ctx.moveTo(40, -20); ctx.lineTo(60, -38); ctx.lineTo(60, 12); ctx.lineTo(40, 30); ctx.closePath(); fs('#9E2A16', C.ink, 6);
  rr(-50, -20, 90, 50, 4); fs('#C8401E', C.ink, 6);
  ctx.restore();
}
// Rodaja de piña vista desde arriba (en perspectiva). gold 0..1 dorada a la plancha
function pineappleSlice(x, y, r, gold = 0, squash = .5) {
  ctx.save(); ctx.translate(x, y); ctx.scale(1, squash);
  circ(0, 0, r); fs(mix(PASTOR.rind, '#8A5A22', gold), C.ink, 6 / squash * .6);
  circ(0, 0, r * .84); fs(mix(PASTOR.pine, PASTOR.pineGold, gold));
  ctx.strokeStyle = mix('#E9B830', '#B86E1E', gold); ctx.lineWidth = 4;
  for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r * .3, Math.sin(a) * r * .3); ctx.lineTo(Math.cos(a) * r * .78, Math.sin(a) * r * .78); ctx.stroke(); }
  if (gold > 0) { ctx.strokeStyle = `rgba(110,50,10,${.6 * gold})`; ctx.lineWidth = 10; for (const k of [-.4, 0, .4]) { ctx.beginPath(); ctx.moveTo(-r * .7 + k * r, -r * .7); ctx.lineTo(r * .7 + k * r, r * .7); ctx.stroke(); } }
  circ(0, 0, r * .26); fs(mix(PASTOR.core, '#E7B25A', gold), C.ink, 4);
  ctx.restore();
}
function pineappleWhole(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (const [a, l] of [[-.6, 46], [-.25, 56], [0, 62], [.25, 56], [.6, 46]]) {
    ctx.save(); ctx.translate(0, -40); ctx.rotate(a);
    ctx.beginPath(); ctx.moveTo(-12, 0); ctx.quadraticCurveTo(-6, -l * .6, 0, -l); ctx.quadraticCurveTo(6, -l * .6, 12, 0); ctx.closePath(); fs('#4FA34A', C.ink, 5); ctx.restore();
  }
  ell(0, 15, 50, 62); fs('#F2B632', C.ink, 6);
  ctx.save(); ell(0, 15, 50, 62); ctx.clip(); ctx.strokeStyle = '#B5782A'; ctx.lineWidth = 4;
  for (let k = -5; k <= 5; k++) { ctx.beginPath(); ctx.moveTo(k * 22 - 70, -60); ctx.lineTo(k * 22 + 70, 90); ctx.stroke(); ctx.beginPath(); ctx.moveTo(k * 22 + 70, -60); ctx.lineTo(k * 22 - 70, 90); ctx.stroke(); }
  ctx.restore(); ell(0, 15, 50, 62); fs(null, C.ink, 6);
  ctx.restore();
}
// Tortilla plana (vista en perspectiva)
function tortilla(x, y, r, toast = .5, squash = .5, seed = 3) {
  ctx.save(); ctx.translate(x, y);
  ell(0, 6, r, r * squash); fs(PASTOR.tortD, C.ink, 6);
  ell(0, 0, r, r * squash); fs(PASTOR.tort, C.ink, 6);
  for (let i = 0; i < 9; i++) { const a = rnd(i + seed) * 6.28, d = Math.sqrt(rnd(i + seed + 9)) * .75;
    ell(Math.cos(a) * r * d, Math.sin(a) * r * squash * d, 7 + 6 * rnd(i + seed + 4), 4 + 3 * rnd(i + seed + 5), rnd(i) * 3); fs(`rgba(150,90,20,${.45 * toast})`); }
  ctx.restore();
}
function tortillaStack(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (let i = 0; i < 3; i++) tortilla(0, 24 - i * 18, 78, .7, .42, i * 7);
  ctx.restore();
}
// Montón de carne al pastor picada: trocitos rojo-naranja con puntas tostadas (crisp 0..1)
function meatBit(x, y, s, rot, i, crisp) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rr(-14, -10, 28, 20, 6); fs(PASTOR.meat[i % 4], PASTOR.meatLine, 3);
  if (crisp > 0) { ctx.save(); rr(-14, -10, 28, 20, 6); ctx.clip(); ctx.fillStyle = `rgba(74,22,10,${.9 * crisp})`; ctx.fillRect(4, -12, 14, 26); ctx.fillRect(-16, -12, 30, 7); ctx.restore(); }
  ctx.restore();
}
function pastorPile(cx, cy, w, h, n, seed = 1, crisp = .6, s = 1) {
  for (let i = 0; i < n; i++) {
    const u = rnd(i + seed), v = rnd(i + seed + 50);
    const x = cx + (u - .5) * w * (1 - .35 * v), y = cy + (v - .5) * h - (1 - Math.abs(u - .5) * 2) * h * .35;
    meatBit(x, y, s * (.9 + .3 * rnd(i + seed + 9)), (rnd(i + seed + 2) - .5) * 2.4, i + seed, crisp * (rnd(i + seed + 7) > .35 ? 1 : .3));
  }
}
function pineDice(x, y, s = 1, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); rr(-9, -8, 18, 16, 3); fs('#F7C731', '#B9821E', 3); ctx.restore(); }
function onionBit(x, y, s = 1, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); rr(-7, -6, 14, 12, 3); fs('#FFFFFF', '#B8A8C0', 2.5); ctx.restore(); }
function cilBit(x, y, s = 1) { circ(x, y, 7 * s); fs(PASTOR.cil); circ(x + 6 * s, y - 4 * s, 5 * s); fs('#5DB561'); }
// Encima de un taco abierto: piña, cebolla, cilantro
function toppings(cx, cy, w, h, seed, pine = 1, onionP = 1, cil = 1) {
  for (let i = 0; i < 7; i++) if (rnd(i + seed) < pine) pineDice(cx + (rnd(i + seed + 1) - .5) * w, cy + (rnd(i + seed + 2) - .5) * h, 1, rnd(i) * 2);
  for (let i = 0; i < 9; i++) if (rnd(i + seed + 30) < onionP) onionBit(cx + (rnd(i + seed + 31) - .5) * w, cy + (rnd(i + seed + 32) - .5) * h, 1, rnd(i + 3) * 2);
  for (let i = 0; i < 9; i++) if (rnd(i + seed + 60) < cil) cilBit(cx + (rnd(i + seed + 61) - .5) * w, cy + (rnd(i + seed + 62) - .5) * h, 1);
}
// Taco doblado en U visto de lado
function tacoSide(x, y, s = 1, rot = 0, seed = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  const R = 110;
  // pared de atrás
  ctx.beginPath(); ctx.moveTo(-R * .97, -16); ctx.quadraticCurveTo(0, -30, R * .97, -16); ctx.ellipse(0, -16, R * .97, R * .8, 0, 0, Math.PI); ctx.closePath(); fs(PASTOR.tortD, C.ink, 6);
  // relleno
  for (let i = 0; i < 18; i++) { const u = (rnd(i + seed) - .5) * 1.7; meatBit(u * R * .95 * (1 - .2 * Math.abs(u)), -6 - rnd(i + seed + 3) * 30 * (1 - Math.abs(u) * .6), 1.25, rnd(i + seed + 5) * 3, i + seed, .7); }
  for (let i = 0; i < 4; i++) pineDice((rnd(i + seed + 20) - .5) * R * 1.3, -26 - rnd(i + seed + 21) * 14, 1.25, rnd(i) * 2);
  for (let i = 0; i < 5; i++) onionBit((rnd(i + seed + 40) - .5) * R * 1.4, -30 - rnd(i + seed + 41) * 14, 1.2, rnd(i + 1) * 2);
  for (let i = 0; i < 6; i++) cilBit((rnd(i + seed + 50) - .5) * R * 1.5, -32 - rnd(i + seed + 51) * 16, 1.2);
  // pared de delante
  ctx.beginPath(); ctx.moveTo(-R, 0); ctx.quadraticCurveTo(0, 14, R, 0); ctx.ellipse(0, 0, R, R * .82, 0, 0, Math.PI); ctx.closePath(); fs(PASTOR.tort, C.ink, 6);
  for (let i = 0; i < 6; i++) { const a = .3 + rnd(i + seed + 70) * 2.5, d = .35 + rnd(i + seed + 71) * .5; ell(Math.cos(a) * R * d, 12 + Math.sin(a) * R * .7 * d, 9, 5, rnd(i) * 3); fs(PASTOR.tortSpot); }
  ctx.restore();
}
function limeHalf(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.beginPath(); ctx.ellipse(0, 0, 60, 50, 0, 0, Math.PI); ctx.closePath(); fs('#5AA83C', C.ink, 6);
  ell(0, 0, 60, 24); fs('#D8EC8A', C.ink, 6);
  ctx.strokeStyle = '#F4FAD0'; ctx.lineWidth = 4; for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * 46, Math.sin(a) * 18); ctx.stroke(); }
  ctx.restore();
}
function tacosPlate(cx, cy, s) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(60,30,10,0.25)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  ell(0, 60, 400, 165); fs('#fff'); ctx.shadowColor = 'transparent';
  ell(0, 60, 400, 165); fs(null, C.ink, 9); ell(0, 60, 310, 118); fs('#F7F5F2', 'rgba(29,29,31,0.15)', 5);
  tacoSide(-215, 40, .95, -.08, 3); tacoSide(215, 40, .95, .08, 17); tacoSide(0, 70, 1.05, 0, 31);
  limeHalf(-285, 150, .7, .15); parsley(300, 150, .45);
  ctx.restore();
}
