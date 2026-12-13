// Actions: the animated middle part of a step. Signature: (lt, t, params)
// Pollo Alfredo actions

ACT.sear_chicken = (lt, t, p) => {
  const cx = 540, cy = 900;
  flames(cx, cy + 135, t); pan(cx, cy, 300);
  // chicken drop + flip
  const drop = easeOut(prog(lt, .1, .5)), fl = prog(lt, 2.5, 3.1);
  const jump = Math.sin(Math.PI * fl) * 190, sy = Math.cos(Math.PI * fl);
  const cooked = fl > .5 ? 1 : prog(lt, .6, 2.5) * .35;
  const col = fl > .5 ? C.gold : mix(C.raw, '#F2D3B5', cooked);
  ctx.save(); ctx.translate(cx - 20, lerp(cy - 400, cy, drop) - jump); ctx.scale(1, Math.max(.06, Math.abs(sy)) * .62);
  chickenBreast(0, 0, 300, 170, col, fl > .5 ? 1 : 0, Math.sin(fl * Math.PI) * .4); ctx.restore();
  if (lt > .5) sizzle(cx, cy, 300, t);
  if (lt > 1) steam(cx, cy - 60, t, 5, 360, 300);
  // shakers
  const sh = prog(lt, .4, 1.8);
  if (sh > 0 && sh < 1) withAlpha(Math.min(1, sh * 5, (1 - sh) * 5), () => {
    shaker(410, 560 + Math.sin(t * 30) * 12, false, 2.5); shaker(680, 560 + Math.cos(t * 30) * 12, true, -2.5);
  });
  particlesFall(410, 640, cy - 20, lt, .5, 1.7, 30, '#ffffff', 5, 120, 1);
  particlesFall(680, 640, cy - 20, lt, .5, 1.7, 30, '#1D1D1F', 4.5, 120, 77);
};
ACT.boil_pasta = (lt, t, p) => {
  const cx = 540, cy = 900;
  flames(cx, cy + 205, t, 380);
  steam(cx, cy - 170, t, 6, 360, 330, '200,190,180', .55);
  const top = pot(cx, cy, t);
  // strands
  const drop = easeOut(prog(lt, .9, 1.6)), soft = easeInOut(prog(lt, 1.8, 3.2));
  ctx.save(); ctx.beginPath(); ctx.rect(0, 450, W, top + 10 - 450); ctx.ellipse(cx, top + 6, 226, 38, 0, 0, Math.PI); ctx.clip();
  for (let i = 0; i < 11; i++) {
    const bx = cx - 60 + i * 12, baseY = lerp(top - 720, top - 200, drop) + soft * 110;
    const ang = (i - 5) * (0.05 + soft * 0.12);
    ctx.beginPath(); ctx.moveTo(bx, baseY + 300); ctx.quadraticCurveTo(bx + Math.sin(ang) * 200, baseY + 120, bx + Math.sin(ang) * 330, baseY - 60 + Math.abs(ang) * 120 * soft);
    ctx.lineCap = 'round'; ctx.strokeStyle = C.pastaD; ctx.lineWidth = 16; ctx.stroke(); ctx.strokeStyle = C.pasta; ctx.lineWidth = 10; ctx.stroke();
  }
  ctx.restore();
  ctx.beginPath(); ctx.ellipse(cx, top, 252, 52, 0, 0, Math.PI); ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.stroke();
  // salt pinch
  particlesFall(cx + 120, 520, top, lt, .2, .9, 26, '#fff', 6, 60, 300);
  // timer
  const tp = pop(lt, 1.2, .4);
  if (tp > 0) scaledAt(880, 600, tp, () => {
    circ(880, 600, 82); fs('#fff', C.ink, 8);
    const p = prog(lt, 1.4, 3.8);
    ctx.beginPath(); ctx.moveTo(880, 600); ctx.arc(880, 600, 66, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); ctx.closePath(); fs('rgba(224,49,43,0.85)');
    ctx.textAlign = 'center'; ctx.font = '54px Anton'; ctx.fillStyle = C.ink; ctx.fillText(Math.round(lerp(0, 10, p)) + "'", 880, 620);
  });
};
ACT.alfredo_sauce = (lt, t, p) => {
  const cx = 540, cy = 920;
  flames(cx, cy + 135, t);
  const pb = prog(lt, .1, 1.4), pc = prog(lt, 2.3, 3.6), pp = prog(lt, 3.9, 5.2);
  pan(cx, cy, 300, () => {
    const pr = .25 + .75 * easeOut(pb);
    const col = pp > 0 ? mix('#F8EED8', '#F0DCA6', pp) : mix('#F7D774', '#F8EED8', pc);
    ell(cx, cy + 4, 270 * pr, 105 * pr); fs(col);
    // garlic bits
    for (let i = 0; i < 18; i++) { const p = prog(lt, 1.3 + rnd(i) * .6, 1.6 + rnd(i) * .6); if (p < 1) continue;
      ctx.fillStyle = `rgba(250,246,230,${1 - pc * .8})`; ctx.strokeStyle = `rgba(160,140,100,${1 - pc * .8})`; ctx.lineWidth = 2;
      const x = cx + (rnd(i + 40) - .5) * 360, y = cy + (rnd(i + 80) - .5) * 120; ctx.beginPath(); ctx.rect(x - 7, y - 6, 14, 12); ctx.fill(); ctx.stroke(); }
    // stir swirl
    if (lt > 4.1) { ctx.strokeStyle = 'rgba(200,160,90,0.5)'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(cx, cy + 4, 60 + i * 60, 24 + i * 22, 0, t * 3 + i, t * 3 + i + 2.2); ctx.stroke(); } }
    // parmesan shreds settled
    for (let i = 0; i < 26; i++) { const p = prog(lt, 4.0 + rnd(i) * 1.0, 4.4 + rnd(i) * 1.0); if (p < 1) continue;
      ctx.save(); ctx.translate(cx + (rnd(i + 11) - .5) * 380, cy + (rnd(i + 13) - .5) * 140); ctx.rotate(rnd(i) * 3 + t * (lt > 4.1 ? .8 : 0)); ctx.globalAlpha = 1 - prog(lt, 5.2, 5.9) * .7; rr(-12, -4, 24, 8, 3); fs('#FFF3C4', '#D9B85A', 2); ctx.restore(); }
  });
  butter(cx, cy - 10, 150 * (1 - easeInOut(pb)));
  // garlic falling
  for (let i = 0; i < 18; i++) { const st = 1.3 + rnd(i) * .6, p = prog(lt, st, st + .3); if (p <= 0 || p >= 1) continue;
    ctx.fillStyle = '#FAF6E6'; ctx.strokeStyle = C.ink; ctx.lineWidth = 2; const x = cx + (rnd(i + 40) - .5) * 360, y = lerp(600, cy + (rnd(i + 80) - .5) * 120, p * p); ctx.beginPath(); ctx.rect(x - 7, y - 6, 14, 12); ctx.fill(); ctx.stroke(); }
  if (lt > 1.0 && lt < 2.4) withAlpha(Math.min(prog(lt, 1.0, 1.2), 1 - prog(lt, 2.2, 2.4)), () => garlic(820, 590, .9));
  // cream
  const ca = Math.min(prog(lt, 2.0, 2.3), 1 - prog(lt, 3.7, 4.0));
  if (ca > 0) withAlpha(ca, () => {
    const tilt = lerp(0, -1.9, easeOut(prog(lt, 2.0, 2.5)));
    if (lt > 2.4 && lt < 3.7) { const wv = Math.sin(t * 20) * 4;
      ctx.beginPath(); ctx.moveTo(660, 610); ctx.quadraticCurveTo(600 + wv, 700, 570, cy - 10); ctx.strokeStyle = C.ink; ctx.lineWidth = 34 + wv; ctx.stroke(); ctx.strokeStyle = '#FFFDF6'; ctx.lineWidth = 24 + wv; ctx.stroke(); }
    carton(760, 560, tilt);
  });
  // parmesan
  const pa = Math.min(prog(lt, 3.7, 4.0), 1 - prog(lt, 5.3, 5.6));
  if (pa > 0) withAlpha(pa, () => { cheese(330, 590, 1.1, Math.sin(t * 18) * .08);
    for (let i = 0; i < 26; i++) { const st = 4.0 + rnd(i) * 1.0, p = prog(lt, st, st + .4); if (p <= 0 || p >= 1) continue;
      ctx.save(); ctx.translate(lerp(330, cx + (rnd(i + 11) - .5) * 380, p), lerp(630, cy + (rnd(i + 13) - .5) * 140, p * p)); ctx.rotate(p * 6 + i); rr(-12, -4, 24, 8, 3); fs('#FFF3C4', '#D9B85A', 2); ctx.restore(); } });
  // spoon
  if (lt > 4.1) { const a = t * 3; const sx = cx + Math.cos(a) * 140, sy = cy + 4 + Math.sin(a) * 50;
    ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 170, sy - 330); ctx.strokeStyle = C.ink; ctx.lineWidth = 32; ctx.stroke(); ctx.strokeStyle = C.wood; ctx.lineWidth = 20; ctx.stroke(); ell(sx, sy, 40, 22, -0.5); fs(C.wood, C.ink, 6); ctx.restore(); }
  steam(cx, cy - 60, t, 5, 360, 300);
};
ACT.slice_toss = (lt, t, p) => {
  const cx = 540, cy = 900;
  const a1 = 1 - prog(lt, 1.9, 2.2), a2 = prog(lt, 2.0, 2.3);
  if (a1 > 0) withAlpha(a1, () => {
    board(cx, cy);
    const kx = lerp(cx - 150, cx + 160, prog(lt, .3, 1.8));
    for (let i = 0; i < 6; i++) {
      const x0 = cx - 160 + i * 55, sep = clamp((kx - x0) / 40) * (i - 2.5) * 14;
      ctx.save(); ctx.beginPath(); ctx.rect(x0 + sep, cy - 150, 55, 300); ctx.clip(); ctx.translate(sep, 0);
      chickenBreast(cx, cy, 380, 210, C.gold, 1); ctx.restore();
    }
    const kp = lt * 7; knife(kx, cy - 40 - Math.abs(Math.sin(kp)) * 70, 0.1);
  });
  if (a2 > 0) withAlpha(a2, () => {
    const toss = Math.max(0, Math.sin(Math.PI * prog(lt, 3.0, 3.6))) * 1;
    flames(cx, cy + 135, t);
    pan(cx, cy + (toss * -20), 300, () => { ell(cx, cy + 4, 260, 100); fs('#F2E0B0'); });
    ctx.save(); ctx.beginPath(); ctx.ellipse(cx, cy + 4 - toss * 20, 270, 110 + toss * 160, 0, 0, Math.PI * 2); ctx.clip();
    strands(cx, cy - toss * 120, 220, 80, 16, 5, toss * 60);
    for (let i = 0; i < 6; i++) { const p = easeOut(prog(lt, 2.3 + i * .08, 2.7 + i * .08)); if (p <= 0) continue;
      const x = cx - 150 + i * 60 + (rnd(i) - .5) * 40, y = lerp(cy - 500, cy - 10 + (rnd(i + 4) - .5) * 60, p) - toss * (100 + 80 * rnd(i + 2));
      ctx.save(); ctx.translate(x, y); ctx.rotate(rnd(i) * 1.5 - .7 + toss); rr(-30, -18, 60, 36, 12); fs(C.gold, C.ink, 5); rr(-20, -10, 40, 18, 8); fs('#F1C27A'); ctx.restore(); }
    ctx.restore();
    steam(cx, cy - 60, t, 5, 360, 300);
  });
};
ACT.plate_nest = (lt, t, p) => {
  // tablecloth
  ctx.save(); rr(70, 500, 940, 780, 40); ctx.clip(); ctx.fillStyle = '#fff'; ctx.fillRect(70, 500, 940, 780);
  ctx.fillStyle = 'rgba(224,49,43,0.55)'; for (let x = 70; x < 1010; x += 90) ctx.fillRect(x, 500, 45, 780); for (let y = 500; y < 1280; y += 90) ctx.fillRect(70, y, 940, 45);
  ctx.restore(); rr(70, 500, 940, 780, 40); fs(null, C.ink, 8);
  plate(540, 890, 1.05, easeOut(prog(lt, .2, 1.5)), prog(lt, 1.4, 2.7), prog(lt, 2.6, 3.6), t, lt);
  if (lt > .6) steam(540, 760, t, 6, 300, 260);
  // fork & knife
};
