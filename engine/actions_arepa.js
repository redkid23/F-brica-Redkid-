// Arepa pepiada actions. Signature: (lt, t, p)  lt = seconds since the step began

ACT.boil_chicken = (lt, t, p) => {
  const cx = 540, cy = 900;
  flames(cx, cy + 205, t, 380);
  steam(cx, cy - 170, t, 6, 360, 330, '200,190,180', .55);
  const top = pot(cx, cy, t);
  // pieces bobbing in the water
  ctx.save(); ell(cx, top + 6, 226, 38); ctx.clip();
  for (let i = 0; i < 3; i++) { const land = .55 + i * .25; if (lt < land) continue;
    const bob = Math.sin(t * 4 + i * 2) * 4, cook = prog(lt, land, 3.5);
    ell(cx - 110 + i * 110, top + 14 + bob, 58, 20); fs(mix(C.raw, '#F3E1C4', cook), C.ink, 5); }
  if (lt > 1.3) { ell(cx + 150, top + 18 + Math.sin(t * 3) * 4, 40, 16); fs('#F0D3E2', C.ink, 5); }
  ctx.restore();
  // falling things (only above water)
  ctx.save(); ctx.beginPath(); ctx.rect(0, 450, W, top + 10 - 450); ctx.clip();
  for (let i = 0; i < 3; i++) { const a = .2 + i * .25, q = prog(lt, a, a + .35); if (q <= 0 || q >= 1) continue;
    chickenBreast(cx - 110 + i * 110, lerp(460, top + 40, q * q), 150, 90, C.raw, 0, q * 2); }
  { const q = prog(lt, 1.0, 1.35); if (q > 0 && q < 1) onion(cx + 150, lerp(470, top + 40, q * q), .6); }
  ctx.restore();
  ctx.beginPath(); ctx.ellipse(cx, top, 252, 52, 0, 0, Math.PI); ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.stroke();
  particlesFall(cx - 40, 520, top, lt, 1.4, 2.0, 26, '#fff', 6, 60, 500);
  const tp = pop(lt, 1.6, .4);
  if (tp > 0) scaledAt(880, 600, tp, () => {
    circ(880, 600, 82); fs('#fff', C.ink, 8);
    const q = prog(lt, 1.8, 4.2);
    ctx.beginPath(); ctx.moveTo(880, 600); ctx.arc(880, 600, 66, -Math.PI / 2, -Math.PI / 2 + q * Math.PI * 2); ctx.closePath(); fs('rgba(224,49,43,0.85)');
    ctx.textAlign = 'center'; ctx.font = '54px Anton'; ctx.fillStyle = C.ink; ctx.fillText(Math.round(lerp(0, p.minutes || 25, q)) + "'", 880, 620);
  });
};

ACT.shred_chicken = (lt, t, p) => {
  const cx = 540, cy = 900;
  board(cx, cy);
  const q = prog(lt, .4, 3.4);
  withAlpha(1 - clamp(q * 1.3), () => scaledAt(cx, cy, 1 - q * .4, () => chickenBreast(cx, cy, 360, 200, '#F3E1C4')));
  shredPile(cx, cy + 10, 470, 200, Math.floor(70 * easeOut(q)), 11);
  const fa = Math.min(prog(lt, .2, .5), 1 - prog(lt, 3.6, 3.9));
  if (fa > 0) withAlpha(fa, () => {
    const o = Math.sin(t * 9) * 45;
    fork(cx - 70 - o, cy - 10, -0.35); fork(cx + 70 + o, cy - 10, 0.35);
  });
};

ACT.pepiada_mix = (lt, t, p) => {
  const cx = 540, cy = 930;
  const mixP = easeInOut(prog(lt, 3.4, 4.6));
  // things dropping (behind the rim front? simple: above bowl)
  bowl(cx, cy, 320, (bx, by, rx, ry) => {
    ell(bx, by, rx, ry); fs(mix('#EFD9B0', AREPA.fill, mixP));
    shredPile(bx, by + 10, rx * 1.6, ry * 1.4, Math.floor(40 * (1 - mixP * .6)), 21);
    // avocado mash
    if (lt > .9) for (let i = 0; i < 7; i++) { ell(bx - 120 + (rnd(i + 1) * 240), by - 20 + rnd(i + 2) * 50, 34, 16); fs(`rgba(150,190,70,${1 - mixP})`); }
    // mayo dollops
    if (lt > 1.6) for (let i = 0; i < 4; i++) { ell(bx - 90 + i * 60, by + (rnd(i + 5) - .5) * 40, 34, 14); fs(`rgba(255,253,240,${1 - mixP})`); }
    // onion + cilantro + lime drops
    flecks(bx, by, rx * .85, ry * .8, Math.floor(prog(lt, 1.8, 3.0) * 40), 31);
    if (lt > 3.4) { ctx.strokeStyle = 'rgba(120,150,60,0.5)'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(bx, by, 70 + i * 70, 22 + i * 22, 0, t * 3 + i, t * 3 + i + 2.2); ctx.stroke(); } }
  });
  // avocado
  { const q = prog(lt, .3, .9); if (q > 0 && q < 1) withAlpha(1 - prog(lt, .8, .9), () => avocado(cx - 60, lerp(470, cy - 20, q * q), .8, q * 3)); }
  // mayo
  const ma = Math.min(prog(lt, .9, 1.1), 1 - prog(lt, 1.9, 2.1));
  if (ma > 0) withAlpha(ma, () => { mayoJar(800, 600, .9, -1.9);
    if (lt > 1.1 && lt < 1.8) { ctx.beginPath(); ctx.moveTo(705, 600); ctx.quadraticCurveTo(640, 680, 600, cy - 20); ctx.strokeStyle = C.ink; ctx.lineWidth = 30; ctx.stroke(); ctx.strokeStyle = '#FFFDF6'; ctx.lineWidth = 20; ctx.stroke(); } });
  // onion bits, cilantro
  particlesFall(cx + 40, 500, cy, lt, 1.8, 2.4, 24, '#E9C7D9', 8, 220, 40);
  particlesFall(cx - 40, 500, cy, lt, 2.3, 2.9, 24, '#3E9B47', 7, 220, 70);
  // lime squeeze
  const la = Math.min(prog(lt, 2.7, 2.9), 1 - prog(lt, 3.5, 3.7));
  if (la > 0) withAlpha(la, () => { const sq = 1 - .12 * Math.abs(Math.sin(t * 14)); scaledAt(330, 600, sq, () => lime(330, 600, .9, .4)); });
  particlesFall(345, 660, cy - 10, lt, 2.8, 3.5, 20, '#D8EC8A', 7, 60, 90);
  // spoon
  if (lt > 3.4) { const a = t * 3; const sx = cx + Math.cos(a) * 150, sy = cy + Math.sin(a) * 50;
    ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 170, sy - 330); ctx.strokeStyle = C.ink; ctx.lineWidth = 32; ctx.stroke(); ctx.strokeStyle = C.wood; ctx.lineWidth = 20; ctx.stroke(); ell(sx, sy, 40, 22, -0.5); fs(C.wood, C.ink, 6); ctx.restore(); }
};

ACT.make_dough = (lt, t, p) => {
  const cx = 540, cy = 930;
  const a1 = 1 - prog(lt, 2.5, 2.8), a2 = prog(lt, 2.6, 2.9);
  if (a1 > 0) withAlpha(a1, () => {
    const water = prog(lt, .3, 1.0), flour = prog(lt, 1.2, 2.0), knead = prog(lt, 1.9, 2.6);
    bowl(cx, cy, 320, (bx, by, rx, ry) => {
      if (water > 0) { ell(bx, by + 6, rx * (.5 + .5 * water), ry * (.5 + .5 * water)); fs(mix('#A8D4EA', '#F3E6C4', flour)); }
      if (flour > 0) { ell(bx, by - 4, rx * .6 * flour, ry * .6 * flour); fs('#F7EDD2'); }
      if (knead > 0) { const sq = 1 + Math.sin(t * 14) * .08; ell(bx, by - 10, 120 * easeOut(knead) * sq, 70 * easeOut(knead) / sq); fs('#F2DFAE', C.ink, 6); }
    });
    const ga = Math.min(prog(lt, .1, .3), 1 - prog(lt, 1.0, 1.2));
    if (ga > 0) withAlpha(ga, () => { glass(790, 600, -1.7, .7 - .5 * water);
      if (lt > .3 && lt < 1.0) { ctx.beginPath(); ctx.moveTo(700, 600); ctx.quadraticCurveTo(630, 700, 600, cy - 10); ctx.strokeStyle = '#5BA4CF'; ctx.lineWidth = 26; ctx.stroke(); ctx.strokeStyle = '#BFE3F5'; ctx.lineWidth = 16; ctx.stroke(); } });
    particlesFall(cx + 30, 520, cy, lt, .8, 1.2, 20, '#fff', 6, 60, 120);
    const fa = Math.min(prog(lt, 1.0, 1.2), 1 - prog(lt, 2.0, 2.2));
    if (fa > 0) withAlpha(fa, () => { flourBag(330, 590, 1.9);
      if (lt > 1.2 && lt < 2.0) { ctx.beginPath(); ctx.moveTo(420, 610); ctx.quadraticCurveTo(470, 700, 500, cy - 10); ctx.strokeStyle = '#E8D9B0'; ctx.lineWidth = 34; ctx.stroke(); ctx.strokeStyle = '#FBF3DC'; ctx.lineWidth = 24; ctx.stroke(); } });
  });
  if (a2 > 0) withAlpha(a2, () => {
    board(cx, cy);
    for (let i = 0; i < 3; i++) {
      const x = cx - 200 + i * 200, ap = pop(lt, 2.8 + i * .15, .35), fl = easeInOut(prog(lt, 3.5 + i * .25, 4.1 + i * .25));
      if (ap <= 0) continue;
      scaledAt(x, cy, ap, () => {
        if (fl < .5) { const k = fl * 2; ell(x, cy - 10 + k * 20, 70 + 25 * k, 70 - 35 * k); fs('#F2DFAE', C.ink, 6); ell(x - 20, cy - 35, 18, 10); fs('rgba(255,255,255,0.5)'); }
        else arepaDisc(x, cy - 5, 90, 0);
      });
      if (fl > 0 && fl < 1) { const hy = cy - 120 + Math.abs(Math.sin(fl * Math.PI)) * 60; hand(x, hy, 44); }
    }
  });
};

ACT.griddle_arepas = (lt, t, p) => {
  const cx = 540, cy = 960;
  flames(cx, cy + 105, t, 420); budare(cx, cy, 360);
  for (let i = 0; i < 3; i++) {
    const x = cx - 200 + i * 200, y = cy - 8 + (i === 1 ? -14 : 0);
    const drop = easeOut(prog(lt, .1 + i * .12, .5 + i * .12));
    if (drop <= 0) continue;
    const fl = prog(lt, 2.0 + i * .3, 2.6 + i * .3), jump = Math.sin(Math.PI * fl) * 170, sy = Math.cos(Math.PI * fl);
    const toast = fl > .5 ? 1 : prog(lt, .5, 2.0) * .15;
    ctx.save(); ctx.translate(x, lerp(y - 380, y, drop) - jump); ctx.scale(1, Math.max(.08, Math.abs(sy)));
    arepaDisc(0, 0, 88, toast, i * 13 + 2); ctx.restore();
  }
  if (lt > .6) sizzle(cx, cy, 340, t, 26);
  if (lt > 1) steam(cx, cy - 60, t, 6, 420, 300);
  // "toc toc" (they sound hollow when ready)
  for (let i = 0; i < 2; i++) { const q = pop(lt, 3.9 + i * .3, .3); if (q <= 0) continue;
    scaledAt(380 + i * 330, 760 - i * 30, q, () => { ctx.save(); ctx.translate(380 + i * 330, 760 - i * 30); ctx.rotate(i ? .12 : -.12);
      rr(-95, -45, 190, 80, 40); fs('#fff', C.ink, 6); ctx.textAlign = 'center'; ctx.font = '50px "Lilita One"'; ctx.fillStyle = C.red; ctx.fillText('¡toc toc!', 0, 13); ctx.restore(); }); }
};

ACT.stuff_arepa = (lt, t, p) => {
  const cx = 540, cy = 920;
  const a1 = 1 - prog(lt, 4.0, 4.3), a2 = prog(lt, 4.1, 4.4);
  if (a1 > 0) withAlpha(a1, () => {
    board(cx, cy + 40);
    const open = easeInOut(prog(lt, 1.2, 1.9)) - .55 * easeInOut(prog(lt, 3.3, 3.8));
    const fill = easeOut(prog(lt, 2.0, 3.3));
    arepaOpen(cx, cy - 20, 1.25, open, fill);
    // knife slicing along the side
    const ka = Math.min(prog(lt, .2, .4), 1 - prog(lt, 1.1, 1.3));
    if (ka > 0) withAlpha(ka, () => { const kx = lerp(cx + 330, cx - 60, prog(lt, .3, 1.1)); knife(kx, cy + 12 + Math.sin(t * 25) * 4, -1.57); });
    // spoon with filling
    const sa = Math.min(prog(lt, 1.9, 2.1), 1 - prog(lt, 3.2, 3.4));
    if (sa > 0) withAlpha(sa, () => { const bob = Math.abs(Math.sin(t * 6)) * 60;
      ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(cx + 40, cy - 90 - bob); ctx.lineTo(cx + 250, cy - 360 - bob); ctx.strokeStyle = C.ink; ctx.lineWidth = 30; ctx.stroke(); ctx.strokeStyle = '#C9CCD1'; ctx.lineWidth = 18; ctx.stroke();
      ell(cx + 30, cy - 80 - bob, 60, 32); fs('#C9CCD1', C.ink, 6); ell(cx + 30, cy - 95 - bob, 48, 24); fs(AREPA.fill, C.ink, 4); ctx.restore(); });
    if (lt > 3.6) particlesFall(cx, 600, cy - 90, lt, 3.6, 4.0, 18, '#3E9B47', 7, 200, 140);
  });
  if (a2 > 0) withAlpha(a2, () => { arepaPlate(cx, cy, easeBack(prog(lt, 4.1, 4.6)) * 1.15); if (lt > 4.3) steam(cx, cy - 120, t, 5, 360, 260); });
};

HERO.arepa_plate = (x, y, s, t) => arepaPlate(x, y + 20, s * 1.25);
