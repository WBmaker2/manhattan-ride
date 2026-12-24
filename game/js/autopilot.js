// Drives along the guided path: picks a lane, keeps its distance, stops at red lights and slows for bends.
import { at } from './data.js';
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export class Autopilot {
  constructor(world) { this.w = world; this.pace = 1; /* times the usual speed, as set by the rider */ this.out = { pedal: 0, brake: 0, steer: 0, sprint: false }; this.clear(); }
  /** Forgets the lane and the waiting times: for a new leg, or after someone else has steered. */
  clear() { this.lane = null; this.think = 0; this.still = 0; this.back = 0; this.tries = 0; this.calm = 0; this.end = 1e9; this.best = 1e9; this.lag = 0; this.gave = false; }
  /** The point d metres on from the rider's place on the path, the direction there and, on a bridge, the height. */
  ahead(P, i, d) {
    let a = 0; const y = (A, B, t) => A[2] === undefined || B[2] === undefined ? undefined : A[2] + (B[2] - A[2]) * t;
    for (; i < P.length - 1; i++) { const dx = P[i + 1][0] - P[i][0], dz = P[i + 1][1] - P[i][1], l = Math.hypot(dx, dz); if (l < .05) continue; if (a + l >= d || i === P.length - 2) { const t = Math.min(1, (d - a) / l); return [P[i][0] + dx * t, P[i][1] + dz * t, dx / l, dz / l, y(P[i], P[i + 1], t)]; } a += l; }
    const e = P[P.length - 1]; return [e[0], e[1], 0, 0, e[2]];
  }
  /** Whether a lane is clear of walls and the waterfront from end to end. Looked up once per street and vehicle. */
  open(e, l, ride) {
    const m = e.free ||= new Map(), k = ride.R * 1000 + l.o; let v = m.get(k); if (v !== undefined) return v; v = true; const o = [];
    for (let s = 0; v && s <= e.L; s += 1.5) { at(e, s, o); const x = o[0] - o[3] * l.o, z = o[1] + o[2] * l.o; for (const [ax, az, bx, bz] of this.w.walls(x, z)) { const ex = bx - ax, ez = bz - az, t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))); if (Math.hypot(x - ax - ex * t, z - az - ez * t) < ride.R + .1) { v = false; break; } } if (v) for (const [cx, cz] of this.w.cols || []) if (Math.abs(cx - x) < 4 && Math.hypot(x - cx, z - cz) < ride.hw + .65) { v = false; break; } }
    m.set(k, v); return v;
  }
  /** Moves a point of the path into a lane that runs the same way. Paths and bridges have none. */
  inLane(T, p, traffic) {
    if (p.way || T[4] !== undefined || !T[2] && !T[3]) return T; const b = this.w.nearestEdge(T[0], T[1], e => e.k >= 1 && e.k <= 6, 7); if (!b) return T; const o = at(b.e, b.s, []), c = o[2] * T[2] + o[3] * T[3]; if (Math.abs(c) < .8) return T;
    const d = c > 0 ? 1 : -1, all = traffic.lay(b.e).lanes.filter(l => (b.e.ow || l.d) === d), open = all.filter(l => this.open(b.e, l, p.ride)), L = open.length ? open : all; if (!L.length) return T; const pos = l => [o[0] - o[3] * l.o, o[1] + o[2] * l.o];
    if (!this.lane || this.lane.name !== b.e.name || this.lane.d !== d || this.think <= 0) {
      this.think = 1.2; const hx = T[2], hz = T[3], cost = l => { const [x, z] = pos(l), side = Math.abs((p.x - x) * -hz + (p.z - z) * hx); let c = side * (this.lane ? 1 : .6); if (!p.ride.motor) c -= l.o * d * 1.5; for (const k of traffic.cars) { const f = (k.x - p.x) * hx + (k.z - p.z) * hz; if (f > -4 && f < 38 && Math.abs((k.x - x) * -hz + (k.z - z) * hx) < 1.6) c += k.v < p.v - 1 || k.v < 2 ? 5 : 2; } return c; };
      let best = L[0], m = 1e9; for (const l of L) { const c = cost(l) - (this.lane && this.lane.name === b.e.name && Math.abs(l.o - this.lane.o) < .6 ? 1.5 : 0); if (c < m) { m = c; best = l; } } this.lane = { name: b.e.name, d, o: best.o };
    }
    const l = L.reduce((a, b) => Math.abs(b.o - this.lane.o) < Math.abs(a.o - this.lane.o) ? b : a); return [...pos(l), T[2], T[3], undefined];
  }
  /** Moves the aim away from parked cars that reach into the lane. */
  clearOf(T, p, parked) {
    if (p.way || !T[2] && !T[3]) return; let push = 0; const m = p.ride.hw + .6, far = 7 + p.v * 1.6;
    for (const c of parked) { const x = c.x - p.x, z = c.z - p.z, f = x * T[2] + z * T[3]; if (f < -1 || f > far) continue; const l = (c.x - T[0]) * -T[3] + (c.z - T[1]) * T[2], al = Math.abs(Math.sin(c.r) * T[2] + Math.cos(c.r) * T[3]), w = m + c.hw * al + c.hl * (1 - al); if (al > .7 && Math.abs(l) < w) { const q = l > 0 ? l - w : l + w; if (Math.abs(q) > Math.abs(push)) push = q; } }
    if (push) { push = clamp(push, -2.6, 2.6); T[0] += -T[3] * push; T[1] += T[2] * push; }
  }
  /** Fastest speed that still leaves room to stop for v0 at g metres. */
  room(g, v0, b) { return Math.sqrt(v0 * v0 + 2 * b * Math.max(0, g)); }
  step(dt, p, nav, traffic) {
    const o = this.out, P = nav.path, C = p.ride, K = this.pace, G = 1 + Math.max(0, K - 1) * .4, B = (C.motor ? 4.2 : 2.6) * G; /* going faster also means braking and bending harder */ o.push = K; o.pedal = o.brake = 0; o.sprint = false; this.think -= dt; this.calm += dt; if (this.calm > 40) this.tries = 0;
    if (this.back > 0) { this.back -= dt; if (p.v > .1) o.brake = 1; else { o.brake = .6; o.steer = -this.turn; } return o; }
    // steering: a circle through a point some way ahead
    const lost = this.lag > 7 && p.v > .7, A = this.ahead(P, nav.i, lost ? 7 : clamp(4.5 + p.v * .8, 6, 36)), T = lost ? A : this.inLane(A, p, traffic); /* going round in circles: forget the lanes and make for the path itself */ this.clearOf(T, p, traffic.parked); const dx = T[0] - p.x, dz = T[1] - p.z, D = Math.max(3, Math.hypot(dx, dz)), e = wrap(Math.atan2(-dx, -dz) - p.h), lim = Math.min(C.lim, Math.atan(C.grip / Math.max(2.2, p.v * p.v) * C.wb));
    const want = clamp(Math.atan(2 * (Math.abs(e) > 1.57 ? Math.sign(e) : Math.sin(e)) / D * C.wb) / lim, -1, 1); o.steer += (want - o.steer) * Math.min(1, dt * 10); this.turn = Math.sign(e) || 1;
    // speed: the kind of street, the bends and lights ahead, then whatever is in the way
    const c = nav.guide.c, n0 = Math.min(nav.i, P.length - 2), sx = P[n0 + 1][0] - P[n0][0], sz = P[n0 + 1][1] - P[n0][1], off = ((p.x - P[n0][0]) * sx + (p.z - P[n0][1]) * sz) / (Math.hypot(sx, sz) || 1), gap = j => c[j] - c[n0] - off;
    const pace = e => !C.motor ? K === 1 ? 99 : 6.8 * K : Math.min(C.max - 1, K * (!e ? 13 : e.br ? 13 : e.k === 1 ? 23 : e.k === 2 ? 21 : e.k === 3 ? 18 : e.k <= 5 ? 13 : 8)); let v = pace(P[n0].e || P[n0 + 1].e), why = '', wait = '', need = 0;
    if (p.way && Math.hypot(p.x - p.way.br.end[0], p.z - p.way.br.end[1]) < 26) v = Math.min(v, nav.y === undefined ? 2.4 : 5); // round the far plaza at a walk
    const slow = (g, v0, b) => { const q = this.room(g, v0, b); if (p.v > q - .4 && p.v > v0) need = Math.max(need, (p.v * p.v - v0 * v0) / 2 / Math.max(.4, g)); if (q < v) { v = q; return true; } return false; };
    const far = 12 + p.v * p.v / 5; let lit = !!p.way;
    for (let i = n0; i < P.length - 1; i++) {
      const g = gap(i); if (g > far) break; const x = P[i + 1][0] - P[i][0], z = P[i + 1][1] - P[i][1], l = Math.hypot(x, z), E = P[i].in;
      if (E && !lit && i > n0 - 1 && this.w.city.sig[P[i].n] && E.L > 24 && nav.left > g + 6) { const h = i ? Math.atan2(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) : 0, q = g - Math.min((E.b === P[i].n ? E.tb : E.ta) || 0, E.L * .4) - C.hl - 3.2; if (i && q > -1) { const s = traffic.signal(P[i].n, Math.sin(h), Math.cos(h)); if (s === 0 || s === 1 && q > p.v * p.v / (2 * B)) { lit = true; if (q < .8) { v = 0; need = Math.max(need, B); wait = 'red'; } else if (slow(q - .5, 0, B) && q < 9) wait = 'red'; } } }
      if (l < .5) continue; if (P[i + 1].e && g > 0) slow(g, pace(P[i + 1].e), 2.6 * G);
      let j = i + 1, s = 0; while (j < P.length - 1 && s < 14) { s += Math.hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]); j++; } const t = s > 4 ? Math.abs(wrap(Math.atan2(P[j][0] - P[i + 1][0], P[j][1] - P[i + 1][1]) - Math.atan2(x, z))) : 0; if (t > .1) slow(gap(i + 1) - 7, Math.sqrt((C.motor ? 4 : 2.8) * Math.min(1.5, G) * 14 / t), 3 * G);
    }
    if (Math.abs(e) > .7) v = Math.min(v, Math.abs(e) > 1.4 ? p.way ? 1.8 : 2.6 : p.way ? 2.8 : 4.5); this.end = nav.left; if (nav.left < 90 && slow(nav.left - nav.r + 2, 3.5, B * .7)) why = 'end';
    const hx = -Math.sin(p.h), hz = -Math.cos(p.h);
    if (!p.way) {
      const seen = 8 + p.v * 2.8, bow = Math.tan(p.steer) / C.wb, side = f => { const a = Math.min(Math.max(f, 0), 14); return bow * a * (a / 2 + Math.max(0, f - a)); }; /* how far the present curve has gone sideways f metres on */ for (const c of traffic.cars) {
        const x = c.x - p.x, z = c.z - p.z, f = x * hx + z * hz, al = -Math.sin(c.r) * hx - Math.cos(c.r) * hz, cl = -Math.sin(c.r) * -hz - Math.cos(c.r) * hx, cross = Math.abs(al) < .6, l0 = x * -hz + z * hx, l = l0 + side(f), fr = C.hl + (cross ? c.hw : c.hl), wd = C.hw + (cross ? c.hl : c.hw) + .35;
        if (f > 0 && f < seen && (Math.abs(l) < wd || Math.abs(l0) < wd - .2 && f < fr + p.v * .7)) { const g = f - fr; if (g < 1.6) { const q = Math.max(0, c.v * al - .5); if (q < v) { v = q; need = Math.max(need, g < .5 ? 9 : 5); } if (c.v < 1) wait ||= 'car'; } else if (slow(g - 2 - p.v * .15, Math.max(0, c.v * al) * .75, B) && g < 7 && c.v < 1) wait ||= 'car'; continue; }
        // someone about to cross in front, or to pull into this lane
        if (c.v > 1 && f > -4 && f < seen + 12 && l * cl < 0) for (let t = .3; t < 2.8; t += .25) { const F = f + (c.v * al - p.v) * t, l1 = l + c.v * cl * t; if (Math.abs(l1) < wd && Math.abs(F) < fr + .8) { const g = f + c.v * al * t - fr - 1.6; if (g > .5) slow(g, Math.max(0, c.v * al), B * 1.2); else if (f > fr * .5) { v = Math.min(v, 1); need = Math.max(need, 6); } break; } }
      }
      for (const c of traffic.parked) { const x = c.x - p.x, z = c.z - p.z, f = x * hx + z * hz; if (f < 0 || f > seen) continue; const al = Math.abs(Math.sin(c.r) * hx + Math.cos(c.r) * hz), l = Math.abs(x * -hz + z * hx + side(f)); if (l < C.hw + c.hw * al + c.hl * (1 - al) + .3) slow(f - C.hl - c.hl - .6, 1.6, B); }
      for (const c of traffic.peds) { const x = c.x - p.x, z = c.z - p.z, f = x * hx + z * hz; if (f < 0 || f > seen || Math.abs(x * -hz + z * hx + side(f)) > C.hw + .45) continue; if (f < C.hl + 1.2) { v = Math.min(v, .9); need = Math.max(need, 5); } else slow(f - C.hl - 1, 1.4, B); }
    }
    // the brakes are only pressed as hard as the nearest reason asks for
    const over = p.v - v; if (over > .1 && p.v > .12) o.brake = clamp((Math.max(Math.min(over * 1.4, 3.4 * G), Math.min(need, 9)) - .5) / (C.brake || 6.2), .03, 1); else if (v < .3) o.brake = .2 * (p.v > .12); else if (over < 0) o.pedal = C.motor ? clamp(-over * .4 + .1, 0, 1) : clamp(-over * 1.2, 0, 1); if (C.motor && K > 1 && over < 0) o.sprint = v > C.top - 1 || over < -4;
    // not getting on: back off and try again, and at last ask to be put further along
    if (p.v > .7 || wait === 'red') this.still = 0; else this.still += dt; if (nav.left < this.best - 5) { this.best = nav.left; this.lag = 0; } else if ((this.lag += dt * (wait ? .5 : 1)) > 40) { this.clear(); this.best = nav.left; o.help = true; return o; }
    o.why = why || wait; if (wait === 'car' && this.still > 28 && !this.gave) { this.gave = true; this.still = 12; this.back = 2.2; this.lane = null; this.think = 0; return o; } if (p.v > 4) this.gave = false; if (this.still > (wait === 'car' ? 32 : 3.5)) { this.still = 0; this.calm = 0; if (wait === 'car' || ++this.tries > 2) { this.clear(); o.help = true; } else this.back = 1.8; }
    return o;
  }
}
