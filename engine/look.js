// "Look real" de RedKid: cocina de fondo, luz y sombras, cámara, grano de película.
// Se aplica igual a todas las recetas. Desactivar: añadir "look": "plano" en la receta.
const LOOK = { on: true };
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const LAYER = mk(W, H), LCTX = LAYER.getContext('2d');
let KITCHEN = null, VIGNETTE = null, GRAIN = null;
const COUNTER_Y = 1060;

function buildLook() {
  // --- pared de azulejos + encimera de madera (se dibuja una vez) ---
  const raw = mk(W, H), g = raw.getContext('2d');
  let gr = g.createLinearGradient(0, 0, 0, COUNTER_Y); gr.addColorStop(0, '#F6EFE6'); gr.addColorStop(1, '#E6D8C6');
  g.fillStyle = gr; g.fillRect(0, 0, W, COUNTER_Y);
  const tw = 150, th = 76;
  for (let r = 0, y = 0; y < COUNTER_Y; r++, y += th) for (let x = (r % 2) * -tw / 2; x < W; x += tw) {
    const v = (rnd(r * 31 + x) - .5) * 10;
    g.fillStyle = `rgba(${245 + v},${238 + v},${228 + v},1)`; g.beginPath(); g.roundRect(x + 3, y + 3, tw - 6, th - 6, 6); g.fill();
    const hl = g.createLinearGradient(0, y, 0, y + th); hl.addColorStop(0, 'rgba(255,255,255,0.55)'); hl.addColorStop(.35, 'rgba(255,255,255,0)'); hl.addColorStop(1, 'rgba(120,90,60,0.10)');
    g.fillStyle = hl; g.beginPath(); g.roundRect(x + 3, y + 3, tw - 6, th - 6, 6); g.fill();
  }
  // luz de ventana (bandas diagonales suaves)
  g.save(); g.globalCompositeOperation = 'lighter';
  for (const [x0, w0, a] of [[-200, 260, .10], [160, 140, .07], [420, 90, .05]]) {
    g.beginPath(); g.moveTo(x0, 0); g.lineTo(x0 + w0, 0); g.lineTo(x0 + w0 + 700, COUNTER_Y); g.lineTo(x0 + 700, COUNTER_Y); g.closePath();
    const lg = g.createLinearGradient(0, 0, 0, COUNTER_Y); lg.addColorStop(0, `rgba(255,236,200,${a})`); lg.addColorStop(1, 'rgba(255,236,200,0)'); g.fillStyle = lg; g.fill();
  }
  g.restore();
  // sombra donde la pared toca la encimera
  gr = g.createLinearGradient(0, COUNTER_Y - 120, 0, COUNTER_Y); gr.addColorStop(0, 'rgba(70,45,20,0)'); gr.addColorStop(1, 'rgba(70,45,20,0.28)');
  g.fillStyle = gr; g.fillRect(0, COUNTER_Y - 120, W, 120);
  // encimera de madera
  gr = g.createLinearGradient(0, COUNTER_Y, 0, H); gr.addColorStop(0, '#C99566'); gr.addColorStop(.25, '#B57F4F'); gr.addColorStop(1, '#7E5230');
  g.fillStyle = gr; g.fillRect(0, COUNTER_Y, W, H - COUNTER_Y);
  for (let i = 0; i < 9; i++) { const x = i * 125 + 20; g.fillStyle = `rgba(60,30,10,${0.06 + rnd(i) * .06})`; g.fillRect(x, COUNTER_Y, 3, H); }
  g.lineWidth = 2;
  for (let i = 0; i < 140; i++) { const y = COUNTER_Y + rnd(i + 5) * (H - COUNTER_Y), x = rnd(i + 9) * W, len = 120 + rnd(i) * 300;
    g.strokeStyle = `rgba(70,35,10,${0.05 + rnd(i + 2) * .08})`; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + len * .3, y - 6, x + len * .6, y + 6, x + len, y); g.stroke(); }
  g.fillStyle = 'rgba(255,230,190,0.55)'; g.fillRect(0, COUNTER_Y, W, 5);
  g.fillStyle = 'rgba(60,30,10,0.35)'; g.fillRect(0, COUNTER_Y + 5, W, 3);
  // brillo de la ventana sobre la encimera
  const rg = g.createRadialGradient(330, COUNTER_Y + 120, 20, 330, COUNTER_Y + 120, 520); rg.addColorStop(0, 'rgba(255,240,210,0.30)'); rg.addColorStop(1, 'rgba(255,240,210,0)');
  g.fillStyle = rg; g.fillRect(0, COUNTER_Y, W, 700);
  // un poco desenfocado: el fondo queda "detrás", como con cámara
  KITCHEN = mk(W, H); const k = KITCHEN.getContext('2d'); k.filter = 'blur(2.5px)'; k.drawImage(raw, 0, 0); k.filter = 'none';
  // velo claro arriba para que el título se lea bien
  gr = k.createLinearGradient(0, 0, 0, 480); gr.addColorStop(0, 'rgba(251,243,232,0.92)'); gr.addColorStop(.75, 'rgba(251,243,232,0.6)'); gr.addColorStop(1, 'rgba(251,243,232,0)');
  k.fillStyle = gr; k.fillRect(0, 0, W, 480);
  // --- viñeta ---
  VIGNETTE = mk(W, H); const v = VIGNETTE.getContext('2d');
  const vg = v.createRadialGradient(W / 2, H * .48, H * .32, W / 2, H * .5, H * .72); vg.addColorStop(0, 'rgba(30,15,5,0)'); vg.addColorStop(1, 'rgba(30,15,5,0.38)');
  v.fillStyle = vg; v.fillRect(0, 0, W, H);
  // --- grano ---
  GRAIN = mk(256, 256); const gc = GRAIN.getContext('2d'), id = gc.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const n = 128 + (Math.random() - .5) * 120; id.data[i] = id.data[i + 1] = id.data[i + 2] = n; id.data[i + 3] = 255; }
  gc.putImageData(id, 0, 0);
}

// Dibuja fn() en una capa aparte y la pega con luz, sombra y zoom de cámara
function lit(fn, o = {}) {
  if (!LOOK.on) { fn(); return; }
  const main = ctx; LCTX.setTransform(1, 0, 0, 1, 0, 0); LCTX.globalAlpha = 1; LCTX.globalCompositeOperation = 'source-over'; LCTX.clearRect(0, 0, W, H);
  ctx = LCTX; try { fn(); } finally { ctx = main; }
  // luz: desde arriba-izquierda (ventana), sombra abajo-derecha
  LCTX.save(); LCTX.setTransform(1, 0, 0, 1, 0, 0); LCTX.globalAlpha = 1; LCTX.globalCompositeOperation = 'source-atop';
  const lg = LCTX.createLinearGradient(160, 300, 980, 1500);
  const hi = o.hi ?? 0.22, sh = o.shade ?? 0.26;
  lg.addColorStop(0, `rgba(255,245,225,${hi})`); lg.addColorStop(.45, 'rgba(255,245,225,0)'); lg.addColorStop(1, `rgba(40,20,5,${sh})`);
  LCTX.fillStyle = lg; LCTX.fillRect(0, 0, W, H);
  LCTX.restore();
  const z = o.zoom || 1, cx = o.cx || 540, cy = o.cy || 880;
  ctx.save(); ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy);
  ctx.shadowColor = 'rgba(45,22,5,0.38)'; ctx.shadowBlur = o.blur || 38; ctx.shadowOffsetX = 10; ctx.shadowOffsetY = o.drop || 26;
  ctx.drawImage(LAYER, 0, 0); ctx.restore();
}

function lookBackground() { ctx.drawImage(KITCHEN, 0, 0); }
function lookFinish(t) {
  if (!LOOK.on) return;
  ctx.drawImage(VIGNETTE, 0, 0);
  ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.10;
  const f = Math.floor(t * 30), ox = Math.floor(rnd(f) * 256), oy = Math.floor(rnd(f + 7) * 256);
  ctx.translate(-ox, -oy); ctx.fillStyle = ctx.createPattern(GRAIN, 'repeat'); ctx.fillRect(0, 0, W + 256, H + 256); ctx.restore();
}
