// Generic scenes driven by a recipe file (recipes/*.json)
const ACT = {};   // step animations   (actions_*.js)
const HERO = {};  // finished-dish drawings for the hook
HERO.alfredo_plate = (x, y, s, t) => plate(x, y, s, 1, 1, 1, t, 99);

// Ingredient icons: name -> draw(ix, iy)
const ICON = {
  chicken: (x, y) => chickenBreast(x, y, 170, 100, C.raw),
  nest: (x, y) => nestIcon(x, y, .85),
  butter: (x, y) => butter(x - 10, y + 10, 130),
  garlic: (x, y) => garlic(x, y + 10, .8),
  cream: (x, y) => scaledAt(x, y, .58, () => carton(x, y - 15, 0, 'CREMA')),
  cheese: (x, y) => cheese(x, y + 10, .9),
  salt: (x, y) => scaledAt(x, y, .62, () => shaker(x, y - 20, false, 0)),
  pepper: (x, y) => scaledAt(x, y, .62, () => shaker(x, y - 20, true, 0)),
  parsley: (x, y) => parsley(x, y + 5, .75),
  cilantro: (x, y) => parsley(x, y + 5, .75),
  flour: (x, y) => scaledAt(x, y - 10, .42, () => flourBag(x, y - 10, 0)),
  water: (x, y) => scaledAt(x, y, .62, () => glass(x, y, 0, .75)),
  avocado: (x, y) => avocado(x, y + 5, .75),
  mayo: (x, y) => mayoJar(x, y + 5, .62),
  onion: (x, y) => onion(x, y + 10, .7),
  lime: (x, y) => lime(x, y, .8),
  pork: (x, y) => porkSlice(x, y + 5, 165, 105, 0, 0, -.12, 4),
  chiles: (x, y) => { chile(x - 20, y - 22, .75, -.2); chile(x - 30, y + 14, .75, .15); achiote(x + 55, y + 30, .62, 0); },
  pineapple: (x, y) => pineappleWhole(x, y + 8, .66),
  tortillas: (x, y) => tortillaStack(x, y - 6, .9),
};

const SCN = {};
SCN.hook = (lt, t, R) => {
  header(lt, { tag: R.tag, a: R.title.a, b: R.title.b, en: R.en, center: true });
  const s = 0.62 * easeBack(prog(lt, .3, .9));
  if (s > 0) { lit(() => HERO[R.hero](540, 790, s, t), { zoom: 1 + 0.03 * lt / 3.5, cy: 790 }); withAlpha(prog(lt, .8, 1.2), () => steam(540, 690, t, 6, 260, 240)); }
  const p = pop(lt, 1.0, .45);
  if (p > 0) scaledAt(860, 640, p, () => { ctx.save(); ctx.translate(860, 640); ctx.rotate(0.18 + Math.sin(t * 3) * .05);
    circ(0, 0, 110); fs(C.red, C.ink, 8); ctx.textAlign = 'center'; ctx.fillStyle = '#fff';
    ctx.font = '64px Anton'; ctx.fillText(`${R.steps.length} PASOS`, 0, 10); ctx.font = '600 28px Inter'; ctx.fillText(`${R.steps.length} easy steps`, 0, 52); ctx.restore(); });
};
SCN.ingr = (lt, t, R) => {
  header(lt, { tag: '// lo que necesitas · what you need', a: 'LOS', b: 'INGREDIENTES', en: 'The ingredients' });
  R.ingredients.slice(0, 9).forEach(([es, en, ic], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 45 + col * 335, y = 490 + row * 250, w = 315, h = 230;
    const p = pop(lt, .35 + i * .2, .4);
    if (p <= 0) return;
    scaledAt(x + w / 2, y + h / 2, p, () => {
      ctx.shadowColor = 'rgba(60,30,10,0.15)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10; rr(x, y, w, h, 26); fs('#fff'); ctx.shadowColor = 'transparent';
      (ICON[ic] || ICON.salt)(x + w / 2, y + 85);
      ctx.textAlign = 'center'; ctx.fillStyle = C.ink;
      let fsz = 42; ctx.font = `${fsz}px Anton`; const mw = ctx.measureText(es).width; if (mw > w - 30) fsz *= (w - 30) / mw;
      ctx.font = `${fsz}px Anton`; ctx.fillText(es, x + w / 2, y + 182);
      ctx.fillStyle = C.gray; ctx.font = '500 25px Inter'; ctx.fillText(en, x + w / 2, y + 214);
    });
  });
};
SCN.step = (lt, t, R, S, n) => {
  const total = R.steps.length;
  header(lt, { tag: `// paso ${n} · ${S.tag}`, a: S.a, b: S.b, en: S.en, step: String(n), total });
  lit(() => ACT[S.action](lt, t, S.params || {}), { zoom: 1 + 0.04 * easeInOut(prog(lt, 0, S.dur || 5)) });
  checklist(lt, `PASO ${n} · STEP ${n}`, S.check);
  if (S.error) errorMark(lt, S.error);
  if (S.secreto) secretStamp(lt, S.secreto);
  if (S.bubble) chefBubble(lt, S.bubble);
};
// "ERROR DE NOVATO": X roja + texto ES grande / EN pequeño. Sale en `at` y se va ~1,2 s después.
function errorMark(lt, e) {
  const at = e.at || 0, a = Math.min(prog(lt, at, at + .15), 1 - prog(lt, at + .9, at + 1.25)); if (a <= 0) return;
  const p = pop(lt, at, .35);
  withAlpha(a, () => {
    scaledAt(540, 900, p, () => { ctx.lineCap = 'round';
      for (const [x1, y1, x2, y2] of [[400, 790, 680, 1010], [680, 790, 400, 1010]]) { ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.strokeStyle = C.ink; ctx.lineWidth = 58; ctx.stroke(); ctx.strokeStyle = C.red; ctx.lineWidth = 40; ctx.stroke(); } });
    scaledAt(540, 600, p, () => {
      let fz = 66; ctx.font = `${fz}px Anton`; let mw = ctx.measureText(e.es).width; if (mw > 820) { fz *= 820 / mw; ctx.font = `${fz}px Anton`; mw = 820; }
      ctx.save(); ctx.translate(540, 600); ctx.rotate(-.03);
      rr(-mw / 2 - 40, -78, mw + 80, 150, 26); fs('#fff', C.red, 8);
      ctx.textAlign = 'center'; ctx.fillStyle = C.red; ctx.fillText(e.es, 0, 4);
      ctx.font = '600 32px Inter'; ctx.fillStyle = C.gray; ctx.fillText(e.en || '', 0, 50); ctx.restore();
    });
  });
}
// Bocadillo del chef (arriba a la derecha del chef, ancho según el texto)
function chefBubble(lt, b) {
  const p = pop(lt, b.at || 0, .4); if (p <= 0) return;
  ctx.font = '46px "Lilita One"'; const tw = ctx.measureText(b.es).width, w = tw + 64, h = 84;
  const cx = clamp(860, 560 + w / 2, 1040 - w / 2), cy = 1150;
  scaledAt(cx, cy + h / 2, p, () => { ctx.save(); ctx.translate(cx, cy); ctx.rotate(-.04);
    ctx.beginPath(); ctx.moveTo(-10, h / 2 - 4); ctx.lineTo(-38, h / 2 + 46); ctx.lineTo(34, h / 2 - 4); ctx.closePath(); fs('#fff', C.ink, 6);
    rr(-w / 2, -h / 2, w, h, 42); fs('#fff', C.ink, 6);
    ctx.beginPath(); ctx.moveTo(-6, h / 2 - 3); ctx.lineTo(30, h / 2 - 3); ctx.strokeStyle = '#fff'; ctx.lineWidth = 8; ctx.stroke();
    ctx.textAlign = 'center'; ctx.fillStyle = C.red; ctx.fillText(b.es, 0, 16); ctx.restore(); });
}
// Sello "SECRETO DE COCINA": un truco real de restaurante por video (ver ADN.md)
function secretStamp(lt, sc) {
  const p = pop(lt, sc.at || 1, .45); if (p <= 0) return;
  ctx.save(); ctx.translate(540, 500); ctx.rotate(-0.04); ctx.scale(p, p);
  ctx.font = '40px Anton'; const tw = Math.max(ctx.measureText(sc.es).width, 360) + 150;
  rr(-tw / 2, -52, tw, 104, 18); fs(C.ink);
  rr(-tw / 2 + 8, -44, tw - 16, 88, 12); fs(null, '#FFC93C', 3);
  // candado
  const lx = -tw / 2 + 58; rr(lx - 20, -8, 40, 34, 6); fs('#FFC93C'); ctx.beginPath(); ctx.arc(lx, -10, 13, Math.PI, 0); ctx.strokeStyle = '#FFC93C'; ctx.lineWidth = 7; ctx.stroke();
  ctx.textAlign = 'left'; ctx.fillStyle = '#FFC93C'; ctx.font = '700 24px "JetBrains Mono"'; ctx.fillText('SECRETO DE COCINA', lx + 42, -14);
  ctx.fillStyle = '#fff'; ctx.font = '40px Anton'; ctx.fillText(sc.es, lx + 42, 30);
  ctx.restore();
}
function star(x, y, r, col) { ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, rr2 = i % 2 ? r * .45 : r; ctx.lineTo(x + Math.cos(a) * rr2, y + Math.sin(a) * rr2); } ctx.closePath(); fs(col, C.ink, 5); }
SCN.taste = (lt, t, R) => {
  header(lt, { tag: '// la prueba · taste test', a: 'LA', b: 'PRUEBA', en: 'The taste test', center: true });
  const b = pop(lt, 1.5, .45);
  if (b > 0) scaledAt(540, 680, b, () => {
    rr(170, 520, 740, 230, 60); fs('#fff', C.ink, 9);
    ctx.beginPath(); ctx.moveTo(500, 744); ctx.lineTo(560, 830); ctx.lineTo(600, 744); fs('#fff'); ctx.beginPath(); ctx.moveTo(500, 748); ctx.lineTo(560, 830); ctx.lineTo(600, 748); ctx.strokeStyle = C.ink; ctx.lineWidth = 9; ctx.stroke();
    ctx.textAlign = 'center'; let fz = 120; ctx.font = `${fz}px "Lilita One"`; const mw = ctx.measureText(R.taste.say).width; if (mw > 680) fz *= 680 / mw;
    ctx.font = `${fz}px "Lilita One"`; ctx.fillStyle = C.red; ctx.fillText(R.taste.say, 540, 660);
    ctx.font = '600 34px Inter'; ctx.fillStyle = C.gray; ctx.fillText(R.taste.sub, 540, 715);
  });
  for (let i = 0; i < 6; i++) { const p = pop(lt, 1.7 + i * .08, .4); if (p <= 0) continue;
    const a = i / 6 * Math.PI * 2 + t * .8, x = 540 + Math.cos(a) * 420, y = 1150 + Math.sin(a) * 200;
    ctx.save(); ctx.translate(x, y); ctx.scale(p, p); ctx.rotate(t * 2 + i); star(0, 0, 34, '#FFC93C'); ctx.restore(); }
  const r = pop(lt, 2.2, .4);
  if (r > 0) scaledAt(880, 950, r, () => { ctx.save(); ctx.translate(880, 950); ctx.rotate(-.15); rr(-110, -60, 220, 120, 26); fs(C.ink); ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = '80px Anton'; ctx.fillText('10/10', 0, 30); ctx.restore(); });
};
SCN.outro = (lt, t, R) => {
  const p = pop(lt, .05, .5);
  scaledAt(540, 520, p, () => {
    ctx.textAlign = 'center'; ctx.font = '230px "Lilita One"';
    const w1 = ctx.measureText('Red').width, w2 = ctx.measureText('Kid').width, x0 = 540 - (w1 + w2) / 2;
    ctx.textAlign = 'left'; ctx.lineWidth = 16; ctx.strokeStyle = C.ink; ctx.lineJoin = 'round';
    ctx.strokeText('Red', x0, 600); ctx.fillStyle = C.red; ctx.fillText('Red', x0, 600);
    ctx.strokeText('Kid', x0 + w1, 600); ctx.fillStyle = '#fff'; ctx.fillText('Kid', x0 + w1, 600);
  });
  withAlpha(prog(lt, .3, .6), () => {
    ctx.textAlign = 'center'; ctx.fillStyle = C.ink; ctx.font = '74px Anton'; ctx.fillText('SÍGUEME PARA MÁS RECETAS', 540, 760);
    ctx.fillStyle = C.gray; ctx.font = '600 44px Inter'; ctx.fillText('Follow for more recipes', 540, 830);
  });
  const b = pop(lt, .6, .4) * (1 + Math.sin(t * 8) * .04);
  if (b > 0) scaledAt(540, 950, b, () => { rr(290, 895, 500, 110, 55); fs(C.red, C.ink, 8); ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = '60px Anton'; ctx.fillText('SEGUIR · FOLLOW', 540, 972); });
};

// ---------- timeline + main render ----------
let RECIPE = null;
const DUR = { hook: 3.5, ingr: 4.5, taste: 3.5, outro: 2.5 };
window.init = async function (recipe, fonts) {
  for (const [name, b64] of Object.entries(fonts)) {
    const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const ff = new FontFace(name, bin.buffer); await ff.load(); document.fonts.add(ff);
  }
  await document.fonts.load('600 40px Inter'); await document.fonts.load('40px "JetBrains Mono"');
  RECIPE = recipe; LOOK.on = recipe.look !== 'plano'; if (LOOK.on) buildLook();
  const list = [{ type: 'hook' }, { type: 'ingr' }, ...recipe.steps.map((s, i) => ({ type: 'step', step: s, n: i + 1 })), { type: 'taste' }, { type: 'outro' }];
  let acc = 0;
  SCENES = list.map(x => { const dur = x.type === 'step' ? (x.step.dur || 4.5) : DUR[x.type]; const o = { ...x, dur, start: acc, end: acc + dur }; acc += dur; return o; });
  window.TOTAL = acc; window.ready = true;
  // events for the sound track
  return { total: acc, scenes: SCENES.map(s => ({ type: s.type, start: s.start, dur: s.dur, sfx: s.step ? (s.step.sfx || null) : null, ticks: s.step ? s.step.check.map(c => c[2]) : [], })), ingredients: recipe.ingredients.length };
};
function layOf(type) { return LAY[type] || LAY.step; }
function sceneAt(t) { for (let i = 0; i < SCENES.length; i++) if (t < SCENES[i].end || i === SCENES.length - 1) return i; }
window.render = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.textBaseline = 'alphabetic';
  background(t);
  const i = sceneAt(t), s = SCENES[i], lt = t - s.start;
  const a = Math.min(prog(lt, 0, .22), i === SCENES.length - 1 ? 1 : 1 - prog(lt, s.dur - .18, s.dur));
  ctx.save(); ctx.globalAlpha = a; SCN[s.type](lt, t, RECIPE, s.step, s.n); ctx.restore();
  const L = layOf(s.type), P = i > 0 ? layOf(SCENES[i - 1].type) : L;
  const k = easeInOut(prog(lt, 0, .55));
  const x = lerp(P[0], L[0], k), y = lerp(P[1], L[1], k), sc = lerp(P[2], L[2], k);
  const st = { t, pose: L[3], hold: RECIPE.taste.hold };
  st.talk = Math.sin(t * 2.1) > -0.4 ? .25 + .75 * Math.abs(Math.sin(t * 13)) : .1;
  if (s.type === 'taste') {
    if (lt < 1.5) { st.pose = 'taste'; st.eyesClosed = lt > .4; st.k = lt < .4 ? 1 - lt / .4 : 0; st.talk = lt > .4 ? .1 + .15 * Math.abs(Math.sin(t * 9)) : .2; st.brow = lt > .4 ? 10 : 0; }
    else { st.pose = 'kiss'; st.k = prog(lt, 1.5, 2.0); st.eyesClosed = lt < 2.2; st.talk = .7; st.brow = 14; }
  }
  if (s.type === 'hook' || s.type === 'outro') st.brow = 8;
  lit(() => chef(x, y, sc, st), { blur: 30, drop: 18, hi: 0.12, shade: 0.08 });
  lookFinish(t);
  ctx.fillStyle = 'rgba(29,29,31,0.12)'; ctx.fillRect(0, H - 10, W, 10); ctx.fillStyle = C.red; ctx.fillRect(0, H - 10, W * (t / window.TOTAL), 10);
};
