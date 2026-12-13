// RedKid engine: base, helpers, background, header, checklist

const W = 1080, H = 1920;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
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
  ctx.fillStyle = C.cream; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(60,40,20,0.07)';
  for (let y = 24; y < H; y += 48) for (let x = 24; x < W; x += 48) { ctx.beginPath(); ctx.arc(x, y, 2.2, 0, 7); ctx.fill(); }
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

function checklist(lt, label, items) {
  const x = 50, y = 1330, w = 545, rowH = 100;
  const h = 78 + items.length * rowH;
  const a = easeOut(prog(lt, .3, .7));
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(0, (1 - a) * 60);
  ctx.shadowColor = 'rgba(60,30,10,0.18)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 12;
  rr(x, y, w, h, 28); fs('#fff');
  ctx.shadowColor = 'transparent';
  ctx.textAlign = 'left'; ctx.font = '28px "JetBrains Mono"'; ctx.fillStyle = C.gray; ctx.fillText(label, x + 30, y + 50);
  items.forEach(([es, en, at], i) => {
    const yy = y + 78 + i * rowH;
    withAlpha(easeOut(prog(lt, at - .5, at - .2)), () => {
      const done = prog(lt, at, at + .25);
      rr(x + 28, yy + 6, 50, 50, 12);
      if (done > 0) { fs(C.red); ctx.beginPath(); const p = easeOut(done);
        ctx.moveTo(x + 40, yy + 31); ctx.lineTo(x + 50, yy + 42);
        ctx.lineTo(lerp(x + 50, x + 67, p), lerp(yy + 42, yy + 20, p));
        ctx.strokeStyle = '#fff'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
        if (done < 1) { withAlpha(1 - done, () => { circ(x + 53, yy + 31, 30 + 30 * done); fs(null, C.red, 4); }); }
      } else fs('#fff', '#CFC6BC', 5);
      ctx.fillStyle = C.ink; let fz = 46; ctx.font = `${fz}px Anton`; const mw = ctx.measureText(es).width; if (mw > w - 135) fz *= (w - 135) / mw; ctx.font = `${fz}px Anton`; ctx.fillText(es, x + 98, yy + 44);
      ctx.fillStyle = C.gray; ctx.font = '500 27px Inter'; ctx.fillText(en, x + 99, yy + 82);
    });
  });
  ctx.restore();
}
