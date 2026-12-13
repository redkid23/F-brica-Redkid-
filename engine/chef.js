// RedKid: the chef character
function arm(sx, sy, ex, ey, hx, hy) {
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(ex, ey, hx, hy);
  ctx.strokeStyle = C.ink; ctx.lineWidth = 86; ctx.stroke();
  ctx.strokeStyle = '#fff'; ctx.lineWidth = 70; ctx.stroke();
  // cuff
  const ang = Math.atan2(hy - ey, hx - ex);
  ctx.save(); ctx.translate(hx - Math.cos(ang) * 30, hy - Math.sin(ang) * 30); ctx.rotate(ang);
  rr(-12, -40, 24, 80, 8); fs(C.red, C.ink, 6); ctx.restore();
}
function hand(x, y, r = 36) { circ(x, y, r); fs(C.skin, C.ink, 7); }
function finger(x, y, ang, len = 58) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  rr(0, -13, len, 26, 13); fs(C.skin, C.ink, 6); ctx.restore();
}

function chef(x, y, s, st) {
  const t = st.t;
  ctx.save(); ctx.translate(x, y + Math.sin(t * 4.2) * 7 * s); ctx.scale(s, s);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // belly (big & round)
  const br = 1 + Math.sin(t * 4.2) * 0.012;
  ell(0, 0, 245 * br, 262); fs('#fff', C.ink, 9);
  ctx.save(); ell(0, 0, 245 * br, 262); ctx.clip(); ell(90, 40, 200, 260); fs('rgba(150,130,110,0.10)'); ctx.restore();
  // jacket seam + buttons
  ctx.beginPath(); ctx.moveTo(-10, -240); ctx.quadraticCurveTo(70, 0, 20, 255); ctx.strokeStyle = 'rgba(29,29,31,0.25)'; ctx.lineWidth = 5; ctx.stroke();
  for (const by of [-150, -60, 30, 120]) for (const bx of [-75, 95]) { circ(bx + by * 0.08, by, 12); fs('#E5DDD2', C.ink, 4); }
  // neckerchief
  ctx.beginPath(); ctx.moveTo(-85, -248); ctx.lineTo(85, -248); ctx.lineTo(0, -160); ctx.closePath(); fs(C.red, C.ink, 7);
  circ(0, -240, 26); fs(C.redD, C.ink, 6);
  // head
  const hy = -385;
  circ(-130, hy + 10, 32); fs(C.skin, C.ink, 7); circ(130, hy + 10, 32); fs(C.skin, C.ink, 7);
  circ(0, hy, 140); fs(C.skin, C.ink, 9);
  // cheeks
  ell(-82, hy + 50, 32, 20); fs('rgba(226,90,80,0.35)'); ell(82, hy + 50, 32, 20); fs('rgba(226,90,80,0.35)');
  // eyes
  const blink = st.eyesClosed || (t % 3.3) < 0.12;
  for (const sx of [-1, 1]) {
    const ex = sx * 50, ey = hy - 12;
    if (blink) { ctx.beginPath(); ctx.moveTo(ex - 18, ey + 4); ctx.quadraticCurveTo(ex, ey - 16, ex + 18, ey + 4); ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.stroke(); }
    else { ell(ex, ey, 14, 19); fs(C.ink); circ(ex + 5, ey - 7, 5); fs('#fff'); }
    // brows
    const raise = st.brow || 0;
    ctx.beginPath(); ctx.moveTo(ex - 30 * sx * -1 - (sx > 0 ? 0 : 0), ey - 42 - raise);
    ctx.beginPath(); ctx.moveTo(ex - 26, ey - 40 - raise + (sx < 0 ? 6 : -2)); ctx.quadraticCurveTo(ex, ey - 54 - raise, ex + 26, ey - 40 - raise + (sx < 0 ? -2 : 6));
    ctx.strokeStyle = C.mous; ctx.lineWidth = 13; ctx.stroke();
  }
  // mouth
  const m = clamp(st.talk || 0);
  ell(0, hy + 92, 36, 6 + 24 * m); fs('#7A1E1E', C.ink, 6);
  if (m > .3) { ell(0, hy + 100 + 10 * m, 18, 7 * m); fs('#E06A6A'); }
  // nose
  circ(0, hy + 32, 36); fs(C.skinD, C.ink, 7); circ(-10, hy + 20, 9); fs('rgba(255,255,255,0.5)');
  // mustache (big curly)
  for (const sx of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(0, hy + 50);
    ctx.bezierCurveTo(sx * 45, hy + 38, sx * 100, hy + 48, sx * 122, hy + 76);
    ctx.bezierCurveTo(sx * 138, hy + 100, sx * 112, hy + 116, sx * 100, hy + 96);
    ctx.bezierCurveTo(sx * 112, hy + 98, sx * 116, hy + 84, sx * 104, hy + 80);
    ctx.bezierCurveTo(sx * 80, hy + 80, sx * 40, hy + 86, 0, hy + 74);
    ctx.closePath(); fs(C.mous, C.ink, 5);
  }
  // chef hat (union outline trick)
  const puffs = [[-82, hy - 175, 72], [0, hy - 215, 88], [82, hy - 175, 72]];
  ctx.strokeStyle = C.ink; ctx.lineWidth = 18;
  puffs.forEach(([px, py, pr]) => { circ(px, py, pr); ctx.stroke(); }); rr(-112, hy - 160, 224, 70, 12); ctx.stroke();
  puffs.forEach(([px, py, pr]) => { circ(px, py, pr); fs('#fff'); }); rr(-112, hy - 160, 224, 70, 12); fs('#fff');
  ctx.beginPath(); ctx.moveTo(-112, hy - 128); ctx.lineTo(112, hy - 128); ctx.strokeStyle = 'rgba(29,29,31,0.18)'; ctx.lineWidth = 5; ctx.stroke();
  // tiny RK badge on hat
  ctx.font = '36px "Lilita One"'; ctx.textAlign = 'center'; ctx.fillStyle = C.red; ctx.fillText('RK', 0, hy - 108);
  // arms
  const pose = st.pose || 'point';
  if (pose === 'point') {
    const w = Math.sin(t * 6) * 10;
    arm(-200, -150, -330, -190, -370 + w, -360 + w);
    hand(-370 + w, -360 + w); finger(-370 + w, -360 + w, -2.25, 62);
    arm(200, -150, 300, -20, 150, 40); hand(150, 40);
  } else if (pose === 'wave') {
    const w = Math.sin(t * 11) * 0.35;
    const hx = -330 + Math.sin(w) * 130, hyy = -470 + (1 - Math.cos(w)) * 40;
    arm(-200, -150, -330, -220, hx, hyy); hand(hx, hyy, 42);
    for (let k = 0; k < 4; k++) finger(hx, hyy, -1.9 + k * 0.32 + w * .5, 50);
    hand(hx, hyy, 40);
    arm(200, -150, 300, -20, 150, 40); hand(150, 40);
  } else if (pose === 'taste') {
    arm(-200, -150, -300, -20, -150, 40); hand(-150, 40);
    const k = st.k || 0; // 0 = at mouth
    const fx = 70 + k * 40, fy = hy + 150 + k * 40;
    if (st.hold === 'arepa') {
      ctx.save(); ctx.translate(fx - 10, fy - 30); ctx.rotate(-0.35); arepaStuffed(0, 0, 0.42, true); ctx.restore();
      arm(200, -150, 260, -40, fx + 60, fy + 40); hand(fx + 60, fy + 40);
    } else if (st.hold === 'taco') {
      ctx.save(); ctx.translate(fx + 5, fy - 15); ctx.rotate(-0.3); tacoSide(0, 0, 0.85, 0, 31); ctx.restore();
      arm(200, -150, 260, -40, fx + 60, fy + 40); hand(fx + 60, fy + 40);
    } else {
    // fork
    ctx.save(); ctx.translate(fx, fy); ctx.rotate(-0.55);
    rr(-8, 0, 16, 170, 8); fs('#C9CCD1', C.ink, 5);
    for (let i = -1; i <= 1; i++) { rr(i * 13 - 4, -55, 8, 60, 4); fs('#C9CCD1', C.ink, 4); }
    ctx.restore();
    // pasta twirl on fork
    ell(fx - 18, fy - 40, 42, 30, -0.5); fs(C.pasta, C.pastaD, 6);
    for (let i = 0; i < 3; i++) { ell(fx - 18, fy - 40, 34 - i * 10, 22 - i * 7, -0.5); fs(null, C.pastaD, 4); }
    arm(200, -150, 260, -40, fx + 60, fy + 90); hand(fx + 60, fy + 90);
    }
  } else if (pose === 'kiss') {
    arm(-200, -150, -300, -20, -150, 40); hand(-150, 40);
    const k = st.k || 0;
    const hx = lerp(40, 260, easeOut(k)), hyy = lerp(hy + 90, hy - 40, easeOut(k));
    arm(200, -150, 300, -60, hx, hyy); hand(hx, hyy, 34);
    for (let i = 0; i < 3; i++) finger(hx, hyy, -1.2 + i * 0.25, 34);
  }
  ctx.restore();
}

// chef layout per scene
const LAY = {
  hook: [540, 1760, 1.1, 'wave'], outro: [540, 1770, 1.1, 'wave'], taste: [540, 1780, 1.15, 'taste'],
  step: [868, 1805, 0.85, 'point']
};
function layOf(id) { return LAY[id] || LAY.step; }
