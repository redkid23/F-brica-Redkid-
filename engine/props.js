// Props library (drawings reused by actions)
function steam(x, y, t, n = 5, spread = 220, height = 260, col = '255,255,255', alpha = .6) {
  for (let i = 0; i < n; i++) {
    const ph = (t * 0.55 + i / n + rnd(i) * .3) % 1;
    const xx = x + (rnd(i + 7) - .5) * spread;
    const yy = y - ph * height;
    const a = Math.sin(Math.PI * ph) * alpha;
    ctx.beginPath(); ctx.moveTo(xx, yy);
    ctx.bezierCurveTo(xx + 30, yy - 30, xx - 30, yy - 60, xx, yy - 90);
    ctx.strokeStyle = `rgba(${col},${a})`; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.stroke();
  }
}
function flames(cx, cy, t, w = 300) {
  rr(cx - w / 2 - 40, cy + 6, w + 80, 26, 13); fs('#4A4A4E', C.ink, 6);
  for (let i = 0; i < 7; i++) {
    const fx = cx - w / 2 + i * (w / 6), fh = 34 + 16 * Math.sin(t * 22 + i * 1.7);
    ctx.beginPath(); ctx.moveTo(fx - 16, cy + 6); ctx.quadraticCurveTo(fx - 12, cy - fh * .5, fx, cy - fh); ctx.quadraticCurveTo(fx + 12, cy - fh * .5, fx + 16, cy + 6); ctx.closePath();
    fs('#4E8DF5'); ctx.beginPath(); ctx.moveTo(fx - 8, cy + 6); ctx.quadraticCurveTo(fx, cy - fh * .6, fx + 8, cy + 6); fs('#FFB340');
  }
}
function pan(cx, cy, r, inner) {
  const ry = r * 0.42, d = 46;
  rr(cx + r - 20, cy - 20, r * 0.95, 42, 21); fs('#5B3A29', C.ink, 7);
  ctx.beginPath(); ctx.moveTo(cx - r, cy); ctx.lineTo(cx - r, cy + d); ctx.ellipse(cx, cy + d, r, ry, 0, Math.PI, 0, true); ctx.lineTo(cx + r, cy); ctx.closePath(); fs('#2C2C2E', C.ink, 8);
  ell(cx, cy, r, ry); fs('#44444A', C.ink, 8);
  ell(cx, cy + 4, r * .9, ry * .84); fs('#1E1E21');
  if (inner) { ctx.save(); ell(cx, cy + 4, r * .9, ry * .84); ctx.clip(); inner(); ctx.restore(); }
  ctx.beginPath(); ctx.ellipse(cx, cy, r * .97, ry * .93, 0, Math.PI * 1.1, Math.PI * 1.45); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 6; ctx.stroke();
}
function chickenBreast(x, y, w, h, col, sear = 0, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  const path = () => { ctx.beginPath(); ctx.moveTo(-w / 2, 0);
    ctx.bezierCurveTo(-w / 2, -h * .75, w * .15, -h * .65, w / 2, -h * .12);
    ctx.bezierCurveTo(w * .58, h * .3, w * .1, h * .55, -w * .2, h * .48);
    ctx.bezierCurveTo(-w * .45, h * .42, -w / 2, h * .22, -w / 2, 0); };
  path(); fs(col, C.ink, 6);
  if (sear > 0) { ctx.save(); path(); ctx.clip(); ctx.strokeStyle = `rgba(110,50,10,${0.55 * sear})`; ctx.lineWidth = 12;
    for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(i * w * .16 - 40, -h); ctx.lineTo(i * w * .16 + 40, h); ctx.stroke(); } ctx.restore(); }
  ell(-w * .12, -h * .25, w * .16, h * .07, -0.3); fs('rgba(255,255,255,0.3)');
  ctx.restore();
}
function shaker(x, y, dark, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  rr(-38, -10, 76, 110, 18); fs(dark ? '#3B3B3F' : '#FFFFFF', C.ink, 7);
  rr(-34, -46, 68, 42, 14); fs('#BFC3C9', C.ink, 6);
  ctx.fillStyle = C.ink; for (const hx of [-12, 0, 12]) { ctx.beginPath(); ctx.arc(hx, -30, 4, 0, 7); ctx.fill(); }
  ctx.font = '40px Anton'; ctx.textAlign = 'center'; ctx.fillStyle = dark ? '#fff' : C.ink; ctx.fillText(dark ? 'P' : 'S', 0, 64);
  ctx.restore();
}
function particlesFall(x0, y0, y1, lt, a, b, n, col, size, spread, seed) {
  for (let i = 0; i < n; i++) {
    const st = a + rnd(i + seed) * (b - a) * .7, p = prog(lt, st, st + .5);
    if (p <= 0 || p >= 1) continue;
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x0 + (rnd(i * 3 + seed) - .5) * spread * (0.3 + p), lerp(y0, y1, p * p), size, 0, 7); ctx.fill();
  }
}
function sizzle(cx, cy, r, t, n = 22) {
  for (let i = 0; i < n; i++) {
    const ph = (t * 1.6 + rnd(i)) % 1;
    const x = cx + (rnd(i + 3) - .5) * r * 1.5, y = cy - ph * (40 + 80 * rnd(i + 9));
    ctx.fillStyle = i % 2 ? `rgba(255,200,90,${1 - ph})` : `rgba(255,255,255,${1 - ph})`;
    ctx.beginPath(); ctx.arc(x, y, 5 + 3 * rnd(i + 5), 0, 7); ctx.fill();
  }
}
function strands(cx, cy, rx, ry, n, seed, lift = 0) {
  for (let i = 0; i < n; i++) {
    const ang = rnd(i + seed) * Math.PI, len = rx * (0.9 + rnd(i + seed + 50) * .6);
    const ox = (rnd(i + seed + 9) - .5) * rx * .8, oy = (rnd(i + seed + 19) - .5) * ry * .8 - lift * rnd(i + seed + 3);
    ctx.beginPath();
    for (let k = 0; k <= 20; k++) {
      const u = k / 20 - .5;
      const px = cx + ox + Math.cos(ang) * len * u - Math.sin(ang) * Math.sin(u * 12 + i) * 14;
      const py = cy + oy + (Math.sin(ang) * len * u + Math.cos(ang) * Math.sin(u * 12 + i) * 14) * (ry / rx);
      k ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
    }
    ctx.lineCap = 'round'; ctx.strokeStyle = C.pastaD; ctx.lineWidth = 20; ctx.stroke();
    ctx.strokeStyle = C.pasta; ctx.lineWidth = 13; ctx.stroke();
  }
}
function carton(x, y, rot, label = 'CREMA') {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.beginPath(); ctx.moveTo(-60, -60); ctx.lineTo(0, -110); ctx.lineTo(60, -60); ctx.closePath(); fs('#F2F2F2', C.ink, 7);
  rr(-60, -60, 120, 190, 8); fs('#FFFFFF', C.ink, 7);
  rr(-60, 10, 120, 50, 0); fs('#3D7BE0'); ctx.font = '30px Anton'; ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.fillText(label, 0, 48);
  rr(-60, -60, 120, 190, 8); fs(null, C.ink, 7);
  ctx.restore();
}
function cheese(x, y, s = 1, rot = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-80, 40); ctx.lineTo(80, 40); ctx.lineTo(80, -10); ctx.lineTo(-80, -50); ctx.closePath(); fs('#F7D46A', C.ink, 7);
  ctx.beginPath(); ctx.moveTo(-80, 40); ctx.lineTo(-80, -50); ctx.lineTo(-62, -44); ctx.lineTo(-62, 40); ctx.closePath(); fs('#D9A93E', C.ink, 5);
  for (const [hx, hy, hr] of [[-20, 10, 10], [30, 20, 7], [45, -2, 6], [-45, 22, 6]]) { circ(hx, hy, hr); fs('#E3B64C'); }
  ctx.restore();
}
function butter(x, y, w) {
  if (w < 4) return;
  const h = w * .55;
  ctx.beginPath(); ctx.moveTo(x - w / 2, y - h / 2); ctx.lineTo(x - w / 2 + 24, y - h / 2 - 20); ctx.lineTo(x + w / 2 + 24, y - h / 2 - 20); ctx.lineTo(x + w / 2, y - h / 2); ctx.closePath(); fs('#FFF0A8', C.ink, 6);
  rr(x - w / 2, y - h / 2, w, h, 4); fs('#F9DC6B', C.ink, 6);
}
function garlic(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(0, -70); ctx.bezierCurveTo(30, -40, 70, -20, 60, 20); ctx.bezierCurveTo(50, 55, -50, 55, -60, 20); ctx.bezierCurveTo(-70, -20, -30, -40, 0, -70); fs('#FBF6EA', C.ink, 6);
  ctx.strokeStyle = '#D8CDB8'; ctx.lineWidth = 4; for (const k of [-25, 0, 25]) { ctx.beginPath(); ctx.moveTo(k * .3, -55); ctx.quadraticCurveTo(k * 1.4, 0, k, 45); ctx.stroke(); }
  rr(-6, -88, 12, 22, 4); fs('#C9B98F', C.ink, 4);
  ctx.restore();
}
function parsley(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.strokeStyle = '#3E8E41'; ctx.lineWidth = 6;
  for (const a of [-0.5, 0, 0.5]) { ctx.beginPath(); ctx.moveTo(0, 60); ctx.lineTo(Math.sin(a) * 60, 60 - Math.cos(a) * 80); ctx.stroke(); }
  for (const [lx, ly] of [[-35, -15], [0, -30], [35, -15], [-15, 5], [18, 5]]) { circ(lx, ly, 26); fs('#5DB561', C.ink, 5); }
  ctx.restore();
}
function nestIcon(x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (let i = 0; i < 6; i++) { ell(0, 0, 70 - i * 9, 46 - i * 6, 0.2 * i); ctx.strokeStyle = C.pastaD; ctx.lineWidth = 14; ctx.stroke(); ctx.strokeStyle = C.pasta; ctx.lineWidth = 8; ctx.stroke(); }
  ctx.restore();
}
function pot(cx, cy, t, waterVis = 1) {
  const w = 480, top = cy - 120, bot = cy + 200;
  // handles
  rr(cx - w / 2 - 50, top + 30, 60, 30, 14); fs(C.redD, C.ink, 7); rr(cx + w / 2 - 10, top + 30, 60, 30, 14); fs(C.redD, C.ink, 7);
  ctx.beginPath(); ctx.moveTo(cx - w / 2, top); ctx.lineTo(cx - w / 2, bot - 30); ctx.quadraticCurveTo(cx - w / 2, bot, cx - w / 2 + 40, bot);
  ctx.lineTo(cx + w / 2 - 40, bot); ctx.quadraticCurveTo(cx + w / 2, bot, cx + w / 2, bot - 30); ctx.lineTo(cx + w / 2, top); ctx.closePath(); fs(C.red, C.ink, 8);
  rr(cx - w / 2 + 30, top + 40, 30, bot - top - 80, 15); fs('rgba(255,255,255,0.25)');
  ell(cx, top, w / 2 + 12, 52); fs(C.redD, C.ink, 8);
  ell(cx, top + 6, w / 2 - 14, 38); fs('#A8CFE0');
  // bubbles
  for (let i = 0; i < 16; i++) { const ph = (t * 2 + rnd(i)) % 1; const bx = cx + (rnd(i + 4) - .5) * (w - 90), by = top + 6 + (rnd(i + 8) - .5) * 50;
    circ(bx, by - ph * 8, (4 + 10 * rnd(i + 2)) * Math.sin(Math.PI * ph)); fs('rgba(255,255,255,0.9)', 'rgba(40,90,120,0.5)', 3); }
  return top;
}
function board(cx, cy) { rr(cx - 330, cy - 170, 660, 340, 40); fs(C.wood, C.ink, 8); rr(cx + 250, cy - 30, 50, 60, 25); fs(C.woodD);
  ctx.strokeStyle = 'rgba(120,70,30,0.25)'; ctx.lineWidth = 4; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(cx - 280, cy - 110 + i * 70); ctx.bezierCurveTo(cx - 100, cy - 130 + i * 70, cx + 50, cy - 90 + i * 70, cx + 220, cy - 110 + i * 70); ctx.stroke(); } }
function knife(x, y, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -230); ctx.quadraticCurveTo(70, -150, 60, 0); ctx.closePath(); fs('#D9DDE3', C.ink, 7);
  rr(-6, 0, 72, 140, 18); fs('#2B2B2E', C.ink, 6); circ(30, 40, 7); fs('#BFC3C9'); circ(30, 95, 7); fs('#BFC3C9');
  ctx.restore();
}

// ---- the plate ----
function plate(cx, cy, s, pNest, pChicken, pGarnish, t, lt) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(60,30,10,0.25)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20;
  circ(0, 0, 330); fs('#FFFFFF'); ctx.shadowColor = 'transparent';
  circ(0, 0, 330); fs(null, C.ink, 9); circ(0, 0, 250); fs('#F7F5F2', 'rgba(29,29,31,0.15)', 5);
  // sauce base
  if (pNest > 0) { circ(0, 0, 200 * easeOut(pNest)); fs('#F3E3B8'); }
  // nest arcs
  const N = 46, k = Math.floor(N * pNest);
  for (let i = 0; i < k; i++) {
    const r = 30 + (i / N) * 165 + rnd(i) * 18, a0 = rnd(i + 30) * 6.28, len = 1.6 + rnd(i + 60) * 2.2;
    ctx.beginPath(); ctx.arc(0, 0, r, a0, a0 + len); ctx.lineCap = 'round';
    ctx.strokeStyle = C.pastaD; ctx.lineWidth = 22; ctx.stroke(); ctx.strokeStyle = C.pasta; ctx.lineWidth = 15; ctx.stroke();
  }
  if (pNest >= 1) { ctx.save(); ctx.globalAlpha = .35; for (let i = 0; i < 8; i++) { circ((rnd(i + 2) - .5) * 260, (rnd(i + 5) - .5) * 260, 14 + 10 * rnd(i)); fs('#FFF8E6'); } ctx.restore(); }
  // chicken slices fan
  for (let i = 0; i < 5; i++) {
    const p = easeBack(prog(pChicken * 5, i * .7, i * .7 + 1.2));
    if (p <= 0) continue;
    ctx.save(); ctx.globalAlpha = clamp(p); ctx.rotate(-0.55 + i * 0.27); ctx.translate(0, -60);
    const sc = lerp(1.5, 1, clamp(p)); ctx.scale(sc, sc);
    rr(-34, -120, 68, 170, 30); fs(C.gold, C.ink, 6);
    rr(-22, -100, 44, 130, 18); fs('#F1C27A');
    ctx.strokeStyle = 'rgba(110,50,10,0.5)'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-30, -60); ctx.lineTo(30, -80); ctx.moveTo(-30, 0); ctx.lineTo(30, -20); ctx.stroke();
    ctx.restore();
  }
  // garnish
  for (let i = 0; i < 40; i++) {
    const p = easeBack(prog(pGarnish * 40, i * .6, i * .6 + 6));
    if (p <= 0) continue;
    const x = (rnd(i + 100) - .5) * 360, y = (rnd(i + 200) - .5) * 360; if (x * x + y * y > 190 * 190) continue;
    ctx.save(); ctx.translate(x, y); ctx.scale(p, p);
    if (i % 3 === 0) { circ(0, 0, 9); fs('#3E9B47'); } else if (i % 3 === 1) { circ(0, 0, 4); fs('#222'); } else { ctx.rotate(rnd(i) * 3); rr(-14, -5, 28, 10, 4); fs('#FFF1C2', '#D9B85A', 2); }
    ctx.restore();
  }
  ctx.restore();
}
