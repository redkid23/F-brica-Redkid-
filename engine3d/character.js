// RedKid — chef joven: pecas, ojos grandes, guantes negros. La ropa cambia según el país de la receta (paises.js).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { add, canvasTex, rnd } from './kitchen.js';

export const skin = new THREE.MeshPhysicalMaterial({ color: '#d99a74', roughness: .55, sheen: .4, sheenColor: new THREE.Color('#ffcfb0') });
const jacket = new THREE.MeshStandardMaterial({ color: '#16171a', roughness: .78 });
const red = new THREE.MeshStandardMaterial({ color: '#e0312b', roughness: .55 });
const gloveM = new THREE.MeshPhysicalMaterial({ color: '#141416', roughness: .3, clearcoat: .6, clearcoatRoughness: .3 });
const hairM = new THREE.MeshStandardMaterial({ color: '#2a1a12', roughness: .7 });
const white = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .1, clearcoat: 1 });
const iris = new THREE.MeshPhysicalMaterial({ color: '#4a2a14', roughness: .1, clearcoat: 1 });
const dark = new THREE.MeshBasicMaterial({ color: '#160807' });
const freck = new THREE.MeshBasicMaterial({ color: '#9c5a3c' });
const _v = new THREE.Vector3(), _u = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);

// ---- mano con dedos (guante) ----
function makeHand(side, glove = gloveM) {
  const h = new THREE.Group();                      // +Z = hacia donde apuntan los dedos, palma hacia -Y
  add(new RoundedBoxGeometry(.085, .035, .09, 3, .015), glove, 0, 0, .02, h);
  h.userData.fingers = [];
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set((i - 1.5) * .021, 0, .065); h.add(f);
    const L = [.042, .048, .045, .036][i]; add(new THREE.CapsuleGeometry(.0095, L, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, L / 2, f); h.userData.fingers.push(f); }
  const th = new THREE.Group(); th.position.set(side * .045, -.005, .01); th.rotation.y = side * .8; h.add(th);
  add(new THREE.CapsuleGeometry(.011, .04, 4, 10).rotateX(Math.PI / 2), glove, 0, 0, .025, th); h.userData.thumb = th;
  h.userData.side = side; return h;
}
export function setGrip(h, g) { h.userData.fingers.forEach((f, i) => f.rotation.x = g * (1.3 + i * .05)); h.userData.thumb.rotation.x = g * .6; }

// ---- brazo de dos huesos con IK simple ----
export class Arm {
  constructor(parent, side, sleeveMat = jacket, L1 = .32, L2 = .32, handMat) {
    this.side = side; this.L1 = L1; this.L2 = L2;
    this.parent = parent;
    this.up = add(new THREE.CylinderGeometry(.05, .046, 1, 16), sleeveMat, 0, 0, 0, parent);
    this.j1 = add(new THREE.SphereGeometry(.052, 16, 12), sleeveMat, 0, 0, 0, parent); this.j2 = add(new THREE.SphereGeometry(.046, 16, 12), sleeveMat, 0, 0, 0, parent);
    this.cuff = add(new THREE.TorusGeometry(.043, .007, 10, 24), red, 0, 0, 0, parent);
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
    this.cuff.position.copy(wrist).sub(dir.clone().multiplyScalar(.03)); this.cuff.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), dir);
    this.j1.position.copy(s); this.j2.position.copy(this.elbow);
    this.hand.position.copy(wrist); this.parent.updateMatrixWorld();
    this.hand.lookAt(this.parent.localToWorld(aim ? wrist.clone().add(aim) : wrist.clone().add(dir))); this.hand.rotateZ(roll);
    setGrip(this.hand, grip); return wrist;
  }
  place(m, a, b, r) { m.position.copy(a).add(b).multiplyScalar(.5); const d = b.clone().sub(a); const len = d.length();
    m.quaternion.setFromUnitVectors(Y, d.normalize()); m.scale.set(1, len, 1); m.geometry.userData.r = r; }
  set visible(v) { this.up.visible = this.lo.visible = this.hand.visible = this.cuff.visible = this.j1.visible = this.j2.visible = v; }
}

// ---- cara ----
function faceTex() {
  return canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#d99a74'; g.fillRect(0, 0, w, h);
    const r = g.createRadialGradient(w * .5, h * .62, 10, w * .5, h * .62, 220); r.addColorStop(0, 'rgba(255,170,140,.0)'); r.addColorStop(1, 'rgba(120,60,40,.0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
    for (const cx of [w * .4, w * .6]) { const c = g.createRadialGradient(cx, h * .6, 2, cx, h * .6, 40); c.addColorStop(0, 'rgba(240,110,100,.45)'); c.addColorStop(1, 'rgba(240,110,100,0)'); g.fillStyle = c; g.fillRect(0, 0, w, h); }
  });
}

export function buildChef(scene, ropa = {}) {
  const C = { root: new THREE.Group() }; scene.add(C.root);
  jacket.color.set(ropa.chaqueta || '#16171a'); red.color.set(ropa.vivo2 || '#e0312b');
  const vivoA = new THREE.MeshStandardMaterial({ color: ropa.vivo || '#e0312b', roughness: .55 });
  const R = C.root;
  // torso: chaqueta negra estilo "bomber" de cocina
  const torsoProf = [[0, 0], [.2, 0], [.235, .12], [.25, .32], [.24, .44], [.2, .5], [.08, .53], [0, .535]].map(([x, y]) => new THREE.Vector2(x, y));
  const torso = add(new THREE.LatheGeometry(torsoProf, 40), jacket, 0, .9, 0, R); torso.scale.z = .72;
  // vivos rojos: cuello mao, botonadura cruzada, bolsillo
  C.collar = add(new THREE.CylinderGeometry(.085, .1, .06, 32, 1, true), jacket, 0, 1.45, 0, R);
  add(new THREE.TorusGeometry(.086, .008, 8, 32).rotateX(Math.PI / 2), vivoA, 0, 1.48, 0, R, false);
  const placket = add(new THREE.BoxGeometry(.012, .42, .01), vivoA, .045, 1.17, .178, R, false); placket.rotation.x = -.08;
  for (let i = 0; i < 4; i++) for (const x of [-.06, .1]) add(new THREE.SphereGeometry(.011, 12, 8), red, x, 1.33 - i * .09, .172 - i * .004 + (i === 0 ? -.004 : 0), R, false);
  const patch = add(new THREE.CircleGeometry(.035, 32), new THREE.MeshStandardMaterial({ map: canvasTex(128, 128, g => { g.fillStyle = '#e0312b'; g.beginPath(); g.arc(64, 64, 62, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '800 56px Unbounded'; g.textAlign = 'center'; g.fillText('RK', 64, 84); }), roughness: .6 }), -.12, 1.33, .165, R, false);
  patch.rotation.y = -.35;
  // delantal gris pizarra
  const apronMap = ropa.delantal === 'sarape' ? canvasTex(256, 512, g => { const cs = ['#1d1d1f', '#e0407a', '#f39a1e', '#f6d23a', '#2fa35a', '#1f6fc2', '#c8221d', '#f4f2ec'];
      for (let y = 0, i = 0; y < 512; i++) { const h = [26, 8, 14, 6, 20, 4][i % 6]; g.fillStyle = cs[(i * 3) % cs.length]; g.fillRect(0, y, 256, h); y += h; } })
    : ropa.delantal === 'tricolor' ? canvasTex(256, 512, g => { g.fillStyle = '#1b2a4a'; g.fillRect(0, 0, 256, 512); ['#ffcc00', '#00247d', '#cf142b'].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, 20 + i * 14, 256, 14); }); })
    : null;
  const apron = add(new THREE.CylinderGeometry(.215, .245, .5, 32, 1, true, -1.2, 2.4), new THREE.MeshStandardMaterial({ color: apronMap ? '#ffffff' : (ropa.delantal === 'blanco' ? '#f2f1ec' : '#3a3f47'), map: apronMap, roughness: .85, side: THREE.DoubleSide }), 0, 1.0, .005, R); apron.scale.z = .8;
  if (ropa.panuelo) { // pañuelo tricolor al cuello (chef italiano)
    const nk = new THREE.Shape(); nk.moveTo(-.07, 0); nk.lineTo(.07, 0); nk.lineTo(0, -.09); nk.lineTo(-.07, 0);
    const scarf = add(new THREE.ShapeGeometry(nk), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .7, map: canvasTex(128, 128, g => { ['#009246', '#ffffff', '#ce2b37'].forEach((c, i) => { g.fillStyle = c; g.fillRect(i * 43, 0, 43, 128); }); }) }), 0, 1.45, .1, R, false); scarf.rotation.x = -.35;
    add(new THREE.TorusGeometry(.088, .014, 8, 32).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#ce2b37', roughness: .7 }), 0, 1.44, 0, R, false); }
  // cuello y cabeza
  add(new THREE.CylinderGeometry(.055, .06, .08, 20), skin, 0, 1.5, 0, R);
  C.head = new THREE.Group(); C.head.position.set(0, 1.66, .01); R.add(C.head); const Hd = C.head;
  const skull = add(new THREE.SphereGeometry(.15, 48, 32), new THREE.MeshPhysicalMaterial({ map: faceTex(), roughness: .55, sheen: .4, sheenColor: new THREE.Color('#ffcfb0') }), 0, 0, 0, Hd);
  skull.scale.set(.95, 1.04, .95); skull.rotation.y = -Math.PI / 2;
  add(new THREE.SphereGeometry(.1, 32, 20), skin, 0, -.07, .045, Hd).scale.set(1.05, .8, .9);   // mandíbula/mejillas
  for (const s of [-1, 1]) add(new THREE.SphereGeometry(.035, 16, 12), skin, s * .142, -.01, -.005, Hd).scale.set(.5, 1, .8);
  add(new THREE.SphereGeometry(.024, 16, 12), skin, 0, -.035, .148, Hd).scale.set(1.1, .9, 1);    // nariz
  // ojos grandes
  C.eyes = [];
  for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * .055, .015, .122); Hd.add(e);
    add(new THREE.SphereGeometry(.033, 24, 16), white, 0, 0, 0, e, false).scale.set(1, 1.15, .55);
    const ir = add(new THREE.SphereGeometry(.021, 24, 16), iris, 0, -.002, .012, e, false); ir.scale.set(1, 1.1, .5);
    add(new THREE.SphereGeometry(.011, 16, 12), dark, 0, -.002, .02, e, false).scale.set(1, 1.1, .4);
    add(new THREE.SphereGeometry(.0055, 10, 8), new THREE.MeshBasicMaterial({ color: '#fff' }), .008 * -s + .004, .01, .024, e, false);
    const lid = add(new THREE.SphereGeometry(.035, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), skin, 0, 0, 0, e, false); lid.scale.set(1.02, 1.2, .6); lid.rotation.x = -1.4;
    e.userData.lid = lid; C.eyes.push(e);
    const brow = add(new RoundedBoxGeometry(.05, .011, .012, 2, .005), hairM, s * .058, .068, .128, Hd, false); brow.rotation.z = s * -.12; e.userData.brow = brow; }
  // pecas
  for (let i = 0; i < 14; i++) { const s = i % 2 ? 1 : -1; const a = rnd(i) * 1, b = rnd(i + 7);
    const p = new THREE.Vector3(s * (.045 + a * .055), -.03 - b * .03, 0); p.z = Math.sqrt(Math.max(0, .148 * .148 - p.x * p.x - p.y * p.y)) * .99 + .004;
    add(new THREE.SphereGeometry(.0028, 6, 4), freck, p.x, p.y, p.z, Hd, false); }
  // boca (se abre al hablar)
  C.mouth = add(new THREE.SphereGeometry(.03, 24, 12), dark, 0, -.075, .132, Hd, false); C.mouth.scale.set(1, .25, .35);
  C.smile = add(new THREE.TorusGeometry(.028, .004, 6, 24, Math.PI), dark, 0, -.068, .136, Hd, false); C.smile.rotation.z = Math.PI;
  C.tongue = add(new THREE.SphereGeometry(.018, 12, 8), new THREE.MeshBasicMaterial({ color: '#c4544c' }), 0, -.085, .135, Hd, false); C.tongue.scale.set(1, .4, .3);
  // pelo + bandana roja
  for (let i = 0; i < 7; i++) { const a = -1.9 + i * .63; add(new THREE.SphereGeometry(.032, 12, 10), hairM, Math.sin(a) * .128, .0 - rnd(i) * .025, -Math.cos(a) * .118 - .015, Hd).scale.set(1, 1.1, .7); }
  for (const s of [-1, 1]) add(new RoundedBoxGeometry(.02, .05, .03, 2, .008), hairM, s * .138, .015, .02, Hd);   // patillas
  if (ropa.cabeza === 'toque') {   // gorro alto de chef
    const wh = new THREE.MeshStandardMaterial({ color: '#fbfbf8', roughness: .8 });
    const bandT = add(new THREE.CylinderGeometry(.15, .148, .08, 40, 1, true), wh, 0, .085, -.01, Hd); bandT.rotation.x = -.15;
    const prof = []; for (let i = 0; i <= 20; i++) { const u = i / 20; prof.push(new THREE.Vector2(.15 + Math.sin(u * Math.PI) * .045 - u * u * .02 + .004 * Math.sin(u * 60), u * .2)); } prof.push(new THREE.Vector2(0, .215));
    const puff = add(new THREE.LatheGeometry(prof, 40), wh, 0, .12, -.02, Hd); puff.rotation.x = -.15;
  } else if (ropa.cabeza === 'gorra') {   // gorra con los colores de la bandera
    const capM = new THREE.MeshStandardMaterial({ roughness: .7, map: canvasTex(256, 128, g => { ['#ffcc00', '#00247d', '#cf142b'].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * 43, 256, 43); }); }) });
    const cap = add(new THREE.SphereGeometry(.155, 40, 20, 0, Math.PI * 2, 0, Math.PI * .5), capM, 0, .03, -.01, Hd); cap.rotation.x = -.15;
    const visor = add(new THREE.CylinderGeometry(.11, .11, .01, 32, 1, false, -Math.PI / 2, Math.PI), new THREE.MeshStandardMaterial({ color: '#00247d', roughness: .6 }), 0, .045, .12, Hd); visor.rotation.set(-.12, Math.PI, 0); visor.scale.set(1, 1, .7);
  } else {   // paliacate (bandana)
    const bc = ropa.paliacate || '#d92a24';
    const band = new THREE.MeshStandardMaterial({ color: bc, roughness: .7, map: canvasTex(256, 256, g => { g.fillStyle = bc; g.fillRect(0, 0, 256, 256); g.strokeStyle = 'rgba(255,255,255,.6)'; g.fillStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 3;
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const x = 16 + i * 32, y = 16 + j * 32; if ((i + j) % 2) { g.beginPath(); g.ellipse(x, y, 9, 5, .6, 0, 7); g.stroke(); g.beginPath(); g.arc(x + 5, y - 3, 2, 0, 7); g.fill(); } else { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); } } }, [3, 2]) });
    const cap = add(new THREE.SphereGeometry(.157, 40, 20, 0, Math.PI * 2, 0, Math.PI * .45), band, 0, .012, -.006, Hd); cap.rotation.x = -.25;
    const rim = add(new THREE.TorusGeometry(.148, .016, 10, 48), band, 0, .055, -.01, Hd); rim.rotation.x = Math.PI / 2 - .25;
    const knot = add(new THREE.SphereGeometry(.03, 16, 12), band, 0, .06, -.16, Hd); knot.scale.set(1.3, 1, .8);
    for (const s of [-1, 1]) { const tail = add(new RoundedBoxGeometry(.05, .1, .012, 2, .005), band, s * .025, .0, -.165, Hd); tail.rotation.z = s * .35; tail.rotation.x = .3; }
  }
  // brazos
  C.armL = new Arm(R, 1); C.armR = new Arm(R, -1);
  C.shoulderL = new THREE.Vector3(.22, 1.4, 0); C.shoulderR = new THREE.Vector3(-.22, 1.4, 0);
  R.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return C;
}

// pose de la cara: talk 0..1 apertura, smile, blink
export function face(C, { talk = 0, smile = 1, blink = 0, look = [0, 0], brows = 0 } = {}) {
  C.mouth.scale.set(1 - talk * .2, .2 + talk * .9, .35); C.mouth.visible = talk > .05; C.tongue.visible = talk > .3;
  C.smile.visible = talk <= .05; C.smile.scale.set(smile, smile, 1);
  C.eyes.forEach(e => { e.userData.lid.rotation.x = -1.4 + blink * 1.25; e.children[1].position.x = look[0] * .008; e.children[1].position.y = -.002 + look[1] * .008;
    e.children[2].position.x = look[0] * .008; e.children[2].position.y = -.002 + look[1] * .008; e.userData.brow.position.y = .068 + brows * .012; });
}
// mano del chef a un punto del mundo
export function reach(C, arm, worldTarget, pole, aim, grip, roll) {
  const t = C.root.worldToLocal(worldTarget.clone());
  return arm.solve(arm === C.armL ? C.shoulderL : C.shoulderR, t, pole, aim, grip, roll);
}
