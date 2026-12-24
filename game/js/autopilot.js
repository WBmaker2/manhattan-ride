// Drives along the guided path: picks a lane, keeps its distance, stops at red lights and slows for bends.
import { at } from './data.js';
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export class Autopilot {
  constructor(world) { this.w = world; this.out = { pedal: 0, brake: 0, steer: 0, sprint: false }; this.clear(); }
  /** Forgets the lane and the waiting times: for a new leg, or after someone else has steered. */
  clear() { this.lane = null; this.think = 0; this.still = 0; this.back = 0; this.tries = 0; this.calm = 0; this.end = 1e9; this.best = 1e9; this.lag = 0; }
  /** The point d metres on from the rider's place on the path, and the direction there. */
  ahead(P, i, d) { let a = 0; for (; i < P.length - 1; i++) { const dx = P[i + 1][0] - P[i][0], dz = P[i + 1][1] - P[i][1], l = Math.hypot(dx, dz); if (l < .05) continue; if (a + l >= d || i === P.length - 2) { const t = Math.min(1, (d - a) / l); return [P[i][0] + dx * t, P[i][1] + dz * t, dx / l, dz / l]; } a += l; } const e = P[P.length - 1]; return [e[0], e[1], 0, 0]; }
  /** Moves a point of the path into a lane that runs the same way. Paths and bridges have none. */
  inLane(T, p, traffic) {
    if (p.way || !T[2] && !T[3]) return T; const b = this.w.nearestEdge(T[0], T[1], e => e.k >= 1 && e.k <= 6, 7); if (!b) return T; const o = at(b.e, b.s, []), c = o[2] * T[2] + o[3] * T[3]; if (Math.abs(c) < .8) return T;
    const d = c > 0 ? 1 : -1, L = traffic.lay(b.e).lanes.filter(l => (b.e.ow || l.d) === d); if (!L.length) return T; const pos = l => [o[0] - o[3] * l.o, o[1] + o[2] * l.o];
    if (!this.lane || this.lane.name !== b.e.name || this.lane.d !== d || this.think <= 0) {
      this.think = 1.2; const hx = T[2], hz = T[3], cost = l => { const [x, z] = pos(l), side = Math.abs((p.x - x) * -hz + (p.z - z) * hx); let c = side * (this.lane ? 1 : .6); if (!p.ride.motor) c -= l.o * d * 1.5; for (const k of traffic.cars) { const f = (k.x - p.x) * hx + (k.z - p.z) * hz; if (f > -4 && f < 38 && Math.abs((k.x - x) * -hz + (k.z - z) * hx) < 1.6) c += k.v < p.v - 1 || k.v < 2 ? 5 : 2; } return c; };
      let best = L[0], m = 1e9; for (const l of L) { const c = cost(l) - (this.lane && this.lane.name === b.e.name && Math.abs(l.o - this.lane.o) < .6 ? 1.5 : 0); if (c < m) { m = c; best = l; } } this.lane = { name: b.e.name, d, o: best.o };
    }
    const l = L.reduce((a, b) => Math.abs(b.o - this.lane.o) < Math.abs(a.o - this.lane.o) ? b : a); return [...pos(l), T[2], T[3]];
  }
  /** Fastest speed that still leaves room to stop for v0 at g metres. */
  room(g, v0, b) { return Math.sqrt(v0 * v0 + 2 * b * Math.max(0, g)); }
  step(dt, p, nav, traffic) {
    const o = this.out, P = nav.path, C = p.ride, B = C.motor ? 4.2 : 2.6; o.pedal = o.brake = 0; o.sprint = false; this.think -= dt; this.calm += dt; if (this.calm > 40) this.tries = 0;
    if (this.back > 0) { this.back -= dt; if (p.v > .1) o.brake = 1; else { o.brake = .6; o.steer = -this.turn; } return o; }
    // steering: a circle through a point some way ahead
    const T = this.inLane(this.ahead(P, nav.i, clamp(4.5 + p.v * .8, 6, 24)), p, traffic), dx = T[0] - p.x, dz = T[1] - p.z, D = Math.max(3, Math.hypot(dx, dz)), e = wrap(Math.atan2(-dx, -dz) - p.h), lim = Math.min(C.lim, Math.atan(C.grip / Math.max(2.2, p.v * p.v) * C.wb));
    const want = clamp(Math.atan(2 * (Math.abs(e) > 1.57 ? Math.sign(e) : Math.sin(e)) / D * C.wb) / lim, -1, 1); o.steer += (want - o.steer) * Math.min(1, dt * 10); this.turn = Math.sign(e) || 1;
    // speed: the kind of street, the bends ahead, then whatever is in the way
    const near = this.w.nearestEdge(p.x, p.z, e => e.k >= 1 && e.k <= 10 && e.k !== 7, 22, !!p.way), k = p.way ? 0 : near?.e.k ?? 5; let v = C.motor ? p.way ? 13 : k === 1 ? 23 : k === 2 ? 21 : k === 3 ? 18 : k <= 5 ? 13 : 8 : 99, why = '';
    const far = 10 + p.v * p.v / 6; let a = 0, i = nav.i; for (; i < P.length - 2 && a < far; i++) { const x = P[i + 1][0] - P[i][0], z = P[i + 1][1] - P[i][1], l = Math.hypot(x, z); if (l < .5) continue; a += l; let j = i + 1, s = 0; while (j < P.length - 1 && s < 14) { s += Math.hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]); j++; } const g = s > 4 ? Math.abs(wrap(Math.atan2(P[j][0] - P[i + 1][0], P[j][1] - P[i + 1][1]) - Math.atan2(x, z))) : 0; if (g > .1) v = Math.min(v, this.room(a - 7, Math.sqrt((C.motor ? 4 : 2.8) * 14 / g), B)); }
    if (Math.abs(e) > .7) v = Math.min(v, Math.abs(e) > 1.4 ? 2.6 : 4.5); this.end = nav.left; if (nav.left < 90) { const q = this.room(nav.left - nav.r + 2, 3.5, B * .7); if (q < v) { v = q; why = 'end'; } }
    const hx = -Math.sin(p.h), hz = -Math.cos(p.h); let wait = '';
    if (!p.way) {
      if (near && k >= 1 && k <= 6) { const E = near.e, q = at(E, near.s, []), T1 = this.ahead(P, nav.i, 3), c = q[2] * T1[2] + q[3] * T1[3]; if (Math.abs(c) > .7) { const d = c > 0 ? 1 : -1, n = d > 0 ? E.b : E.a, g = (d > 0 ? E.L - near.s - Math.min(E.tb || 0, E.L * .4) : near.s - Math.min(E.ta || 0, E.L * .4)) - C.hl - 3.2; if (this.w.city.sig[n] && g > -1 && E.L > 24 && nav.left > g + 6) { const s = traffic.signal(n, q[2] * d, q[3] * d); if (s === 0 || s === 1 && g > p.v * p.v / (2 * B)) { const q = g < .8 ? 0 : this.room(g - .5, 0, B); if (q < v) { v = q; if (g < 9) wait = 'red'; } } } } }
      const seen = 8 + p.v * 2.6; for (const c of traffic.cars) { const x = c.x - p.x, z = c.z - p.z, f = x * hx + z * hz; if (f < 0 || f > seen) continue; const al = -Math.sin(c.r) * hx - Math.cos(c.r) * hz, cross = Math.abs(al) < .6, l = Math.abs(x * -hz + z * hx), g = f - C.hl - (cross ? c.hw : c.hl); if (l < C.hw + (cross ? c.hl : c.hw) + .35) { const q = g < 1.6 ? Math.max(0, c.v * al - .5) : this.room(g - 2, Math.max(0, c.v * al), B); if (q < v) { v = q; if (g < 7 && c.v < 1) wait ||= 'car'; } } }
      for (const c of traffic.peds) { const x = c.x - p.x, z = c.z - p.z, f = x * hx + z * hz; if (f < 0 || f > seen || Math.abs(x * -hz + z * hx) > C.hw + .45) continue; v = Math.min(v, Math.max(f < C.hl + 1.2 ? .9 : 1.4, this.room(f - C.hl - 2, 0, B))); }
    }
    if (p.v > v + .35) o.brake = clamp((p.v - v) / 2.2, .12, 1) * (p.v > .12 ? 1 : 0); else if (p.v < v) o.pedal = C.motor ? clamp((v - p.v) * .5 + .12, 0, 1) : clamp((v - p.v) * 1.2, 0, 1);
    // not getting on: back off and try again, and at last ask to be put further along
    if (p.v > .7 || wait === 'red') this.still = 0; else this.still += dt; if (nav.left < this.best - 5) { this.best = nav.left; this.lag = 0; } else if ((this.lag += dt) > 40) { this.clear(); this.best = nav.left; o.help = true; return o; }
    o.why = why || wait; if (this.still > (wait === 'car' ? 25 : 3.5)) { this.still = 0; this.calm = 0; if (wait === 'car' || ++this.tries > 2) { this.clear(); o.help = true; } else this.back = 1.8; }
    return o;
  }
}
