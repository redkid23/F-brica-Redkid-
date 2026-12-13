// RedKid — chef joven: pecas, ojos grandes, guantes negros. La ropa cambia según el país de la receta (paises.js).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { add, canvasTex, rnd } from './kitchen.js';

export const skin = new THREE.MeshPhysicalMaterial({ color: '#d99a74', roughness: .55, sheen: .4, sheenColor: new THREE.Color('#ffcfb0') });
const twill = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) { const v = 110 + ((x + y) % 8 < 4 ? 40 : 0) + rnd(x * 7 + y) * 30; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, y, 2, 2); } }, [8, 8], false);
const jacket = new THREE.MeshStandardMaterial({ color: '#16171a', roughness: .85, bumpMap: twill, bumpScale: .6 });
const red = new THREE.MeshStandardMaterial({ color: '#e0312b', roughness: .55 });
const gloveM = new THREE.MeshPhysicalMaterial({ color: '#17181b', roughness: .32, clearcoat: .8, clearcoatRoughness: .22, sheen: .3, sheenColor: new THREE.Color('#444a55') });
const hairM = new THREE.MeshStandardMaterial({ color: '#2a1a12', roughness: .7 });
const white = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .1, clearcoat: 1 });
const iris = new THREE.MeshPhysicalMaterial({ color: '#4a2a14', roughness: .1, clearcoat: 1 });
const dark = new THREE.MeshBasicMaterial({ color: '#160807' });
const freck = new THREE.MeshBasicMaterial({ color: '#9c5a3c' });
const _v = new THREE.Vector3(), _u = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);

// ---- mano con dedos (guante) ----
function makeHand(side, glove = gloveM) {
  const h = new THREE.Group();                      // +Z = hacia donde apuntan los dedos, palma hacia -Y
  // palma orgánica (esfera aplanada) + nudillos + puño del guante sobre la muñeca
  add(new THREE.SphereGeometry(.046, 32, 20), glove, 0, 0, .024, h).scale.set(.95, .36, 1.05);
  add(new THREE.CapsuleGeometry(.011, .058, 4, 12).rotateZ(Math.PI / 2), glove, 0, .004, .058, h);
  const cuffG = add(new THREE.CylinderGeometry(.036, .04, .055, 24, 1, true).rotateX(Math.PI / 2), glove, 0, 0, -.03, h); cuffG.scale.set(1, .72, 1);
  add(new THREE.TorusGeometry(.039, .0025, 6, 24), glove, 0, 0, -.057, h).scale.set(1, .72, 1);
  add(new THREE.SphereGeometry(.03, 20, 14), glove, side * .018, -.006, -.005, h).scale.set(1.1, .55, 1);   // base del pulgar
  h.userData.fingers = [];
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set((i - 1.5) * .02 * -side, 0, .062); h.add(f);
    const L = [.026, .03, .028, .021][i], r = [.0092, .0095, .009, .0078][i];
    add(new THREE.SphereGeometry(r * 1.08, 12, 10), glove, 0, 0, 0, f);
    add(new THREE.CapsuleGeometry(r, L, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, L / 2 + r * .3, f);
    const d = new THREE.Group(); d.position.z = L + r * .5; f.add(d); add(new THREE.CapsuleGeometry(r * .9, L * .8, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, L * .45, d);
    f.userData.d = d; h.userData.fingers.push(f); }
  const th = new THREE.Group(); th.position.set(side * .04, -.006, .012); th.rotation.y = side * .75; h.add(th);
  add(new THREE.CapsuleGeometry(.0105, .026, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, .018, th);
  const thd = new THREE.Group(); thd.position.z = .034; th.add(thd); add(new THREE.CapsuleGeometry(.0098, .02, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, .012, thd);
  h.userData.thumb = th; th.userData.d = thd; h.userData.side = side; return h;
}
// g: número (todos los dedos igual) o [índice, medio, anular, meñique, pulgar]
export function setGrip(h, g) { const a = Array.isArray(g) ? g : [g, g, g, g, g];
  h.userData.fingers.forEach((f, i) => { f.rotation.x = a[i] * (.9 + i * .05); f.userData.d.rotation.x = a[i] * 1.1; });
  h.userData.thumb.rotation.x = a[4] * .5; h.userData.thumb.userData.d.rotation.x = a[4] * .6; }

// ---- brazo de dos huesos con IK simple ----
export class Arm {
  constructor(parent, side, sleeveMat = jacket, L1 = .32, L2 = .32, handMat) {
    this.side = side; this.L1 = L1; this.L2 = L2;
    this.parent = parent;
    this.up = add(new THREE.CylinderGeometry(.05, .046, 1, 16), sleeveMat, 0, 0, 0, parent);
    this.j1 = add(new THREE.SphereGeometry(.052, 16, 12), sleeveMat, 0, 0, 0, parent); this.j2 = add(new THREE.SphereGeometry(.046, 16, 12), sleeveMat, 0, 0, 0, parent);
    this.cuff = add(new THREE.CylinderGeometry(.047, .047, .05, 20, 1, true).rotateX(Math.PI / 2), sleeveMat, 0, 0, 0, parent); this.cuff.material = sleeveMat;
    this.cuffLine = add(new THREE.TorusGeometry(.047, .0035, 6, 24), red, 0, 0, 0, parent);
    this.lo = add(new THREE.CylinderGeometry(.045, .038, 1, 16), sleeveMat, 0, 0, 0, parent);
    this.hand = makeHand(side, handMat); parent.add(this.hand);
    this.elbow = new THREE.Vector3();
  }
  // s, t: puntos en el espacio del padre. pole: hacia dónde sale el codo. aim: hacia dónde apuntan los dedos
  solve(s, t, pole, aim, grip = .3, roll = 0) {
    const d = _v.copy(t).sub(s); let dist = d.length(); const max = (this.L1 + this.L2) * .995; dist = Math.min(dist, max); d.normalize();
    const a = (this.L1 * this.L1 + dist * dist - this.L2 * this.L2) / (2 * dist), hh = Math.sqrt(Math.max(0, this.L1 * this.L1 - a * a));
    const p = _u.copy(pole).sub(d.clone().multiplyScalar(pole.dot(d))).normalize();
    this.elbow.copy(s).add(d.clone().multiplyScalar(a)).add(p.multiplyScalar(hh));
    const wrist = s.clone().add(d.clone().multiplyScalar(dist));
    this.place(this.up, s, this.elbow, .05); this.place(this.lo, this.elbow, wrist, .042);
    const dir = wrist.clone().sub(this.elbow).normalize();
    this.cuff.position.copy(wrist).sub(dir.clone().multiplyScalar(.05)); this.cuff.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir);
    this.cuffLine.position.copy(wrist).sub(dir.clone().multiplyScalar(.026)); this.cuffLine.quaternion.copy(this.cuff.quaternion);
    this.j1.position.copy(s); this.j2.position.copy(this.elbow);
    this.hand.position.copy(wrist); this.parent.updateMatrixWorld();
    this.hand.lookAt(this.parent.localToWorld(aim ? wrist.clone().add(aim) : wrist.clone().add(dir))); this.hand.rotateZ(roll);
    setGrip(this.hand, grip); return wrist;
  }
  place(m, a, b, r) { m.position.copy(a).add(b).multiplyScalar(.5); const d = b.clone().sub(a); const len = d.length();
    m.quaternion.setFromUnitVectors(Y, d.normalize()); m.scale.set(1, len, 1); m.geometry.userData.r = r; }
  set visible(v) { this.up.visible = this.lo.visible = this.hand.visible = this.cuff.visible = this.cuffLine.visible = this.j1.visible = this.j2.visible = v; }
}

// ---- cara ----
function faceTex() {
  return canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#d99a74'; g.fillRect(0, 0, w, h);
    const r = g.createRadialGradient(w * .5, h * .62, 10, w * .5, h * .62, 220); r.addColorStop(0, 'rgba(255,170,140,.0)'); r.addColorStop(1, 'rgba(120,60,40,.0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
    for (const cx of [w * .4, w * .6]) { const c = g.createRadialGradient(cx, h * .6, 2, cx, h * .6, 40); c.addColorStop(0, 'rgba(230,120,105,.16)'); c.addColorStop(1, 'rgba(240,110,100,0)'); g.fillStyle = c; g.fillRect(0, 0, w, h); }
  });
}

export function buildChef(scene, ropa = {}) {
  const C = { root: new THREE.Group() }; scene.add(C.root);
  jacket.color.set(ropa.chaqueta || '#16171a'); red.color.set(ropa.vivo2 || '#e0312b');
  const vivoA = new THREE.MeshStandardMaterial({ color: ropa.vivo || '#e0312b', roughness: .55 });
  const R = C.root;
  // torso: chaqueta negra estilo "bomber" de cocina
  const torsoProf = [[0, 0], [.19, 0], [.205, .1], [.215, .28], [.228, .4], [.222, .47], [.17, .525], [.07, .555], [0, .56]].map(([x, y]) => new THREE.Vector2(x, y));
  const torso = add(new THREE.LatheGeometry(torsoProf, 48), jacket, 0, .9, 0, R); torso.scale.z = .7; C.torso = torso;
  for (const sx of [-1, 1]) add(new THREE.SphereGeometry(.07, 24, 16), jacket, sx * .19, 1.405, 0, R).scale.set(1, .85, .9);   // hombros
  // vivos rojos: cuello mao, botonadura cruzada, bolsillo
  C.collar = add(new THREE.CylinderGeometry(.062, .085, .075, 32, 1, true), jacket, 0, 1.49, .005, R);
  add(new THREE.TorusGeometry(.062, .006, 8, 32).rotateX(Math.PI / 2), vivoA, 0, 1.527, .005, R, false);
  const placket = add(new THREE.BoxGeometry(.012, .42, .01), vivoA, .045, 1.17, .178, R, false); placket.rotation.x = -.08;
  const btnM = new THREE.MeshStandardMaterial({ color: ropa.vivo || '#333', roughness: .5 });
  for (let i = 0; i < 3; i++) for (const x of [-.06, .1]) { const b = add(new THREE.CylinderGeometry(.0075, .0075, .004, 16).rotateX(Math.PI / 2), btnM, x, 1.42 - i * .065, .148 - i * .002, R, false); }
  const patch = add(new THREE.PlaneGeometry(.11, .045), new THREE.MeshStandardMaterial({ transparent: true, roughness: .7, map: canvasTex(512, 210, g => { g.textAlign = 'center';
    g.font = '800 120px Unbounded'; g.fillStyle = ropa.vivo2 || '#e0312b'; g.fillText('RedKid', 256, 120); g.font = '600 52px "IBM Plex Mono"'; g.fillStyle = ropa.vivo || '#333'; g.fillText('CHEF', 256, 190); }) }), -.1, 1.32, .158, R, false);
  patch.rotation.set(-.08, -.32, 0);
  // trapo de cocina sobre el hombro izquierdo
  const towelM = new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide, bumpMap: twill, bumpScale: 1, map: canvasTex(128, 256, g => { g.fillStyle = '#f2f0ea'; g.fillRect(0, 0, 128, 256); g.fillStyle = ropa.vivo || '#2a4d8f'; g.fillRect(0, 30, 128, 10); g.fillRect(0, 48, 128, 4); g.fillRect(0, 204, 128, 4); g.fillRect(0, 216, 128, 10); }) });
  const tw1 = add(new RoundedBoxGeometry(.11, .26, .008, 2, .003), towelM, .17, 1.3, .13, R); tw1.rotation.set(-.15, -.2, .12);
  const tw2 = add(new RoundedBoxGeometry(.11, .12, .008, 2, .003), towelM, .19, 1.44, .05, R); tw2.rotation.set(-1.1, -.2, .1);
  // delantal gris pizarra
  // mandil profesional de lona oscura; el país va en una franja (sarape / bandera), no en todo el delantal
  const franja = ropa.delantal === 'sarape' ? ['#1d1d1f', '#e0407a', '#f39a1e', '#f6d23a', '#2fa35a', '#1f6fc2', '#c8221d'] : ropa.delantal === 'tricolor' ? ['#ffcc00', '#00247d', '#cf142b'] : null;
  const apronMap = (ropa.delantal && ropa.delantal !== 'blanco') ? canvasTex(256, 512, g => { g.fillStyle = '#2c3038'; g.fillRect(0, 0, 256, 512);
      for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(255,255,255,${rnd(i) * .04})`; g.fillRect(rnd(i + 1) * 256, rnd(i + 2) * 512, 2, 2); }
      if (franja) { const hh = 36 / franja.length; franja.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, 26 + i * hh, 256, hh + .5); }); }
      g.strokeStyle = 'rgba(200,170,120,.55)'; g.setLineDash([6, 5]); g.lineWidth = 2; g.strokeRect(10, 8, 236, 494); }) : null;
  const apron = add(new THREE.CylinderGeometry(.212, .222, .26, 32, 1, true, -1.3, 2.6), new THREE.MeshStandardMaterial({ color: apronMap ? '#ffffff' : (ropa.delantal === 'blanco' ? '#f2f1ec' : '#3a3f47'), map: apronMap, roughness: .9, bumpMap: twill, bumpScale: .8, side: THREE.DoubleSide }), 0, 1.0, .005, R); apron.scale.z = .74;
  const bib = add(new RoundedBoxGeometry(.2, .2, .012, 2, .005), apron.material, 0, 1.23, .148, R); bib.rotation.x = -.12;
  for (const sx of [-1, 1]) { const st = add(new THREE.BoxGeometry(.016, .22, .006), new THREE.MeshStandardMaterial({ color: '#6b4a2e', roughness: .55 }), sx * .085, 1.4, .12, R, false); st.rotation.set(-.5, 0, sx * -.25); }
  if (ropa.panuelo) { // pañuelo tricolor al cuello (chef italiano)
    const nk = new THREE.Shape(); nk.moveTo(-.07, 0); nk.lineTo(.07, 0); nk.lineTo(0, -.09); nk.lineTo(-.07, 0);
    const scarf = add(new THREE.ShapeGeometry(nk), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .7, map: canvasTex(128, 128, g => { ['#009246', '#ffffff', '#ce2b37'].forEach((c, i) => { g.fillStyle = c; g.fillRect(i * 43, 0, 43, 128); }); }) }), 0, 1.45, .1, R, false); scarf.rotation.x = -.35;
    add(new THREE.TorusGeometry(.088, .014, 8, 32).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#ce2b37', roughness: .7 }), 0, 1.44, 0, R, false); }
  // cuello y cabeza (proporciones más reales: cabeza ~1/7 del cuerpo)
  C.neck = add(new THREE.CylinderGeometry(.048, .055, .12, 24), skin, 0, 1.5, .005, R);
  C.head = new THREE.Group(); C.head.position.set(0, 1.655, .012); C.head.scale.setScalar(1.1); R.add(C.head); const Hd = C.head;
  const faceM = new THREE.MeshPhysicalMaterial({ map: faceTex(), roughness: .5, sheen: .5, sheenRoughness: .6, sheenColor: new THREE.Color('#ffc8a8'), clearcoat: .08 });
  const skull = add(new THREE.SphereGeometry(.105, 64, 48), faceM, 0, .012, 0, Hd); skull.scale.set(.9, 1.1, 1); skull.rotation.y = -Math.PI / 2;
  add(new THREE.SphereGeometry(.078, 48, 32), faceM, 0, -.048, .03, Hd).scale.set(1, .9, .95);        // mandíbula
  for (const sx of [-1, 1]) { add(new THREE.SphereGeometry(.026, 24, 16), faceM, sx * .05, -.026, .062, Hd).scale.set(1, .7, .55);   // pómulos
    const ear = add(new THREE.SphereGeometry(.024, 20, 14), faceM, sx * .094, -.005, -.005, Hd); ear.scale.set(.42, 1, .7); ear.rotation.y = sx * .3; }
  add(new RoundedBoxGeometry(.018, .04, .02, 3, .008), faceM, 0, -.004, .1, Hd).rotation.x = -.25;   // tabique
  add(new THREE.SphereGeometry(.0145, 20, 14), faceM, 0, -.026, .107, Hd).scale.set(1.15, .9, 1);       // punta de la nariz
  for (const sx of [-1, 1]) add(new THREE.SphereGeometry(.0085, 14, 10), faceM, sx * .012, -.031, .1, Hd);  // aletas
  // ojos (tamaño humano, con párpados)
  C.eyes = [];
  for (const sx of [-1, 1]) { const e = new THREE.Group(); e.position.set(sx * .036, .014, .084); Hd.add(e);
    add(new THREE.SphereGeometry(.0175, 24, 16), white, 0, 0, 0, e, false).scale.set(1.15, .85, .6);
    const ir = add(new THREE.SphereGeometry(.0105, 24, 16), iris, 0, 0, .0085, e, false); ir.scale.set(1, 1, .45);
    add(new THREE.SphereGeometry(.005, 16, 12), dark, 0, 0, .0125, e, false).scale.set(1, 1, .4);
    add(new THREE.SphereGeometry(.0025, 10, 8), new THREE.MeshBasicMaterial({ color: '#fff' }), .004, .004, .0135, e, false);
    const lid = add(new THREE.SphereGeometry(.0195, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), faceM, 0, 0, 0, e, false); lid.scale.set(1.18, 1, .68); lid.rotation.x = -1.25;
    const low = add(new THREE.SphereGeometry(.019, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), faceM, 0, 0, 0, e, false); low.scale.set(1.16, 1, .66); low.rotation.x = Math.PI + 1.35;
    e.userData.lid = lid; C.eyes.push(e);
    const brow = add(new RoundedBoxGeometry(.038, .0075, .01, 2, .0035), hairM, sx * .04, .043, .092, Hd, false); brow.rotation.z = sx * -.1; e.userData.brow = brow; }
  // pecas
  for (let i = 0; i < 18; i++) { const sx = i % 2 ? 1 : -1; const a = rnd(i), b = rnd(i + 7);
    const p = new THREE.Vector3(sx * (.028 + a * .04), -.012 - b * .025, 0); p.z = .07 + Math.sqrt(Math.max(0, .04 * .04 - (Math.abs(p.x) - .045) ** 2)) * .7;
    add(new THREE.SphereGeometry(.0016, 6, 4), freck, p.x, p.y, p.z + .004, Hd, false); }
  // boca con labios
  const lipM = new THREE.MeshPhysicalMaterial({ color: '#b86a5c', roughness: .35, clearcoat: .3 });
  C.mouth = add(new THREE.SphereGeometry(.016, 24, 12), dark, 0, -.058, .1015, Hd, false); C.mouth.scale.set(1, .25, .35);
  C.upLip = add(new THREE.CapsuleGeometry(.0045, .022, 4, 12).rotateZ(Math.PI / 2), lipM, 0, -.051, .1, Hd, false);
  C.loLip = add(new THREE.CapsuleGeometry(.0055, .018, 4, 12).rotateZ(Math.PI / 2), lipM, 0, -.062, .097, Hd, false);
  C.smile = add(new THREE.TorusGeometry(.016, .0018, 6, 24, Math.PI), new THREE.MeshBasicMaterial({ color: '#6a3026' }), 0, -.052, .1035, Hd, false); C.smile.rotation.z = Math.PI;
  C.tongue = add(new THREE.SphereGeometry(.009, 12, 8), new THREE.MeshBasicMaterial({ color: '#c4544c' }), 0, -.064, .1025, Hd, false); C.tongue.scale.set(1, .4, .3);
  // gota de sudor (para los sustos)
  C.sweat = add(new THREE.SphereGeometry(.007, 16, 12), new THREE.MeshPhysicalMaterial({ color: '#cfe8ff', roughness: .05, clearcoat: 1, transparent: true, opacity: .85 }), .07, .05, .06, Hd, false); C.sweat.scale.set(1, 1.5, .8); C.sweat.visible = false;
  // pelo y gorro van en un grupo a escala de la cabeza nueva
  const HW = new THREE.Group(); HW.scale.setScalar(.72); HW.position.set(0, .03, -.004); Hd.add(HW);
  // pelo + bandana roja
  for (let i = 0; i < 7; i++) { const a = -1.9 + i * .63; add(new THREE.SphereGeometry(.032, 12, 10), hairM, Math.sin(a) * .128, .0 - rnd(i) * .025, -Math.cos(a) * .118 - .015, HW).scale.set(1, 1.1, .7); }
  for (const s of [-1, 1]) add(new RoundedBoxGeometry(.02, .05, .03, 2, .008), hairM, s * .138, .015, .02, HW);   // patillas
  if (ropa.cabeza === 'toque') {   // gorro alto de chef
    const wh = new THREE.MeshStandardMaterial({ color: '#fbfbf8', roughness: .8 });
    const bandT = add(new THREE.CylinderGeometry(.15, .148, .08, 40, 1, true), wh, 0, .085, -.01, HW); bandT.rotation.x = -.15;
    const prof = []; for (let i = 0; i <= 20; i++) { const u = i / 20; prof.push(new THREE.Vector2(.15 + Math.sin(u * Math.PI) * .045 - u * u * .02 + .004 * Math.sin(u * 60), u * .2)); } prof.push(new THREE.Vector2(0, .215));
    const puff = add(new THREE.LatheGeometry(prof, 40), wh, 0, .12, -.02, HW); puff.rotation.x = -.15;
  } else if (ropa.cabeza === 'gorra') {   // gorra con los colores de la bandera
    const capM = new THREE.MeshStandardMaterial({ roughness: .7, map: canvasTex(256, 128, g => { ['#ffcc00', '#00247d', '#cf142b'].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * 43, 256, 43); }); }) });
    const cap = add(new THREE.SphereGeometry(.155, 40, 20, 0, Math.PI * 2, 0, Math.PI * .5), capM, 0, .03, -.01, HW); cap.rotation.x = -.15;
    const visor = add(new THREE.CylinderGeometry(.11, .11, .01, 32, 1, false, -Math.PI / 2, Math.PI), new THREE.MeshStandardMaterial({ color: '#00247d', roughness: .6 }), 0, .045, .12, HW); visor.rotation.set(-.12, Math.PI, 0); visor.scale.set(1, 1, .7);
  } else {   // paliacate (bandana)
    const bc = ropa.paliacate || '#d92a24';
    const band = new THREE.MeshStandardMaterial({ color: bc, roughness: .7, map: canvasTex(256, 256, g => { g.fillStyle = bc; g.fillRect(0, 0, 256, 256); g.strokeStyle = 'rgba(255,255,255,.6)'; g.fillStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 3;
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const x = 16 + i * 32, y = 16 + j * 32; if ((i + j) % 2) { g.beginPath(); g.ellipse(x, y, 9, 5, .6, 0, 7); g.stroke(); g.beginPath(); g.arc(x + 5, y - 3, 2, 0, 7); g.fill(); } else { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); } } }, [3, 2]) });
    const cap = add(new THREE.SphereGeometry(.157, 40, 20, 0, Math.PI * 2, 0, Math.PI * .45), band, 0, .012, -.006, HW); cap.rotation.x = -.25;
    const rim = add(new THREE.TorusGeometry(.148, .016, 10, 48), band, 0, .055, -.01, HW); rim.rotation.x = Math.PI / 2 - .25;
    const knot = add(new THREE.SphereGeometry(.03, 16, 12), band, 0, .06, -.16, HW); knot.scale.set(1.3, 1, .8);
    for (const s of [-1, 1]) { const tail = add(new RoundedBoxGeometry(.05, .1, .012, 2, .005), band, s * .025, .0, -.165, HW); tail.rotation.z = s * .35; tail.rotation.x = .3; }
  }
  // brazos
  C.armL = new Arm(R, 1); C.armR = new Arm(R, -1);
  C.shoulderL = new THREE.Vector3(.22, 1.4, 0); C.shoulderR = new THREE.Vector3(-.22, 1.4, 0);
  R.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return C;
}

// pose de la cara: talk 0..1 apertura, smile, blink
export function face(C, { talk = 0, smile = 1, blink = 0, look = [0, 0], brows = 0, shock = 0, sweat = 0 } = {}) {
  const open = Math.max(talk, shock * .9);
  C.mouth.visible = open > .05; C.mouth.scale.set(1 - open * .15 - shock * .3, .2 + open * .9, .35); C.tongue.visible = open > .35 && !shock;
  C.loLip.position.y = -.062 - open * .012; C.upLip.position.y = -.051 + open * .002; C.smile.visible = open <= .05; C.smile.scale.set(smile, smile, 1);
  const lidOpen = -1.25 - shock * .35;
  C.eyes.forEach(e => { e.userData.lid.rotation.x = lidOpen + blink * 1.35; e.scale.setScalar(1 + shock * .18);
    e.children[1].position.x = look[0] * .004; e.children[1].position.y = look[1] * .004; e.children[2].position.x = look[0] * .004; e.children[2].position.y = look[1] * .004;
    e.children[2].scale.setScalar(1 - shock * .45); e.userData.brow.position.y = .043 + brows * .008 + shock * .012; });
  C.sweat.visible = sweat > 0; C.sweat.position.set(.072, .05 - sweat * .05, .055);
}
// mano del chef a un punto del mundo
export function reach(C, arm, worldTarget, pole, aim, grip, roll) {
  const t = C.root.worldToLocal(worldTarget.clone());
  return arm.solve(arm === C.armL ? C.shoulderL : C.shoulderR, t, pole, aim, grip, roll);
}
