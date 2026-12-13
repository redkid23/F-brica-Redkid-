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
