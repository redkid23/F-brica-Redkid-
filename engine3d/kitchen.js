// Cocina moderna 3D de RedKid + utensilios y comida
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

export const rnd = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
export const COUNTER_Y = 0.92;

export function canvasTex(w, h, draw, repeat, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); } return t;
}
export const softTex = canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });

// ---------- materiales ----------
const quartz = canvasTex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#eeedea'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(120,120,125,${0.05 + rnd(i) * .12})`; g.lineWidth = 1 + rnd(i + 3) * 4; g.filter = 'blur(1.5px)';
    g.beginPath(); let x = rnd(i + 9) * w, y = 0; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (rnd(i * 7 + k) - .4) * 260; y += h / 5; g.quadraticCurveTo(x - 80, y - 90, x, y); } g.stroke(); }
  g.filter = 'none';
}, [2, 1]);
const brushed = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#9aa0a8'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1400; i++) { g.fillStyle = `rgba(${rnd(i) > .5 ? 255 : 40},${rnd(i) > .5 ? 255 : 40},${rnd(i) > .5 ? 255 : 45},${0.015 + rnd(i + 1) * .03})`; g.fillRect(0, rnd(i + 2) * h, w, 1); } }, [3, 6]);
const slats = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#23262b'; g.fillRect(0, 0, w, h);
  for (let x = 0; x < w; x += 64) { const gr = g.createLinearGradient(x, 0, x + 64, 0); gr.addColorStop(0, '#2c3036'); gr.addColorStop(.5, '#272a30'); gr.addColorStop(1, '#1b1d21'); g.fillStyle = gr; g.fillRect(x + 4, 0, 56, h); } }, [4, 2]);
const tileWhite = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#2a2a2a'; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 8; r++) for (let x = (r % 2) * -64; x < w; x += 128) { const v = (rnd(r * 11 + x) - .5) * 8; g.fillStyle = `rgb(${236 + v},${236 + v},${232 + v})`; g.fillRect(x + 3, r * 64 + 3, 122, 58); } }, [6, 1.5]);
const quarry = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#3a2a24'; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) { const v = (rnd(r * 9 + c) - .5) * 22; g.fillStyle = `rgb(${128 + v},${58 + v * .6},${44 + v * .5})`; g.fillRect(c * 128 + 4, r * 128 + 4, 120, 120);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(0,0,0,${rnd(r + c + i) * .06})`; g.fillRect(c * 128 + 4 + rnd(i + r) * 116, r * 128 + 4 + rnd(i + c) * 116, 3, 3); } } }, [6, 6]);
const concrete = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#34373b'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd(i) > .5 ? 255 : 0},${rnd(i) > .5 ? 255 : 0},${rnd(i) > .5 ? 255 : 0},0.035)`; g.beginPath(); g.arc(rnd(i + 1) * w, rnd(i + 2) * h, 2 + rnd(i + 3) * 18, 0, 7); g.fill(); } }, [3, 3]);

export const M = {
  quartz: new THREE.MeshPhysicalMaterial({ map: quartz, roughness: .18, clearcoat: .6, clearcoatRoughness: .2 }),
  steel: new THREE.MeshStandardMaterial({ map: brushed, color: '#d9dde2', roughness: .32, metalness: 1 }),
  steelDark: new THREE.MeshStandardMaterial({ color: '#4a4f56', roughness: .35, metalness: .9 }),
  cabinet: new THREE.MeshStandardMaterial({ color: '#1d2024', roughness: .6 }),
  wall: new THREE.MeshStandardMaterial({ map: slats, roughness: .8 }),
  tile: new THREE.MeshStandardMaterial({ map: tileWhite, roughness: .25 }),
  floor: new THREE.MeshStandardMaterial({ map: quarry, roughness: .45 }),
  steelTop: new THREE.MeshStandardMaterial({ map: brushed, color: '#d6dade', roughness: .38, metalness: .85 }),
  iron: new THREE.MeshStandardMaterial({ color: '#202124', roughness: .42, metalness: .7 }),
  wood: new THREE.MeshStandardMaterial({ color: '#b98a5a', roughness: .62 }),
  black: new THREE.MeshStandardMaterial({ color: '#111214', roughness: .5 }),
  led: new THREE.MeshBasicMaterial({ color: '#ffd9a0' }),
  lampGlow: new THREE.MeshBasicMaterial({ color: '#ff8a3a' }),
  plate: new THREE.MeshPhysicalMaterial({ color: '#fbfaf7', roughness: .15, clearcoat: 1 }),
  green: new THREE.MeshStandardMaterial({ color: '#3d8b3d', roughness: .6 }),
  flame: new THREE.MeshBasicMaterial({ color: '#4f8cff', transparent: true, opacity: .85, blending: THREE.AdditiveBlending, depthWrite: false }),
};
export function add(geo, mat, x = 0, y = 0, z = 0, parent, shadow = true) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m; }

// ---------- la cocina ----------
export function buildKitchen(scene) {
  const K = {};
  add(new THREE.PlaneGeometry(12, 12).rotateX(-Math.PI / 2), M.floor, 0, 0, 0, scene);
  add(new THREE.PlaneGeometry(10, 5), M.wall, 0, 2.5, -1.7, scene);
  const tileFull = M.tile.clone(); tileFull.map = M.tile.map.clone(); tileFull.map.repeat.set(6, 3.6); tileFull.map.needsUpdate = true;
  add(new THREE.PlaneGeometry(10, 1.8), tileFull, 0, 1.82, -1.69, scene);            // azulejo blanco hasta arriba
  // mostrador / isla de trabajo
  add(new RoundedBoxGeometry(4.2, .86, .9, 3, .01), M.steel, 0, .43, 0, scene);
  add(new RoundedBoxGeometry(4.3, .045, 1.0, 3, .01), M.steelTop, 0, COUNTER_Y - .0225, 0, scene);
  add(new THREE.BoxGeometry(4.3, .06, .02), M.steelTop, 0, COUNTER_Y - .03, .5, scene);   // borde frontal marino
  for (let i = -3; i <= 3; i++) { add(new THREE.BoxGeometry(.006, .78, .006), M.black, i * .6, .43, .452, scene, false); add(new RoundedBoxGeometry(.3, .02, .03, 2, .009), M.steelDark, i * .6 + .3, .74, .47, scene); }
  add(new THREE.BoxGeometry(4.2, .03, .9), M.steelDark, 0, .12, 0, scene);   // entrepaño bajo
  // tira LED bajo la encimera
  add(new THREE.BoxGeometry(4.2, .01, .01), M.led, 0, .88, .49, scene, false);
  // encimera trasera con fogón y estantes
  add(new THREE.BoxGeometry(10, .9, .6), M.cabinet, 0, .45, -1.4, scene);
  add(new THREE.BoxGeometry(10, .04, .62), M.steel, 0, .92, -1.4, scene);
  for (const [x, y] of [[-2.2, 1.95], [2.1, 1.95], [-2.2, 2.45], [2.1, 2.45]]) {
    add(new THREE.BoxGeometry(1.6, .03, .3), M.steel, x, y, -1.55, scene);
    for (let k = 0; k < 5; k++) { const h = .12 + rnd(x * 3 + y + k) * .14; add(new THREE.CylinderGeometry(.045, .045, h, 20), new THREE.MeshPhysicalMaterial({ color: ['#c84b2f', '#e8c15a', '#6b8f3a', '#f2efe6', '#8a5a33'][k], roughness: .3, clearcoat: .5 }), x - .6 + k * .3, y + h / 2 + .015, -1.55, scene); }
  }
  // macetas de hierbas
  for (const x of [-.4, -.1]) { add(new THREE.CylinderGeometry(.07, .06, .12, 24), new THREE.MeshStandardMaterial({ color: '#d9d4c8', roughness: .8 }), x - 1.6, 1.0, -1.45, scene);
    for (let k = 0; k < 9; k++) add(new THREE.SphereGeometry(.035 + rnd(k + x * 9) * .02, 12, 10), M.green, x - 1.6 + (rnd(k) - .5) * .1, 1.09 + rnd(k + 3) * .06, -1.45 + (rnd(k + 5) - .5) * .1, scene); }
  // campana extractora de acero sobre el fogón
  { const hood = new THREE.Group(); hood.position.set(-1.05, 2.05, -.05); scene.add(hood);
    add(new THREE.BoxGeometry(.9, .32, .8), M.steel, 0, .16, 0, hood); add(new THREE.BoxGeometry(.25, 1.2, .25), M.steel, 0, .9, -.2, hood);
    add(new THREE.BoxGeometry(.86, .02, .76), M.steelDark, 0, -.005, 0, hood); for (let i = 0; i < 6; i++) add(new THREE.BoxGeometry(.8, .006, .02), M.black, 0, -.016, -.3 + i * .12, hood, false); }
  // riel de utensilios colgados (izquierda)
  { const rx = -2.3, ry = 1.62, rz = -1.64; add(new THREE.CylinderGeometry(.008, .008, 1.3, 10).rotateZ(Math.PI / 2), M.steel, rx, ry, rz, scene);
    for (let i = 0; i < 7; i++) { const x = rx - .55 + i * .18, kind = i % 3; add(new THREE.TorusGeometry(.012, .003, 6, 12), M.steel, x, ry - .012, rz, scene, false);
      add(new THREE.CylinderGeometry(.005, .005, .3, 8), M.steel, x, ry - .17, rz + .01, scene);
      if (kind === 0) add(new THREE.SphereGeometry(.045, 20, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), M.steel, x, ry - .33, rz + .03, scene);
      else if (kind === 1) add(new RoundedBoxGeometry(.07, .1, .006, 2, .003), M.black, x, ry - .36, rz + .015, scene);
      else { const w = new THREE.Group(); w.position.set(x, ry - .4, rz + .02); scene.add(w); for (let k = 0; k < 4; k++) { const l = add(new THREE.TorusGeometry(.04, .002, 6, 24, Math.PI), M.steel, 0, 0, 0, w, false); l.rotation.set(0, k * Math.PI / 4, Math.PI); l.scale.set(.6, 1.4, 1); } } } }
  // ollas en la encimera trasera
  for (const [x, r, h] of [[-1.8, .16, .3], [-1.4, .12, .22], [1.6, .14, .26]]) { add(new THREE.CylinderGeometry(r, r, h, 32, 1, true), M.steel, x, .94 + h / 2, -1.42, scene); add(new THREE.CylinderGeometry(r + .005, r + .005, .012, 32), M.steelDark, x, .94 + h + .006, -1.42, scene);
    add(new THREE.SphereGeometry(.02, 12, 8), M.black, x, .94 + h + .025, -1.42, scene); }
  // contenedores con mise en place (salsas, cebolla, cilantro)
  for (let i = 0; i < 4; i++) { const x = 1.0 + i * .14; add(new THREE.CylinderGeometry(.055, .05, .14, 20), new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .15, transparent: true, opacity: .35 }), x, 1.0, -1.45, scene, false);
    add(new THREE.CylinderGeometry(.05, .046, .1, 20), new THREE.MeshStandardMaterial({ color: ['#b3261a', '#3f8f2f', '#f2efe4', '#e8a33a'][i], roughness: .4 }), x, .985, -1.45, scene); }
  // pila de platos junto al pase
  for (let i = 0; i < 8; i++) add(new THREE.CylinderGeometry(.13, .1, .016, 40), M.plate, 1.75, .95 + i * .017, -1.4, scene);
  // TROMPO de pastor girando junto a su quemador vertical (detalle único de taquería)
  K.trompo = new THREE.Group(); K.trompo.position.set(.45, .94, -1.38); scene.add(K.trompo);
  add(new RoundedBoxGeometry(.4, .62, .06, 3, .02), M.steelDark, 0, .4, -.2, K.trompo);
  K.trompoGlow = add(new THREE.PlaneGeometry(.3, .45), new THREE.MeshBasicMaterial({ color: '#ff6a1a', toneMapped: false }), 0, .4, -.165, K.trompo, false);
  K.trompoLight = new THREE.PointLight('#ff7a2a', 1.4, 1.4); K.trompoLight.position.set(.45, 1.35, -1.25); scene.add(K.trompoLight);
  add(new THREE.CylinderGeometry(.006, .006, .8, 8), M.steel, 0, .42, 0, K.trompo);
  add(new THREE.CylinderGeometry(.09, .09, .015, 24), M.steel, 0, .06, 0, K.trompo);
  { const prof = []; for (let i = 0; i <= 24; i++) { const u = i / 24; prof.push(new THREE.Vector2(.07 + Math.sin(u * Math.PI) * .03 + (1 - u) * .04 + (i % 2) * .004, .07 + u * .52)); } prof.push(new THREE.Vector2(0, .6));
    K.meatCone = add(new THREE.LatheGeometry(prof, 40), new THREE.MeshPhysicalMaterial({ roughness: .4, clearcoat: .6, map: canvasTex(256, 512, g => { g.fillStyle = '#9b2c12'; g.fillRect(0, 0, 256, 512);
      for (let y = 0; y < 512; y += 9) { g.fillStyle = `rgba(${rnd(y) > .5 ? 60 : 200},${rnd(y) > .5 ? 20 : 70},10,.35)`; g.fillRect(0, y, 256, 4); }
      for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(40,10,0,${rnd(i) * .5})`; g.fillRect(rnd(i + 1) * 256, rnd(i + 2) * 512, 6, 2); } }) }), 0, 0, 0, K.trompo); }
  add(new THREE.CylinderGeometry(.045, .055, .09, 24), new THREE.MeshPhysicalMaterial({ color: '#f3c440', roughness: .3, clearcoat: .7 }), 0, .66, 0, K.trompo);
  for (let i = 0; i < 6; i++) { const l = add(new THREE.ConeGeometry(.012, .09, 6), M.green, Math.cos(i) * .02, .74, Math.sin(i) * .02, K.trompo); l.rotation.set(Math.cos(i) * .5, 0, Math.sin(i) * .5); }
  // lámparas colgantes
  for (const x of [-1.2, 0, 1.2]) { add(new THREE.CylinderGeometry(.004, .004, 1.2, 6), M.black, x, 2.95, -.1, scene, false); const sh = add(new THREE.ConeGeometry(.17, .16, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#111', roughness: .4, side: THREE.DoubleSide }), x, 2.3, -.1, scene, false);
    add(new THREE.SphereGeometry(.05, 16, 12), M.led, x, 2.24, -.1, scene, false); }

  // fogón de gas a la izquierda, sobre la isla
  K.burnerPos = new THREE.Vector3(-1.05, COUNTER_Y, .05);
  add(new RoundedBoxGeometry(.6, .03, .6, 2, .01), M.steelDark, K.burnerPos.x, COUNTER_Y + .015, K.burnerPos.z, scene);
  add(new THREE.CylinderGeometry(.08, .09, .025, 32), M.black, K.burnerPos.x, COUNTER_Y + .04, K.burnerPos.z, scene);
  for (let i = 0; i < 4; i++) { const b = add(new THREE.BoxGeometry(.5, .018, .022), M.iron, K.burnerPos.x, COUNTER_Y + .06, K.burnerPos.z, scene); b.rotation.y = i * Math.PI / 4; }
  K.flames = [];
  for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; K.flames.push(add(new THREE.ConeGeometry(.01, .028, 8), M.flame, K.burnerPos.x + Math.cos(a) * .085, COUNTER_Y + .056, K.burnerPos.z + Math.sin(a) * .085, scene, false)); }
  K.fireLight = new THREE.PointLight('#ff8a3c', .5, 1.2); K.fireLight.position.set(K.burnerPos.x, COUNTER_Y + .12, K.burnerPos.z); scene.add(K.fireLight);

  // EL PASE: estante de acero con lámparas de calor, riel de comandas, impresora y campana
  const passX = .85, passZ = -.28, passY = 1.42;
  K.pass = { x: passX, y: passY, z: passZ };
  add(new THREE.BoxGeometry(1.4, .03, .34), M.steel, passX, passY, passZ, scene);
  for (const dx of [-.6, .6]) add(new THREE.CylinderGeometry(.006, .006, 1.6, 8), M.steel, passX + dx, passY + .8, passZ, scene, false);   // colgado del techo
  for (const dx of [-.4, 0, .4]) { add(new RoundedBoxGeometry(.3, .07, .14, 2, .02), M.steelDark, passX + dx, passY + .5, passZ, scene); add(new THREE.BoxGeometry(.26, .01, .1), M.lampGlow, passX + dx, passY + .462, passZ, scene, false);
    add(new THREE.CylinderGeometry(.004, .004, .45, 6), M.black, passX + dx, passY + .76, passZ, scene, false); }
  K.heat = new THREE.SpotLight('#ff9a4a', 4, 1.4, .9, .6); K.heat.position.set(passX, passY + .45, passZ); K.heat.target.position.set(passX, COUNTER_Y, passZ + .1); scene.add(K.heat, K.heat.target);
  // riel de comandas en el borde del pase
  K.railY = passY - .02; K.railZ = passZ + .175;
  add(new THREE.BoxGeometry(1.36, .02, .02), M.steel, passX, K.railY, K.railZ, scene);
  // impresora térmica de comandas
  K.printer = new THREE.Group(); K.printer.position.set(passX - .42, passY + .015, passZ + .02); scene.add(K.printer);
  add(new RoundedBoxGeometry(.2, .14, .2, 3, .03), M.black, 0, .07, 0, K.printer);
  add(new THREE.BoxGeometry(.12, .006, .01), new THREE.MeshBasicMaterial({ color: '#000' }), 0, .13, .1, K.printer, false);
  add(new THREE.CircleGeometry(.008, 12), new THREE.MeshBasicMaterial({ color: '#3cff7a' }), .075, .11, .101, K.printer, false);
  K.slot = new THREE.Vector3(K.printer.position.x, K.printer.position.y + .13, K.printer.position.z + .1);
  // campana de servicio (sobre el pase)
  K.bell = new THREE.Group(); K.bell.position.set(passX - .23, passY + .015, passZ + .06); scene.add(K.bell);
  add(new THREE.CylinderGeometry(.05, .055, .012, 32), M.black, 0, .006, 0, K.bell);
  add(new THREE.SphereGeometry(.045, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.steel, 0, .012, 0, K.bell);
  K.bellButton = add(new THREE.CylinderGeometry(.007, .007, .03, 12), M.steel, 0, .065, 0, K.bell);
  // pincho de comandas terminadas (sobre el pase)
  add(new THREE.CylinderGeometry(.03, .03, .01, 24), M.black, passX + .17, passY + .02, passZ + .04, scene); add(new THREE.CylinderGeometry(.0018, .0028, .13, 8), M.steel, passX + .17, passY + .085, passZ + .04, scene);
  K.spike = new THREE.Vector3(passX + .17, passY + .14, passZ + .04);
  return K;
}

// ---------- el ticket de la orden ----------
export function ticketTexture(o) {
  return canvasTex(512, 900, (g, w, h) => {
    g.fillStyle = '#fbfaf5'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1b1b1b'; g.textAlign = 'center';
    g.font = '800 46px Unbounded'; g.fillText('RedKid', w / 2, 80);
    g.font = '600 26px "IBM Plex Mono"'; g.fillText('· COCINA ·', w / 2, 118);
    g.textAlign = 'left'; g.font = '600 30px "IBM Plex Mono"';
    const line = y => { g.fillText('- - - - - - - - - - - - - -', 28, y); };
    line(165); g.fillText(`ORDEN #${o.num}`, 30, 215); g.textAlign = 'right'; g.fillText(`MESA ${o.mesa}`, w - 30, 215); g.textAlign = 'left';
    g.fillText(o.hora, 30, 258); line(300);
    let y = 360; g.font = '600 40px "IBM Plex Mono"';
    for (const it of o.items) { g.fillText(it, 30, y); y += 52; }
    g.font = '600 28px "IBM Plex Mono"'; for (const n of o.notas) { g.fillText('  > ' + n, 30, y); y += 42; }
    line(y + 10);
    g.textAlign = 'center'; g.font = '600 26px "IBM Plex Mono"'; g.fillText('¡OÍDO COCINA!', w / 2, y + 70);
    // código de barras
    for (let i = 0; i < 60; i++) if (rnd(i + o.num) > .45) g.fillRect(70 + i * 6.2, y + 110, 3 + (rnd(i) > .7 ? 2 : 0), 60);
  });
}
export function makeTicket(tex) {
  const geo = new THREE.PlaneGeometry(.11, .19); geo.translate(0, -.095, 0); // pivote arriba
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: .9, side: THREE.DoubleSide })); m.castShadow = true; return m;
}

// ---------- comida y utensilios ----------
export function organicSlab(w, h, d, seed) {
  const g = new RoundedBoxGeometry(w, h, d, 4, Math.min(h, d) * .45); const p = g.attributes.position; const col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const n = (Math.sin(x * 70 + seed) * Math.cos(z * 60 + seed * 2) + Math.sin(x * 23 - z * 31 + seed)) * .0035;
    p.setXYZ(i, x * (1 + Math.sin(z * 30 + seed) * .06), y + n * 2, z + n);
    const edge = Math.min(1, (Math.abs(x) / (w / 2)) ** 5 + (Math.abs(z) / (d / 2)) ** 5); const c = 1 - edge * .6 - rnd(i + seed) * .18; col.set([c, c * .95, c * .9], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
export const meatMat = () => new THREE.MeshPhysicalMaterial({ color: '#f0a090', roughness: .42, clearcoat: .45, clearcoatRoughness: .45, vertexColors: true });
export function pan(parent) {
  const g = new THREE.Group(); parent.add(g);
  const prof = [[0, 0], [.16, 0], [.175, .006], [.185, .048], [.19, .054], [.181, .054], [.171, .012], [.158, .008], [0, .008]].map(([x, y]) => new THREE.Vector2(x, y));
  add(new THREE.LatheGeometry(prof, 64), M.iron, 0, 0, 0, g);
  const h = add(new RoundedBoxGeometry(.25, .025, .04, 4, .012), M.iron, .31, .048, 0, g); h.rotation.z = .12; return g;
}
export function board(parent) { const g = new THREE.Group(); parent.add(g); add(new RoundedBoxGeometry(.48, .03, .32, 4, .012), M.wood, 0, .015, 0, g); return g; }
export function knife(parent) {
  const g = new THREE.Group(); parent.add(g);
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(.2, 0); s.quadraticCurveTo(.2, .045, .0, .05); s.lineTo(0, 0);
  add(new THREE.ExtrudeGeometry(s, { depth: .002, bevelEnabled: false }), M.steel, 0, 0, 0, g);
  add(new RoundedBoxGeometry(.11, .026, .02, 3, .009), M.black, -.06, .035, .001, g); return g;
}
export function bowl(parent, inner) {
  const g = new THREE.Group(); parent.add(g);
  const prof = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI / 2; prof.push(new THREE.Vector2(Math.sin(a) * .11 + .001, .1 - Math.cos(a) * .1)); }
  for (let i = 16; i >= 0; i--) { const a = i / 16 * Math.PI / 2; prof.push(new THREE.Vector2(Math.sin(a) * .104 + .001, .1 - Math.cos(a) * .094)); }
  add(new THREE.LatheGeometry(prof, 48), new THREE.MeshPhysicalMaterial({ color: '#f4f1ea', roughness: .2, clearcoat: 1, side: THREE.DoubleSide }), 0, 0, 0, g);
  const fill = add(new THREE.CircleGeometry(.1, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: inner || '#a82d18', roughness: .45 }), 0, .075, 0, g);
  return { g, fill };
}
export function plate(parent) { const g = new THREE.Group(); parent.add(g);
  const prof = [[0, 0], [.1, 0], [.11, .004], [.15, .016], [.16, .02], [.155, .022], [.1, .01], [0, .009]].map(([x, y]) => new THREE.Vector2(x, y));
  add(new THREE.LatheGeometry(prof, 64), M.plate, 0, 0, 0, g); return g; }
export function tortilla(parent) { const g = new THREE.Mesh(new THREE.CylinderGeometry(.065, .065, .004, 40), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c) => { c.fillStyle = '#efd9a0'; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(150,90,30,${.1 + rnd(i) * .3})`; c.beginPath(); c.arc(rnd(i + 1) * 256, rnd(i + 2) * 256, 2 + rnd(i + 3) * 7, 0, 7); c.fill(); } }), roughness: .7 }));
  g.castShadow = g.receiveShadow = true; parent.add(g); return g; }
export function pineSlice(parent) { const g = new THREE.Group(); parent.add(g);
  const mat = new THREE.MeshPhysicalMaterial({ color: '#f3c440', roughness: .3, clearcoat: .6 }); add(new THREE.CylinderGeometry(.045, .045, .012, 40), mat, 0, 0, 0, g);
  const r = add(new THREE.TorusGeometry(.045, .005, 8, 40), new THREE.MeshStandardMaterial({ color: '#a8741c', roughness: .6 }), 0, 0, 0, g); r.rotation.x = Math.PI / 2;
  add(new THREE.CylinderGeometry(.012, .012, .013, 16), new THREE.MeshStandardMaterial({ color: '#e8d48a', roughness: .5 }), 0, 0, 0, g); g.userData.mat = mat; return g; }
export function chile(parent, seed) { const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push(new THREE.Vector2(Math.sin(u * Math.PI) * .016 * (1 - u * .5) + .001, u * .11)); }
  const m = add(new THREE.LatheGeometry(pts, 16), new THREE.MeshPhysicalMaterial({ color: '#6e1410', roughness: .35, clearcoat: .7 }), 0, 0, 0, parent); m.scale.set(1, 1, .6); m.rotation.z = Math.PI / 2 + (rnd(seed) - .5); return m; }
export function bits(parent, n, color, size, spread, seed) { const g = new THREE.Group(); parent.add(g); const mat = new THREE.MeshStandardMaterial({ color, roughness: .5 });
  for (let i = 0; i < n; i++) { const m = add(new THREE.BoxGeometry(size, size * .7, size), mat, (rnd(i + seed) - .5) * spread, 0, (rnd(i + seed + 50) - .5) * spread, g, false); m.rotation.set(rnd(i) * 3, rnd(i + 1) * 3, 0); } return g; }

// ---------- comida más real ----------
// textura de carne de cerdo con vetas de grasa y fibras
export const meatTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#e8c4b8'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(${150 + rnd(i) * 60},${70 + rnd(i + 1) * 40},${60 + rnd(i + 2) * 30},${.06 + rnd(i + 3) * .1})`; g.fillRect(rnd(i + 4) * w, rnd(i + 5) * h, 30 + rnd(i + 6) * 80, 1 + rnd(i + 7) * 2); }
  g.lineCap = 'round';
  for (let i = 0; i < 9; i++) { g.strokeStyle = `rgba(255,248,240,${.45 + rnd(i) * .35})`; g.lineWidth = 3 + rnd(i + 2) * 10; g.beginPath(); let x = rnd(i + 3) * w, y = rnd(i + 4) * h; g.moveTo(x, y);
    for (let k = 0; k < 4; k++) { x += (rnd(i * 5 + k) - .5) * 200; y += (rnd(i * 7 + k) - .5) * 200; g.lineTo(x, y); } g.stroke(); }
});
export const bumpTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2500; i++) { const v = 90 + rnd(i) * 90; g.fillStyle = `rgb(${v},${v},${v})`; g.beginPath(); g.arc(rnd(i + 1) * w, rnd(i + 2) * h, 1 + rnd(i + 3) * 3, 0, 7); g.fill(); } }, null, false);
export const meatMatReal = () => new THREE.MeshPhysicalMaterial({ map: meatTex, bumpMap: bumpTex, bumpScale: 1.2, color: '#ffffff', roughness: .38, clearcoat: .55, clearcoatRoughness: .35, vertexColors: true });
// trozos irregulares de carne (no cubos)
export function chunks(parent, n, color, size, spread, seed, opts = {}) {
  const g = new THREE.Group(); parent.add(g);
  const mat = new THREE.MeshPhysicalMaterial({ color, roughness: opts.rough ?? .5, clearcoat: opts.coat ?? .35, clearcoatRoughness: .5, transparent: !!opts.alpha, opacity: opts.alpha || 1 });
  for (let i = 0; i < n; i++) {
    let geo = new THREE.IcosahedronGeometry(size * (.6 + rnd(i + seed) * .6), 2); geo.deleteAttribute('normal'); geo.deleteAttribute('uv'); geo = mergeVertices(geo); const p = geo.attributes.position;
    for (let k = 0; k < p.count; k++) { const f = 1 + (rnd(k * 3.7 + i + seed) - .5) * .5; p.setXYZ(k, p.getX(k) * f * (opts.flat ? 1.3 : 1), p.getY(k) * f * (opts.flat ? .55 : .8), p.getZ(k) * f); }
    geo.computeVertexNormals();
    const m = add(geo, mat, (rnd(i + seed) - .5) * spread, 0, (rnd(i + seed + 50) - .5) * spread, g, false); m.rotation.set(rnd(i) * 3, rnd(i + 1) * 3, rnd(i + 2) * 3);
  }
  g.userData.mat = mat; return g;
}
// hojitas de cilantro
const leafShape = (() => { const s = new THREE.Shape(); s.moveTo(0, 0); s.bezierCurveTo(.006, .002, .009, .008, .006, .012); s.bezierCurveTo(.004, .014, .002, .013, 0, .015); s.bezierCurveTo(-.002, .013, -.004, .014, -.006, .012); s.bezierCurveTo(-.009, .008, -.006, .002, 0, 0); return s; })();
export function cilantro(parent, n, spread, seed) { const g = new THREE.Group(); parent.add(g); const mat = new THREE.MeshStandardMaterial({ color: '#3f8f2f', roughness: .45, side: THREE.DoubleSide });
  for (let i = 0; i < n; i++) { const m = add(new THREE.ShapeGeometry(leafShape), mat, (rnd(i + seed) - .5) * spread, .002 + rnd(i) * .004, (rnd(i + seed + 9) - .5) * spread, g, false); m.rotation.set(-Math.PI / 2 + (rnd(i + 3) - .5) * .8, rnd(i + 4) * 6, 0); m.scale.setScalar(.8 + rnd(i + 5) * .6); }
  return g; }
// gajo de limón
export function limeWedge(parent) { const g = new THREE.Group(); parent.add(g);
  add(new THREE.SphereGeometry(.026, 24, 12, 0, Math.PI * .5, 0, Math.PI * .5), new THREE.MeshPhysicalMaterial({ color: '#4f9a2a', roughness: .35, clearcoat: .8 }), 0, 0, 0, g);
  const pulp = new THREE.MeshPhysicalMaterial({ color: '#cde27a', roughness: .2, clearcoat: 1, side: THREE.DoubleSide });
  const f1 = add(new THREE.CircleGeometry(.025, 16, 0, Math.PI * .5), pulp, 0, 0, 0, g); f1.rotation.x = 0;
  const f2 = add(new THREE.CircleGeometry(.025, 16, 0, Math.PI * .5), pulp, 0, 0, 0, g); f2.rotation.y = -Math.PI / 2;
  g.rotation.set(0, 0, 0); return g; }
// tortilla de maíz con manchas de comal y un poco curva
export function tortillaReal(parent) {
  const geo = new THREE.CylinderGeometry(.068, .068, .003, 48, 1); const p = geo.attributes.position;
  for (let k = 0; k < p.count; k++) { const x = p.getX(k), z = p.getZ(k); p.setY(k, p.getY(k) + (x * x + z * z) * 1.6 + Math.sin(x * 90) * .0008); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ bumpMap: bumpTex, bumpScale: 1.5, roughness: .75, map: canvasTex(256, 256, (c) => { c.fillStyle = '#ecd59a'; c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(${110 + rnd(i) * 50},${60 + rnd(i) * 30},20,${.12 + rnd(i) * .35})`; c.beginPath(); c.ellipse(rnd(i + 1) * 256, rnd(i + 2) * 256, 2 + rnd(i + 3) * 9, 2 + rnd(i + 4) * 6, rnd(i) * 3, 0, 7); c.fill(); } }) }));
  m.castShadow = m.receiveShadow = true; parent.add(m); return m; }
// cubo de basura (para la "regla de los 5 segundos")
export function trashBin(parent) { const g = new THREE.Group(); parent.add(g);
  add(new THREE.CylinderGeometry(.17, .14, .5, 32, 1, true), M.steel, 0, .25, 0, g); add(new THREE.CircleGeometry(.14, 32).rotateX(-Math.PI / 2), M.black, 0, .01, 0, g);
  add(new THREE.TorusGeometry(.17, .008, 8, 32).rotateX(Math.PI / 2), M.steelDark, 0, .5, 0, g); return g; }
