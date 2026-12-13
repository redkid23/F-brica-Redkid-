// Tacos al pastor actions. Signature: (lt, t, p)  lt = seconds since the step began

ACT.make_adobo = (lt, t, p) => {
  const cx = 540, cy = 900;
  const a1 = 1 - prog(lt, 1.8, 2.1), a2 = prog(lt, 1.9, 2.2);
  // 1) chiles secos tostándose en la sartén
  if (a1 > 0) withAlpha(a1, () => {
    flames(cx, cy + 135, t); pan(cx, cy, 300);
    const xs = [-170, -55, 60, 170];
    for (let i = 0; i < 4; i++) {
      const drop = easeOut(prog(lt, .05 + i * .1, .4 + i * .1)); if (drop <= 0) continue;
      const fl = prog(lt, .9 + i * .1, 1.35 + i * .1), jump = Math.sin(Math.PI * fl) * 150, sy = Math.cos(Math.PI * fl);
      ctx.save(); ctx.translate(cx + xs[i], lerp(cy - 420, cy - 4 + (i % 2) * 18, drop) - jump); ctx.scale(1, Math.max(.1, Math.abs(sy)) * .8);
      chile(0, 0, 1.15, (i % 2 ? .25 : -.2), prog(lt, .4, 1.8) * .6); ctx.restore();
    }
    if (lt > .4) sizzle(cx, cy, 260, t, 14);
    if (lt > .6) steam(cx, cy - 60, t, 4, 320, 260, '200,190,180', .5);
  });
  // 2) a la licuadora/bol: chiles, achiote, ajo, vinagre y jugo de piña -> adobo rojo
  if (a2 > 0) withAlpha(a2, () => {
    const bcy = 930, mixP = easeInOut(prog(lt, 3.4, 4.4));
    const liquid = prog(lt, 2.7, 3.4);
    bowl(cx, bcy, 320, (bx, by, rx, ry) => {
      ell(bx, by, rx, ry); fs(mixP > 0 ? mix('#E9C65A', PASTOR.adobo, mixP) : mix('#D9B98A', '#E9C65A', liquid));
      withAlpha(1 - mixP, () => {
        for (let i = 0; i < 4; i++) chile(bx - 130 + i * 80, by - 6 + (i % 2) * 16, .6, i * .7 - .8, .45);
        if (lt > 2.6) achiote(bx + 140, by + 4, .55, .2);
        if (lt > 2.9) for (let i = 0; i < 5; i++) { ell(bx - 40 + rnd(i + 3) * 80, by - 10 + rnd(i + 5) * 30, 12, 8, rnd(i) * 3); fs('#FBF6EA', C.ink, 3); }
      });
      if (lt > 3.4) { ctx.strokeStyle = 'rgba(255,170,120,0.55)'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(bx, by, 70 + i * 70, 22 + i * 22, 0, t * 3 + i, t * 3 + i + 2.2); ctx.stroke(); } }
    });
    // achiote cayendo
    { const q = prog(lt, 2.2, 2.6); if (q > 0 && q < 1) achiote(cx + 140, lerp(470, bcy - 10, q * q), .7, q * 2); }
    // ajo
    const ga = Math.min(prog(lt, 2.5, 2.7), 1 - prog(lt, 3.0, 3.2));
    if (ga > 0) withAlpha(ga, () => garlic(300, 600, .8));
    particlesFall(320, 660, bcy - 10, lt, 2.6, 3.1, 16, '#FBF6EA', 8, 70, 210);
    // chorro amarillo (vinagre + jugo de piña) desde un vaso
    const va = Math.min(prog(lt, 2.6, 2.8), 1 - prog(lt, 3.4, 3.6));
    if (va > 0) withAlpha(va, () => {
      ctx.save(); ctx.translate(800, 600); ctx.rotate(-1.7);
      ctx.beginPath(); ctx.moveTo(-55, -90); ctx.lineTo(55, -90); ctx.lineTo(42, 90); ctx.lineTo(-42, 90); ctx.closePath(); fs('rgba(230,240,220,0.6)', C.ink, 6);
      ctx.save(); ctx.clip(); ctx.fillStyle = '#F2D35A'; ctx.fillRect(-60, 90 - 180 * (.7 - .5 * liquid), 120, 200); ctx.restore();
      ctx.beginPath(); ctx.moveTo(-55, -90); ctx.lineTo(55, -90); ctx.lineTo(42, 90); ctx.lineTo(-42, 90); ctx.closePath(); fs(null, C.ink, 6); ctx.restore();
      if (lt > 2.75 && lt < 3.45) { ctx.beginPath(); ctx.moveTo(705, 600); ctx.quadraticCurveTo(640, 690, 610, bcy - 10); ctx.lineCap = 'round'; ctx.strokeStyle = '#D9A520'; ctx.lineWidth = 26; ctx.stroke(); ctx.strokeStyle = '#F7DE6A'; ctx.lineWidth = 16; ctx.stroke(); }
    });
    // chiles cayendo al bol
    for (let i = 0; i < 2; i++) { const q = prog(lt, 1.95 + i * .15, 2.35 + i * .15); if (q > 0 && q < 1) chile(cx - 80 + i * 120, lerp(470, bcy - 10, q * q), .7, q * 4 + i); }
    // cuchara removiendo
    if (lt > 3.4) { const a = t * 3; const sx = cx + Math.cos(a) * 150, sy = bcy + Math.sin(a) * 50;
      ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 170, sy - 330); ctx.strokeStyle = C.ink; ctx.lineWidth = 32; ctx.stroke(); ctx.strokeStyle = C.wood; ctx.lineWidth = 20; ctx.stroke(); ell(sx, sy, 40, 22, -0.5); fs(C.wood, C.ink, 6); ctx.restore(); }
  });
};

function adoboSpoon(x, y) {
  ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x + 10, y - 10); ctx.lineTo(x + 220, y - 280); ctx.strokeStyle = C.ink; ctx.lineWidth = 30; ctx.stroke(); ctx.strokeStyle = '#C9CCD1'; ctx.lineWidth = 18; ctx.stroke();
  ell(x, y, 60, 32); fs('#C9CCD1', C.ink, 6); ell(x, y - 12, 48, 22); fs(PASTOR.adobo, C.ink, 4); ctx.restore();
}
function fridgeTimer(lt, at, label) {
  const tp = pop(lt, at, .4); if (tp <= 0) return;
  scaledAt(880, 600, tp, () => {
    circ(880, 600, 82); fs('#fff', C.ink, 8);
    const q = prog(lt, at + .2, at + 1.1);
    ctx.beginPath(); ctx.moveTo(880, 600); ctx.arc(880, 600, 66, -Math.PI / 2, -Math.PI / 2 + q * Math.PI * 2); ctx.closePath(); fs('rgba(91,164,207,0.85)');
    ctx.textAlign = 'center'; ctx.font = '54px Anton'; ctx.fillStyle = C.ink; ctx.fillText(label, 880, 620);
    // copito de nieve = nevera
    circ(962, 522, 34); fs('#DDF0FA', C.ink, 6);
    ctx.strokeStyle = '#3D7BE0'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3 + t0(lt); ctx.beginPath(); ctx.moveTo(962 + Math.cos(a) * 20, 522 + Math.sin(a) * 20); ctx.lineTo(962 - Math.cos(a) * 20, 522 - Math.sin(a) * 20); ctx.stroke(); }
  });
}
const t0 = lt => lt * .6;

ACT.marinate_pork = (lt, t, p) => {
  const cx = 540, cy = 930;
  board(cx, cy);
  const xs = [-205, 0, 205];
  for (let i = 0; i < 3; i++) {
    const q = easeOut(prog(lt, .1 + i * .15, .5 + i * .15)); if (q <= 0) continue;
    const ad = easeInOut(prog(lt, 1.4 + i * .5, 1.9 + i * .5));
    porkSlice(cx + xs[i], lerp(470, cy - 5 + (i === 1 ? -20 : 10), q), 185, 120, ad, 0, (i - 1) * .18 + (1 - q) * 1.5, i * 5 + 1);
    if (ad > 0 && ad < 1) for (let k = 0; k < 4; k++) { const ph = (lt * 2 + k * .25) % 1; circ(cx + xs[i] - 50 + k * 30, cy - 120 + ph * 90, 9 * (1 - ph) + 3); fs(PASTOR.adobo); }
  }
  // cuchara que baña los filetes con adobo
  const sa = Math.min(prog(lt, 1.2, 1.4), 1 - prog(lt, 3.0, 3.2));
  if (sa > 0) withAlpha(sa, () => { const sx = lerp(cx - 230, cx + 230, prog(lt, 1.3, 3.0)), bob = Math.abs(Math.sin(t * 6)) * 40; adoboSpoon(sx, cy - 150 - bob); });
  fridgeTimer(lt, 3.2, `${p.hours || 2} h`);
};

ACT.sear_pastor = (lt, t, p) => {
  const cx = 540, cy = 900;
  flames(cx, cy + 135, t);
  steam(cx, cy - 60, t, 5, 360, 300, '200,190,180', .5);
  const crowd = 1 - prog(lt, 1.15, 1.4);
  pan(cx, cy, 300, () => {
    // ERROR: sartén llena, carne gris y cocida en su jugo
    if (crowd > 0) withAlpha(crowd, () => {
      ell(cx, cy + 6, 250, 92); fs('rgba(170,140,120,0.6)');
      const pos = [[-170, -30], [-60, -45], [55, -40], [165, -25], [-150, 40], [-30, 30], [90, 35], [195, 45], [-235, 5], [240, -5]];
      pos.forEach(([dx, dy], i) => { ctx.save(); ctx.translate(cx + dx, cy + dy + 4); ctx.scale(1, .62); porkSlice(0, 0, 150, 110, .25, 0, rnd(i) * 2, i * 3); ctx.restore(); });
      ell(cx, cy + 6, 250, 92); fs('rgba(180,170,165,0.55)');
    });
  });
  // bien: solo 2 filetes, se voltean y salen con bordes oscuros
  const xs = [-150, 0];
  for (let i = 0; i < 2; i++) {
    const drop = easeOut(prog(lt, 1.35 + i * .12, 1.7 + i * .12)); if (drop <= 0) continue;
    const fl = prog(lt, 2.5 + i * .25, 3.0 + i * .25), jump = Math.sin(Math.PI * fl) * 170, sy = Math.cos(Math.PI * fl);
    const sear = fl > .5 ? 1 : prog(lt, 1.7, 2.5) * .25;
    ctx.save(); ctx.translate(cx + xs[i], lerp(cy - 420, cy + (i ? 10 : -6), drop) - jump); ctx.scale(1, Math.max(.06, Math.abs(sy)) * .62);
    porkSlice(0, 0, 210, 170, 1, sear, i ? .2 : -.15, i * 7 + 2); ctx.restore();
  }
  // piña a la plancha
  const pxy = [[165, -18], [200, 34]];
  for (let i = 0; i < 2; i++) {
    const drop = easeOut(prog(lt, 3.55 + i * .15, 3.9 + i * .15)); if (drop <= 0) continue;
    pineappleSlice(cx + pxy[i][0], lerp(cy - 420, cy + pxy[i][1], drop), 68, prog(lt, 4.1, 5.2), .5);
  }
  if (lt > 1.6) sizzle(cx, cy, 300, t, 26);
};

ACT.chop_resear = (lt, t, p) => {
  const a1 = 1 - prog(lt, 2.1, 2.4), a2 = prog(lt, 2.2, 2.5);
  if (a1 > 0) withAlpha(a1, () => {
    const cx = 540, cy = 930;
    board(cx, cy);
    const q = prog(lt, .2, 2.0);
    withAlpha(1 - clamp(q * 1.6), () => { porkSlice(cx - 110, cy - 20, 260, 150, 1, 1, -.15, 2); porkSlice(cx + 120, cy + 10, 250, 145, 1, 1, .2, 9); });
    pastorPile(cx, cy + 20, 480, 170, Math.floor(80 * easeOut(q)), 5, .7);
    const ka = Math.min(prog(lt, .1, .3), 1 - prog(lt, 2.0, 2.2));
    if (ka > 0) withAlpha(ka, () => { const kx = cx - 200 + 400 * (.5 - .5 * Math.cos(lt * 3.2)), ky = cy - 30 - Math.abs(Math.sin(t * 22)) * 50; knife(kx, ky, -1.57); });
  });
  if (a2 > 0) withAlpha(a2, () => {
    const cx = 540, cy = 900;
    flames(cx, cy + 135, t); pan(cx, cy, 300);
    const drop = easeOut(prog(lt, 2.3, 2.75)), crisp = .5 + .5 * prog(lt, 2.8, 4.4);
    const toss = Math.max(0, Math.sin(Math.PI * prog(lt, 3.3, 3.8))) * 70;
    pastorPile(cx, lerp(cy - 380, cy - 2, drop) - toss, 440, 120, 80, 5, crisp, 1.15);
    if (lt > 2.6) sizzle(cx, cy, 340, t, 36);
    if (lt > 2.7) steam(cx, cy - 60, t, 6, 380, 300);
  });
};

ACT.build_tacos = (lt, t, p) => {
  const cx = 540, cy = 930;
  const a1 = 1 - prog(lt, 4.1, 4.4), a2 = prog(lt, 4.2, 4.5);
  if (a1 > 0) withAlpha(a1, () => {
    board(cx, cy);
    const xs = [-205, 0, 205];
    for (let i = 0; i < 3; i++) {
      const x = cx + xs[i], y = cy - 5;
      const ap = pop(lt, .1 + i * .15, .35); if (ap <= 0) continue;
      scaledAt(x, y, ap, () => tortilla(x, y, 100, .6, .55, i * 9));
      // carne
      const m = easeOut(prog(lt, 1.0 + i * .15, 1.35 + i * .15));
      if (m > 0) pastorPile(x, lerp(470, y - 10, m), 120, 40, 16, i * 11 + 3, .8);
      // piña, cebolla, cilantro
      if (lt > 2.4) toppings(x, y - 12, 120, 36, i * 13 + 1, prog(lt, 2.2, 2.6), 0, 0);
      if (lt > 3.2) toppings(x, y - 12, 130, 40, i * 13 + 1, 0, prog(lt, 3.0, 3.5), prog(lt, 3.2, 3.7));
    }
    particlesFall(cx, 520, cy - 20, lt, 2.1, 2.5, 18, '#F7C731', 8, 420, 300);
    particlesFall(cx, 520, cy - 20, lt, 2.9, 3.3, 22, '#FFFFFF', 7, 420, 330);
    particlesFall(cx, 520, cy - 20, lt, 3.1, 3.5, 22, PASTOR.cil, 7, 420, 360);
    if (lt > .1 && lt < 2) steam(cx, cy - 40, t, 5, 480, 220);
    // limón
    const la = Math.min(prog(lt, 3.5, 3.7), 1 - prog(lt, 4.1, 4.3));
    if (la > 0) withAlpha(la, () => { const sq = 1 - .12 * Math.abs(Math.sin(t * 14)); scaledAt(760, 640, sq, () => lime(760, 640, .8, .4)); });
    particlesFall(750, 700, cy - 20, lt, 3.6, 4.1, 16, '#D8EC8A', 7, 70, 390);
  });
  if (a2 > 0) withAlpha(a2, () => { tacosPlate(cx, cy - 40, easeBack(prog(lt, 4.2, 4.7)) * .88); if (lt > 4.4) steam(cx, cy - 140, t, 5, 360, 240); });
};

HERO.tacos_plate = (x, y, s, t) => tacosPlate(x, y + 30, s * 1.45);
