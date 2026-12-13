// Logo "ElChef RedKid": la R está hecha con utensilios de cocina
// (palo = cuchillo de chef, panza = cucharón, pata = batidor). Se usa en el neón y en las letras del video.
export function drawR(g, x, y, s, col, hole = '#16181c') {
  // caja de dibujo: x 0..140, y -100..100 (alto = una mayúscula)
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = col; g.fillStyle = col; g.lineCap = 'round'; g.lineJoin = 'round';
  // cuchillo de chef = palo de la R (mango arriba con remaches, hoja hacia abajo)
  g.beginPath(); g.roundRect(0, -100, 36, 46, 9); g.fill();
  g.fillStyle = hole; for (const ry of [-86, -68]) { g.beginPath(); g.arc(18, ry, 5, 0, 7); g.fill(); } g.fillStyle = col;
  g.fillRect(-3, -54, 42, 8);
  g.beginPath(); g.moveTo(0, -46); g.lineTo(36, -46); g.lineTo(36, 62); g.quadraticCurveTo(30, 94, 2, 100); g.lineTo(0, 100); g.closePath(); g.fill();
  // cucharón = panza de la R
  g.lineWidth = 24; g.beginPath(); g.moveTo(36, -84); g.lineTo(78, -84); g.arc(78, -42, 42, -Math.PI / 2, Math.PI / 2); g.lineTo(36, 0); g.stroke();
  // batidor = pata de la R
  g.lineWidth = 22; g.beginPath(); g.moveTo(58, 4); g.lineTo(80, 40); g.stroke();
  g.lineWidth = 9; for (const k of [-1, -.4, .3, 1]) { g.beginPath(); g.moveTo(80, 40); g.bezierCurveTo(80 + k * 22 + 8, 62, 112 + k * 14, 88, 132, 100); g.stroke(); }
  g.restore();
}
// dibuja el logo completo: "ElChef" pequeño arriba y "[R]edKid" grande
export function drawLogo(g, cx, cy, size, { red = '#e2312d', white = '#fff8f0', accent = '#22a55b', neon = false } = {}) {
  const glow = (fn, col) => { if (!neon) { fn(col); return; } g.save(); g.shadowColor = col; for (const b of [46, 24, 10]) { g.shadowBlur = b; fn(col); } g.restore(); fn('#fff8f0'); };
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const big = `800 ${size}px Unbounded`; g.font = big; const k = size * .0037, wE = g.measureText('edKid').width, wR = 140 * k + size * .06, total = wR + wE;
  const x0 = cx - total / 2;
  glow(c => drawR(g, x0, cy - 100 * k, k, c, neon ? '#3a0d0b' : '#16181c'), red);
  glow(c => { g.font = big; g.fillStyle = c; g.fillText('ed', x0 + wR, cy); }, red);
  glow(c => { g.font = big; g.fillStyle = c; g.fillText('Kid', x0 + wR + g.measureText('ed').width, cy); }, white);
  glow(c => { g.font = `800 ${size * .34}px Unbounded`; g.fillStyle = c; g.textAlign = 'left'; g.fillText('El Chef', x0 + wR * .15, cy - size * .98); }, accent);
}

// Logo en MADERA CLARA (como un rodillo de cocina) con el neón como línea de contorno alrededor.
// 60-30-10: fondo neutro oscuro, madera cálida, neón del país solo en el contorno.
function woodPattern(g, w, h, y0, y1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d');
  const gr = q.createLinearGradient(0, y0, 0, y1);   // sombreado cilíndrico de rodillo
  gr.addColorStop(0, '#c99b62'); gr.addColorStop(.22, '#f3dbb0'); gr.addColorStop(.45, '#ecd09f'); gr.addColorStop(.8, '#d6ad74'); gr.addColorStop(1, '#a9773f');
  q.fillStyle = gr; q.fillRect(0, 0, w, h);
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 90; i++) {   // vetas
    const y = y0 + r() * (y1 - y0), a = .05 + r() * .12, amp = 2 + r() * 6, f = .004 + r() * .01, ph = r() * 9;
    q.strokeStyle = `rgba(${120 + r() * 30 | 0},${72 + r() * 20 | 0},${30},${a})`; q.lineWidth = .8 + r() * 2.4; q.beginPath();
    for (let x = 0; x <= w; x += 8) q.lineTo(x, y + Math.sin(x * f + ph) * amp + Math.sin(x * f * 3.1) * amp * .3); q.stroke();
  }
  for (let i = 0; i < 6; i++) { const x = r() * w, y = y0 + r() * (y1 - y0); const k = q.createRadialGradient(x, y, 1, x, y, 14); k.addColorStop(0, 'rgba(110,62,25,.35)'); k.addColorStop(1, 'rgba(110,62,25,0)'); q.fillStyle = k; q.fillRect(x - 16, y - 16, 32, 32); }  // nudos
  return c;
}
export function drawLogoWood(g, cx, cy, size, { red = '#e2312d', accent = '#22a55b', line = 7, glow = true } = {}) {
  const W = g.canvas.width, H = g.canvas.height;
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const T = g.getTransform();
  const maskOf = (fn) => { const c = mk(), q = c.getContext('2d'); q.setTransform(T); fn(q); return c; };
  const k = size * .0037; g.save(); g.font = `800 ${size}px Unbounded`; const wE = g.measureText('edKid').width, wR = 140 * k + size * .06, x0 = cx - (wR + wE) / 2; g.restore();
  const big = maskOf(q => { q.textBaseline = 'alphabetic'; drawR(q, x0, cy - 100 * k, k, '#fff', 'rgba(0,0,0,0)'); q.font = `800 ${size}px Unbounded`; q.fillStyle = '#fff'; q.fillText('edKid', x0 + wR, cy); });
  const small = maskOf(q => { q.textBaseline = 'alphabetic'; q.font = `800 ${size * .34}px Unbounded`; q.fillStyle = '#fff'; q.fillText('El Chef', x0 + wR * .15, cy - size * .98); });
  // agujeros de los remaches del mango: perforan la madera
  const holes = maskOf(q => { q.fillStyle = '#fff'; for (const ry of [-86, -68]) { q.beginPath(); q.arc(x0 + 18 * k, cy - 100 * k + ry * k, 5 * k, 0, 7); q.fill(); } });
  big.getContext('2d').globalCompositeOperation = 'destination-out'; big.getContext('2d').drawImage(holes, 0, 0);
  const tint = (m, col) => { const c = mk(), q = c.getContext('2d'); q.drawImage(m, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = col; q.fillRect(0, 0, W, H); return c; };
  const dilate = (m, r) => { const c = mk(), q = c.getContext('2d'); for (let a = 0; a < 24; a++) q.drawImage(m, Math.cos(a / 24 * 6.283) * r, Math.sin(a / 24 * 6.283) * r); return c; };
  const piece = (m, col, ln, ySpan) => {
    const tube = dilate(m, ln * 2), ring = tint(tube, col);
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    if (glow) { g.shadowColor = col; for (const b of [60, 30, 12]) { g.shadowBlur = b; g.drawImage(ring, 0, 0); } g.shadowBlur = 0; }
    g.drawImage(ring, 0, 0); g.globalAlpha = .85; g.drawImage(tint(dilate(m, ln * 1.2), '#fff3ec'), 0, 0); g.globalAlpha = 1;   // núcleo brillante del tubo
    g.drawImage(tint(dilate(m, ln * .55), '#2a160b'), 0, 0);   // filo oscuro entre neón y madera
    const wood = woodPattern(g, W, H, ySpan[0], ySpan[1]), wq = wood.getContext('2d'); wq.globalCompositeOperation = 'destination-in'; wq.drawImage(m, 0, 0);
    g.drawImage(wood, 0, 0); g.restore();
  };
  const toPx = y => T.d * y + T.f;
  piece(big, red, line, [toPx(cy - size * .78), toPx(cy + size * .08)]);
  piece(small, accent, line * .6, [toPx(cy - size * 1.25), toPx(cy - size * .9)]);
}
