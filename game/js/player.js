import * as THREE from 'three';
import { onWay, room } from './bridgeway.js';
import { PLAZA } from './bridges.js';
import { RIDES, rideOf } from './rides.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export class Player {
  constructor(world, scene, ghost = null) {
    this.mats = {}; this.way = null;
    this.w = world; this.x = 0; this.z = 0; this.h = 0; this.v = 0; this.steer = 0; this.lean = 0; this.crank = 0; this.stam = 1; this.dist = 0; this.kcal = 0; this.climb = 0; this.power = 0; this.grade = 0; this.pitch = 0; this.ebike = false; this.shake = 0;
    const P = world.props, g = this.g = new THREE.Group(), b = this.b = new THREE.Group(); g.add(b); scene.add(g); g.rotation.order = 'YXZ';
    const use = n => { const o = P[n].clone(true); o.position.set(0, 0, 0); o.traverse(m => { if (m.isMesh) { if (ghost) { m.material = ghost; m.renderOrder = 4; return; } m.material = this.mats[m.material.name] ||= m.material; if (m.material.name === 'WIND') { m.material.transparent = true; m.material.opacity = .2; m.material.depthWrite = false; } m.castShadow = m.material.name !== 'WIND'; m.receiveShadow = true; if (!m.material.userData.t) { m.material.userData.t = 1; const e = { HEADLIGHT: 1, TAILLIGHT: 1, SCREEN: 1 }[m.material.name]; if (e) { m.material.emissive.copy(m.material.color); m.material.emissiveIntensity = 1.2; } } } }); return o; };
    const bk = V => { const o = new THREE.Group(); o.visible = V; b.add(o); return o; }, B = bk(true), O = bk(false), A = bk(false); this.body = { bike: B, moto: O, car: A }; this.id = 'bike'; this.ride = RIDES.bike;
    B.add(use('bike_frame')); this.HT = V(0, .86, -.33); this.ax = V(0, .945, .327).normalize(); const st = this.st = new THREE.Group(); st.position.copy(this.HT); const s0 = use('bike_steer'); s0.position.copy(this.HT).negate(); st.add(s0); this.wf = use('bike_wheelF'); this.wf.position.set(0, .34, -.51).sub(this.HT); st.add(this.wf); B.add(st);
    this.wr = use('bike_wheelR'); this.wr.position.set(0, .34, .49); B.add(this.wr); this.ck = use('bike_crank'); this.ck.position.set(0, .28, .06); B.add(this.ck); this.pd = [-1, 1].map(() => { const o = use('bike_pedal'); B.add(o); return o; });
    { O.add(use('moto_body')); this.mH = V(0, .86, -.46); this.mA = V(0, .55, .26).normalize(); const s = this.ms = new THREE.Group(); s.position.copy(this.mH); const q = use('moto_steer'); q.position.copy(this.mH).negate(); this.mf = use('moto_wheelF'); this.mf.position.set(0, .31, -.72).sub(this.mH); s.add(q, this.mf); this.mr = use('moto_wheelR'); this.mr.position.set(0, .31, .70); O.add(s, this.mr); }
    { A.add(use('car_body')); this.cw = [[-1, -1.32], [1, -1.32], [-1, 1.3], [1, 1.3]].map(([s, z]) => { const g = new THREE.Group(), f = new THREE.Group(), w = use('car_wheel'); f.rotation.y = s < 0 ? Math.PI : 0; f.add(w); g.add(f); g.position.set(s * .82, .335, z); A.add(g); return { g, w, s, front: z < 0 }; }); const c = new THREE.Group(); c.position.set(-.37, .81, -.07); c.rotation.x = 1.12; this.cs = use('car_steer'); c.add(this.cs); A.add(c); this.cc = c; }
    this.r = {}; for (const n of ['torso', 'head']) b.add(this.r[n] = use('r_' + n)); for (const n of ['thigh', 'shin', 'foot', 'uarm', 'farm']) this.r[n] = [0, 1].map(() => { const o = use('r_' + n); b.add(o); return o; });
    this.t = 0; if (ghost) return; this.light = new THREE.SpotLight(0xfff1d6, 0, 38, .5, .7, 1.2); this.light.position.set(0, .95, -.5); this.light.target.position.set(0, -.6, -9); b.add(this.light, this.light.target); this.fill = new THREE.PointLight(0xffc890, 0, 9, 1.4); this.fill.position.set(.6, 3.2, 2.2); b.add(this.fill); this.t = 0;
  }
  /** Swaps the bike for a motorcycle or a car, or back. */
  setRide(id) { this.id = id = rideOf(id); const r = this.ride = RIDES[id]; for (const k in this.body) this.body[k].visible = k === id; if (this.mats.BAG) this.mats.BAG.visible = id !== 'car'; this.v = Math.min(this.v, 8); this.rev = this.steer = this.lean = this.thr = this.power = 0; this.sprint = false; this.stam = 1; if (this.light) { this.light.position.set(...r.lamp); this.light.target.position.set(0, -.6, r.lamp[2] - 8.5 * r.beam); this.light.distance = 38 * r.beam; } this.pose(0); }
  /** Height of whatever the wheels stand on: the street, or a bridge deck. */
  surf(x, z) { return this.way ? onWay(this.way, x, z)?.y ?? this.y : this.w.gh(x, z); }
  place(x, z, h, y = null) { this.x = x; this.z = z; this.h = h; this.v = 0; this.steer = this.lean = 0; this.way = null; if (y !== null) { const q = this.w.way(x, z, y); if (q) this.way = q.e; } this.y = this.surf(x, z); this.pitch = 0; this.pose(0); }
  limb(A, B, l1, l2, pole, up, lo) {
    const d = B.clone().sub(A); let L = d.length(); const m = l1 + l2 - .002; if (L > m) { d.multiplyScalar(m / L); L = m; B = A.clone().add(d); } const u = d.clone().normalize(), a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), p = pole.clone().addScaledVector(u, -pole.dot(u)).normalize(), K = A.clone().addScaledVector(u, a).addScaledVector(p, h);
    const set = (o, f, t, fr) => { const y = f.clone().sub(t).normalize(), z = fr.clone().negate(); z.addScaledVector(y, -z.dot(y)).normalize(); const x = y.clone().cross(z); o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); o.position.copy(f); }; set(up, A, K, p); set(lo, K, B, p); return B;
  }
  /** The rider on a motorcycle or behind the wheel: a fixed seat, feet on the pegs, hands on whatever steers. */
  poseMotor() {
    const { r } = this, car = this.id === 'car', d = this.dist, tuck = this.tuck = (this.tuck || 0) + ((this.sprint && !car ? 1 : 0) - (this.tuck || 0)) * .08, hip = car ? V(-.37, .475, .28) : V(0, .925, .3 + tuck * .05), ph = car ? -.27 : .5 + tuck * .2; r.torso.position.copy(hip); r.torso.rotation.set(-ph, 0, car ? -this.lean : 0);
    const M = new THREE.Matrix4().makeRotationFromEuler(r.torso.rotation), lp = (x, y, z) => V(x, y, z).applyMatrix4(M).add(hip); r.head.position.copy(lp(0, .635, -.03)); r.head.rotation.set(car ? 0 : -.04, this.steer * .7 + (this.look || 0), -this.lean * .5);
    let hand; if (car) { for (const w of this.cw) { w.w.rotation.x = -d / .335 * w.s; w.g.rotation.y = w.front ? this.steer : 0; } const a = this.cs.rotation.y = Math.max(-1.1, Math.min(1.1, this.steer * 2.6)); this.cc.updateMatrix(); hand = s => V(Math.cos(a) * s * .172, .02, -Math.sin(a) * s * .172).applyMatrix4(this.cc.matrix); }
    else { this.mf.rotation.x = this.mr.rotation.x = -d / .31; this.ms.quaternion.setFromAxisAngle(this.mA, this.steer); hand = s => V(s * .325, 1.09, -.33).sub(this.mH).applyQuaternion(this.ms.quaternion).add(this.mH); }
    for (const i of [0, 1]) {
      const s = i ? 1 : -1, ank = car ? V(-.37 + s * .11, .3, -.44) : V(s * .215, .49, .215), an = this.limb(hip.clone().add(V(s * .082, -.02, 0)), ank, .44, .44, car ? V(s * .25, 1, -.2) : V(s * .42, .35, -1), r.thigh[i], r.shin[i]); r.foot[i].position.copy(an); r.foot[i].rotation.set(car ? .75 : -.12, -s * .08, 0);
      this.limb(lp(s * .172, .455, 0), hand(s), .29, .27, car ? V(s * .6, -1, .1) : V(s, -.35, .3), r.uarm[i], r.farm[i]);
    }
  }
  pose(dt) {
    if (this.ride.motor) { this.t += dt; this.g.position.set(this.x, this.y, this.z); this.g.rotation.set(this.pitch, this.h, this.lean); this.poseMotor(); return; }
    this.t += dt; const { b, r } = this, c = this.crank; this.g.position.set(this.x, this.y, this.z); this.g.rotation.set(this.pitch, this.h, this.lean); this.wr.rotation.x = -this.dist / .34; this.wf.rotation.x = -this.dist / .34; this.st.quaternion.setFromAxisAngle(this.ax, this.steer); this.ck.rotation.x = -c;
    const stand = this.stand = (this.stand || 0) + ((this.sprint ? 1 : 0) - (this.stand || 0)) * Math.min(1, dt * 4), sway = Math.sin(c) * .035 * stand; const hip = V(sway, 1.085 + .07 * stand + Math.abs(Math.sin(c)) * .012 * stand, .235 - .1 * stand), ph = .74 + .06 * stand + Math.min(.08, this.v * .006); r.torso.position.copy(hip); r.torso.rotation.set(-ph, 0, sway * 1.5 + Math.sin(c) * .012);
    const M = new THREE.Matrix4().makeRotationFromEuler(r.torso.rotation), lp = (x, y, z) => V(x, y, z).applyMatrix4(M).add(hip); r.head.position.copy(lp(0, .635, -.03)); r.head.rotation.set(-.06, this.steer * .5 + (this.look || 0), -this.lean * .55);
    for (const i of [0, 1]) {
      const s = i ? 1 : -1, a = c + (i ? 0 : Math.PI), pp = V(s * .118, .28 - .17 * Math.cos(a), .06 + .17 * Math.sin(a)); this.pd[i].position.copy(pp); const tilt = -.12 - .2 * Math.sin(a), ank = pp.clone().add(V(0, .098, .055)); const an = this.limb(hip.clone().add(V(s * .082, -.02, 0)), ank, .44, .44, V(s * .1, .1, -1), r.thigh[i], r.shin[i]); r.foot[i].position.copy(an); r.foot[i].rotation.set(tilt, -s * .06, 0);
      const gr = V(s * .285, .955, -.325).sub(this.HT).applyQuaternion(this.st.quaternion).add(this.HT).add(V(0, .035, .03)); if (!i && this.bell > 0) gr.y += .01; const sh = lp(s * .172, .455, 0), hd = this.limb(sh, gr, .29, .27, V(s * .75, -.7, .35), r.uarm[i], r.farm[i]);
    }
  }
  /** Engine, brakes and reverse gear. Full throttle needs the sprint control as well. */
  drive(dt, inp) {
    const C = this.ride; this.sprint = !!inp.sprint && inp.pedal > 0; const top = this.sprint ? C.max : C.top; this.thr = (this.thr || 0) + (inp.pedal * (this.sprint ? 1 : .7) - (this.thr || 0)) * Math.min(1, dt * 8); let a = -9.81 * this.grade * .6;
    if (inp.pedal > 0 && this.v < top) a += inp.pedal * (this.sprint ? C.boost : C.acc) * (1 - (this.v / top) ** 2) + .25; else a -= this.v > .05 ? .5 + this.v * .05 : 0; if (inp.brake) a -= this.v > .2 ? C.brake * inp.brake : 0;
    this.v = Math.max(0, this.v + a * dt); if (!inp.pedal && this.v < .25) this.v = 0; if (inp.brake > 0 && this.v <= .05 && !inp.pedal) this.rev = Math.min(C.rev, (this.rev || 0) + dt * 2.6); else this.rev = Math.max(0, (this.rev || 0) - dt * 9);
  }
  /** One simulation step. inp: {pedal, brake, steer, sprint} */
  step(dt, inp, cars) {
    const gh = (x, z) => this.surf(x, z), fx = -Math.sin(this.h), fz = -Math.cos(this.h); this.sprint = inp.sprint && inp.pedal > 0 && this.stam > .02;
    const y1 = gh(this.x + fx * 1.5, this.z + fz * 1.5), y0 = gh(this.x - fx * 1.5, this.z - fz * 1.5); this.grade += ((y1 - y0) / 3 - this.grade) * Math.min(1, dt * 5);
    const C = this.ride; if (C.motor) this.drive(dt, inp); else {
    let P = inp.pedal * (this.sprint ? 640 : 235); this.stam = Math.min(1, Math.max(0, this.stam + dt * (this.sprint ? -.085 : inp.pedal ? .03 : .07))); if (this.ebike) P += inp.pedal * 430; this.power += (P - this.power) * Math.min(1, dt * 6);
    let a = P / (86 * Math.max(this.v, 1.6)); a = Math.min(a, this.ebike ? 3 : 2.4) - 9.81 * this.grade - (this.v > .05 ? .055 : 0) - .24 * this.v * this.v / 86 * 1.05; if (inp.brake) a -= this.v > .2 ? 6.2 * inp.brake : 0; this.v += a * dt; if (this.v < 0) this.v = !inp.pedal && !inp.brake && this.grade < -.0 ? 0 : 0; if (inp.brake && this.v < .3) this.v = Math.max(0, this.v - dt * 2); if (inp.brake > 0 && this.v <= .05 && !inp.pedal) { this.rev = Math.min(1.2, (this.rev || 0) + dt * 1.6); } else this.rev = 0; }
    const lim = Math.min(C.lim, Math.atan(C.grip / Math.max(2.2, this.v * this.v) * C.wb)), tgt = inp.steer * lim; this.steer += (tgt - this.steer) * Math.min(1, dt * (this.v > 5 ? 5.5 : 7)); const mv = this.v - this.rev, yaw = mv * Math.tan(this.steer) / C.wb; this.h += yaw * dt; this.lean += (Math.atan(this.v * yaw / 9.81) * (this.id === 'car' ? -.055 : 1) - this.lean) * Math.min(1, dt * 7);
    const ox = this.x, oz = this.z; let nx = ox - Math.sin(this.h) * mv * dt, nz = oz - Math.cos(this.h) * mv * dt; let hit = 0; const R = C.R;
    if (!this.way) for (const e of this.w.ways || []) { const u = nx - e.p[0], v = nz - e.p[1]; if (u * u + v * v > 1600) continue; const q = onWay(e, nx, nz); if (q && q.s > 1.5 && q.s < 34 && q.d < room(e, q.s) && Math.abs(q.y - this.y) < 1.2 && -Math.sin(this.h) * q.tx - Math.cos(this.h) * q.tz > .5) this.way = e; } // only when heading up the bridge, not when passing its entrance
    if (this.way) { // rails and plaza edge instead of walls
      const e = this.way, q = onWay(e, nx, nz), [cx, cz] = e.br.end, rad = Math.hypot(nx - cx, nz - cz); if (!q || q.s < .6 || q.s < 14 && q.d > 5) this.way = null;
      else if (rad < PLAZA + 1 && q.d > e.br.half) { if (rad > PLAZA - .4) { const k = (PLAZA - .4) / rad; nx = cx + (nx - cx) * k; nz = cz + (nz - cz) * k; const ux = (nx - cx) / (PLAZA - .4), uz = (nz - cz) / (PLAZA - .4), out = -Math.sin(this.h) * ux - Math.cos(this.h) * uz, side = Math.sign(-Math.sin(this.h) * -uz - Math.cos(this.h) * ux) || 1; if (out > 0) { const want = Math.atan2(uz * side, -ux * side), dh = Math.atan2(Math.sin(want - this.h), Math.cos(want - this.h)); if (out > .35) hit = Math.abs(mv) * out; this.h += dh * Math.min(1, dt * 5); this.v *= 1 - Math.min(.9, out * dt * 5); } } }
      else { const r = room(e, q.s) - C.rail; if (Math.abs(q.o) > r) { const k = Math.sign(q.o) * r - q.o; nx += -q.tz * k; nz += q.tx * k; const along = Math.sign(-Math.sin(this.h) * q.tx - Math.cos(this.h) * q.tz) || 1, want = Math.atan2(-q.tx * along, -q.tz * along), dh = Math.atan2(Math.sin(want - this.h), Math.cos(want - this.h)); if (Math.abs(dh) > .35) hit = Math.abs(mv * Math.sin(dh)); this.h += dh * Math.min(1, dt * 6); this.v *= 1 - Math.min(.9, Math.abs(Math.sin(dh)) * dt * 6); } }
    }
    if (!this.way || onWay(this.way, nx, nz)?.s < 8) for (let it = 0; it < 2; it++) for (const o of C.cir) { // circles from front to rear
      const dx = -Math.sin(this.h) * o, dz = -Math.cos(this.h) * o; let px = nx + dx, pz = nz + dz;
      const push = (ux, uz, d) => { nx += ux * d; nz += uz * d; px += ux * d; pz += uz * d; const vn = -(ux * -Math.sin(this.h) + uz * -Math.cos(this.h)) * Math.sign(mv || 1); if (vn > 0) { hit = Math.max(hit, vn * Math.abs(mv)); this.v *= 1 - Math.min(1, vn * vn * 1.0 + .02); const side = ux * Math.cos(this.h) - uz * Math.sin(this.h); this.h -= Math.sign(side) * (1 - vn) * dt * 1.6; } };
      for (const [ax, az, bx, bz] of this.w.walls(px, pz)) { const ex = bx - ax, ez = bz - az, t = Math.min(1, Math.max(0, ((px - ax) * ex + (pz - az) * ez) / (ex * ex + ez * ez || 1))), qx = px - ax - ex * t, qz = pz - az - ez * t, d = Math.hypot(qx, qz); if (d < R && d > 1e-4) push(qx / d, qz / d, R - d); }
      for (const [cx, cz, r] of this.w.solid || []) { const qx = px - cx, qz = pz - cz, d = Math.hypot(qx, qz), m = r + (C.motor ? C.hw : .28); if (d < m && d > 1e-4) push(qx / d, qz / d, m - d); }
      for (const c of cars) { const ca = Math.cos(c.r), sa = Math.sin(c.r), qx = px - c.x, qz = pz - c.z, lx = qx * ca - qz * sa, lz = qx * sa + qz * ca, wx = c.hw + C.hw, wz = c.hl + C.hw; if (Math.abs(lx) < wx && Math.abs(lz) < wz) { const ux = wx - Math.abs(lx), uz = wz - Math.abs(lz); if (ux < uz) { const s = Math.sign(lx); push(ca * s, -sa * s, ux); } else { const s = Math.sign(lz); push(sa * s, ca * s, uz); } c.bumped = 2; } }
    }
    this.x = nx; this.z = nz; const d = Math.hypot(nx - ox, nz - oz); this.dist += d * (mv < 0 ? -1 : 1); const y = gh(nx, nz); if (y > this.y) this.climb += y - this.y; this.y = y; this.pitch += (Math.atan(this.grade) - this.pitch) * Math.min(1, dt * 6);
    if (C.motor) { this.bell = Math.max(0, (this.bell || 0) - dt); if (hit > 3) this.shake = Math.min(1, hit / 9); this.pose(dt); return hit; }
    const cad = inp.pedal > 0 ? Math.min(10.5, Math.max(3.2, this.v / (.34 * (this.v < 4 ? 1.6 : this.v < 8 ? 2.5 : 3.5)))) : 0; this.cad = (this.cad || 0) + (cad - (this.cad || 0)) * Math.min(1, dt * 8); this.crank += this.cad * dt; this.kcal += this.power * dt / 4184 / .24 * (this.ebike ? .4 : 1); this.bell = Math.max(0, (this.bell || 0) - dt); if (hit > 3) this.shake = Math.min(1, hit / 9); this.pose(dt); return hit;
  }
}
