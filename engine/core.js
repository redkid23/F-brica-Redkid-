// RedKid engine: base, helpers, background, header, checklist

const W = 1080, H = 1920;
const cv = document.getElementById('c');
let ctx = cv.getContext('2d'); const MAIN_CTX = ctx;
const C = { cream:'#FBF3E8', ink:'#1D1D1F', red:'#E0312B', redD:'#B3221D', gray:'#8C8178',
  white:'#FFFFFF', skin:'#F2C28F', skinD:'#E2A06E', mous:'#3A2418', gold:'#D98A3A', raw:'#F4B3A6',
  pasta:'#F3D27A', pastaD:'#C9A24A', wood:'#C98B4F', woodD:'#9C6532' };
let SCENES = [];
window.ready = false;


// ---- helpers ----
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, p) => a + (b - a) * p;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const easeOut = p => 1 - Math.pow(1 - p, 3);
const easeInOut = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
const easeBack = p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
const rnd = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
function hex(c) { return [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)]; }
function mix(a, b, p) { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(p)))).join(',')})`; }
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function ell(x, y, rx, ry, rot = 0) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), rot, 0, Math.PI * 2); }
function circ(x, y, r) { ell(x, y, r, r); }
function fs(fill, stroke, lw = 8) { if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); } }
function pop(lt, at, d = .4) { return easeBack(prog(lt, at, at + d)); }
function withAlpha(a, fn) { ctx.save(); ctx.globalAlpha *= clamp(a); fn(); ctx.restore(); }
function scaledAt(x, y, s, fn) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y); fn(); ctx.restore(); }

// ---- background & header ----
function background(t) {
  if (typeof LOOK !== 'undefined' && LOOK.on) lookBackground();
  else {
    ctx.fillStyle = C.cream; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(60,40,20,0.07)';
    for (let y = 24; y < H; y += 48) for (let x = 24; x < W; x += 48) { ctx.beginPath(); ctx.arc(x, y, 2.2, 0, 7); ctx.fill(); }
  }
  // brand pill
  ctx.font = '40px "Lilita One"';
  const w = ctx.measureText('RedKid').width;
  rr(60, 70, w + 56, 64, 32); fs(C.red);
  ctx.fillStyle = '#fff'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  ctx.fillText('RedKid', 88, 117);
}

function header(lt, o) {
  ctx.textBaseline = 'alphabetic';
  const center = !!o.center;
  const X = center ? W / 2 : 60;
  ctx.textAlign = center ? 'center' : 'left';
  withAlpha(easeOut(prog(lt, 0, .3)), () => {
    ctx.font = '32px "JetBrains Mono"'; ctx.fillStyle = C.gray; ctx.fillText(o.tag, X, 205);
  });
  const full = o.a + ' ' + o.b;
  let size = 150; ctx.font = `${size}px Anton`;
  const maxW = o.step ? 790 : 960;
  const fw = ctx.measureText(full).width; if (fw > maxW) size *= maxW / fw;
  ctx.font = `${size}px Anton`;
  const wa = ctx.measureText(o.a + ' ').width, wt = ctx.measureText(full).width;
  const sc = pop(lt, .05, .45);
  ctx.save();
  const ox = center ? W / 2 : 60; ctx.translate(ox, 345); ctx.scale(sc, sc);
  ctx.textAlign = 'left';
  const sx = center ? -wt / 2 : 0;
  ctx.fillStyle = C.ink; ctx.fillText(o.a + ' ', sx, 0);
  ctx.fillStyle = C.red; ctx.fillText(o.b, sx + wa, 0);
  ctx.restore();
  withAlpha(easeOut(prog(lt, .25, .55)), () => {
    ctx.textAlign = center ? 'center' : 'left';
    ctx.font = '600 46px Inter'; ctx.fillStyle = C.gray; ctx.fillText(o.en, center ? W / 2 : 64, 415);
  });
  if (o.step) {
    const s = pop(lt, .2, .4);
    scaledAt(960, 285, s, () => {
      rr(900, 225, 120, 120, 22); fs(C.ink);
      ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = '88px Anton'; ctx.fillText(o.step, 960, 318);
      ctx.font = '600 26px Inter'; ctx.fillStyle = C.ink; ctx.fillText(`de ${o.total} · of ${o.total}`, 960, 382);
    });
  }
}

// Lista de pasos con estilo "COMANDA" de cocina (sello de RedKid: viene de una cocina real)
function checklist(lt, label, items) {
  const x = 50, y = 1320, w = 545, rowH = 100;
  const h = 112 + items.length * rowH;
  const a = easeOut(prog(lt, .3, .7));
  const n = (label.match(/\d+/) || ['1'])[0];
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x + w / 2, y); ctx.rotate(-0.025 + (1 - a) * -0.12); ctx.translate(-(x + w / 2), -y + (1 - a) * 80);
  // papel con borde de corte en zigzag abajo
  const paper = () => { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + w, y); ctx.lineTo(x + w, y + h);
    for (let k = 0, zz = 22; k <= w / zz; k++) ctx.lineTo(x + w - k * zz, y + h + (k % 2 ? 14 : 0)); ctx.lineTo(x, y); ctx.closePath(); };
  ctx.shadowColor = 'rgba(60,30,10,0.22)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12; paper(); fs('#FFFDF5'); ctx.shadowColor = 'transparent';
  paper(); fs(null, 'rgba(29,29,31,0.25)', 3);
  // imán rojo que sujeta la comanda
  circ(x + w / 2, y + 4, 26); fs(C.red, C.ink, 6); ctx.font = '22px "Lilita One"'; ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.fillText('RK', x + w / 2, y + 12);
  ctx.textAlign = 'left'; ctx.fillStyle = C.ink; ctx.font = '700 30px "JetBrains Mono"'; ctx.fillText(`COMANDA #${n.padStart(2, '0')}`, x + 26, y + 66);
  ctx.textAlign = 'right'; ctx.font = '24px "JetBrains Mono"'; ctx.fillStyle = C.gray; ctx.fillText(`MESA RK · ${label.replace(/^PASO\s*\d+\s*·\s*/, '')}`, x + w - 26, y + 66);
  ctx.setLineDash([10, 8]); ctx.beginPath(); ctx.moveTo(x + 20, y + 88); ctx.lineTo(x + w - 20, y + 88); ctx.strokeStyle = 'rgba(29,29,31,0.35)'; ctx.lineWidth = 3; ctx.stroke(); ctx.setLineDash([]);
  ctx.textAlign = 'left';
  items.forEach(([es, en, at], i) => {
    const yy = y + 104 + i * rowH;
    withAlpha(easeOut(prog(lt, at - .5, at - .2)), () => {
      const done = prog(lt, at, at + .3);
      ctx.fillStyle = C.gray; ctx.font = '700 30px "JetBrains Mono"'; ctx.fillText(`${i + 1}x`, x + 26, yy + 40);
      ctx.fillStyle = C.ink; let fz = 46; ctx.font = `${fz}px Anton`; let mw = ctx.measureText(es).width; if (mw > w - 165) fz *= (w - 165) / mw; ctx.font = `${fz}px Anton`; mw = ctx.measureText(es).width;
      ctx.fillText(es, x + 84, yy + 42);
      ctx.fillStyle = C.gray; ctx.font = '500 27px Inter'; ctx.fillText(en, x + 85, yy + 80);
      if (done > 0) { const p = easeOut(done);
        // tachado a boli rojo + visto, como en el pase de cocina
        ctx.beginPath(); ctx.moveTo(x + 78, yy + 26); ctx.lineTo(x + 78 + (mw + 14) * p, yy + 22 + Math.sin(p * 9) * 2);
        ctx.strokeStyle = 'rgba(224,49,43,0.7)'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.stroke();
        const q = prog(done, .5, 1); if (q > 0) { ctx.beginPath(); ctx.moveTo(x + w - 62, yy + 22); ctx.lineTo(x + w - 50, yy + 36); ctx.lineTo(lerp(x + w - 50, x + w - 26, q), lerp(yy + 36, yy + 4, q)); ctx.lineWidth = 8; ctx.stroke(); }
      }
    });
  });
  ctx.restore();
}
