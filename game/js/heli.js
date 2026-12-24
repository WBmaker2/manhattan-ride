// How the helicopter flies: forgiving controls, a hover that holds by itself, soft contact with walls, landing on streets, lawns and roofs.
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const DIRS = Array.from({ length: 16 }, (_, i) => [Math.cos(i * Math.PI / 8), Math.sin(i * Math.PI / 8)]), REACH = [1.6, 3.1, 4.6];
export const CEILING = 700;
/** Edge of the flying area, in island coordinates (along and across the avenues). */
const RA = 28.9 * Math.PI / 180, RC = Math.cos(RA), RS = Math.sin(RA), AREA = [-3300, -13000, 3900, 10400];
/** One step of flight for a player on the helicopter. inp: {pedal, brake, steer, sprint, lift}. Returns how hard something was hit. */
export function fly(p, dt, inp) {
  const A = p.w.air, C = p.ride, lift = inp.lift || 0, moving = inp.pedal > .05 || inp.brake > .05; let hit = 0; p.sprint = !!inp.sprint && (inp.pedal > 0 || lift !== 0); p.way = null; p.grade = 0; p.rev = 0;
  const under = () => { let f = A.floor(p.x, p.z, p.y); for (const [a, b] of [[1.1, 1.6], [-1.1, 1.6], [1.1, -1.4], [-1.1, -1.4]]) { const s = Math.sin(p.h), c = Math.cos(p.h), q = A.floor(p.x + a * c + b * s, p.z - a * s + b * c, p.y); if (q < p.y + 1) f = Math.max(f, q); } return f; };
  let fl = under(); if (p.landed && (lift > .1 || moving)) { p.landed = false; p.rise = lift > .1 ? null : fl + 14; } if (Math.abs(lift) > .1 || p.y >= (p.rise ?? 0)) p.rise = null;
  p.rpm = p.rpm ?? 1; p.rpm += ((p.landed ? .55 : 1) - p.rpm) * Math.min(1, dt * .9); p.spin = ((p.spin || 0) + p.rpm * 24 * dt) % (Math.PI * 2);
  // turning, quicker in the hover
  p.steer += (inp.steer - p.steer) * Math.min(1, dt * 6); const want = p.landed ? 0 : p.steer * (1.35 - .55 * Math.min(1, p.v / C.top)); p.yaw = (p.yaw || 0) + (want - (p.yaw || 0)) * Math.min(1, dt * 4); p.h += p.yaw * dt;
  // speed along the nose; sideways drift dies out
  const fx = -Math.sin(p.h), fz = -Math.cos(p.h); let u = p.vx * fx + p.vz * fz, s = p.vx * -fz + p.vz * fx; const goal = p.landed || p.rise !== null && p.y < p.rise - 9 ? 0 : inp.pedal > .05 ? inp.pedal * (p.sprint ? C.max : C.top) : inp.brake > .05 ? -inp.brake * C.back : 0, rate = goal > u ? (p.sprint ? C.boost : C.acc) : inp.brake > .05 ? C.brake : 6.5, u0 = u;
  u += clamp((goal - u) * 1.1, -rate, rate) * dt; s *= Math.exp(-1.5 * dt); if (Math.abs(u) < .05 && !goal) u = 0; const push = (u - u0) / dt;
  p.vx = u * fx - s * fz; p.vz = u * fz + s * fx;
  // climbing and sinking; the sink slows down close to whatever is below
  const gap = p.y - fl; let vy = lift * (p.sprint ? 17 : 10); if (p.rise != null) vy = clamp((p.rise - p.y) * .9 + .6, 0, 7); if (vy < 0) vy = Math.max(vy, -(1.1 + Math.max(0, gap) * .75)); if (p.y > CEILING - 12) vy = Math.min(vy, (CEILING - p.y) * .8); if (p.landed) vy = 0;
  p.vy += (vy - p.vy) * Math.min(1, dt * 2.8); const y0 = p.y; p.y += p.vy * dt;
  // move, then keep the rotor out of walls
  const ox = p.x, oz = p.z; let nx = ox + p.vx * dt, nz = oz + p.vz * dt; if (!p.landed) for (let it = 0; it < 2; it++) {
    let sx = 0, sz = 0, pen = 0; const b = p.y + .5; for (const [a, c] of DIRS) for (let i = 0; i < 3; i++) if (A.hit(nx + a * REACH[i], nz + c * REACH[i], b, 3)) { const d = C.R + 1.2 - REACH[i]; sx -= a * d; sz -= c * d; pen = Math.max(pen, d); break; }
    const l = Math.hypot(sx, sz); if (l < .3) break; sx /= l; sz /= l; nx += sx * Math.min(pen, .8); nz += sz * Math.min(pen, .8); const vn = p.vx * sx + p.vz * sz; if (vn < 0) { hit = Math.max(hit, -vn); p.vx -= sx * vn * 1.15; p.vz -= sz * vn * 1.15; }
  }
  if (!p.landed && A.hit(nx, nz, p.y + 1, 2)) { nx = ox; nz = oz; hit = Math.max(hit, p.v); p.vx *= -.2; p.vz *= -.2; if (A.hit(ox, oz, p.y + 1, 2)) p.y = Math.min(y0 + dt * 8, CEILING); }
  { const a = nx * RC + nz * RS, b = -nx * RS + nz * RC, ia = clamp(a, AREA[0], AREA[2]), ib = clamp(b, AREA[1], AREA[3]); p.edge = a !== ia || b !== ib; if (p.edge) { nx = ia * RC - ib * RS; nz = ia * RS + ib * RC; p.vx *= .9; p.vz *= .9; } }
  p.x = nx; p.z = nz; fl = under(); const over = A.roof(nx, nz, p.y); if (p.y + 3.6 > over) { p.y = Math.max(fl, over - 3.6); p.vy = Math.min(0, p.vy); }
  const wet = !A.land(nx, nz) && fl <= 2.41; if (p.y <= fl + .02) { if (p.vy < -3) hit = Math.max(hit, -p.vy); p.y = fl; p.vy = Math.max(0, p.vy); if (!wet && lift <= .1 && !moving && p.rise === null && Math.hypot(p.vx, p.vz) < 2.5) { if (!p.landed) p.down = 1; p.landed = true; } } p.wet = wet && gap < 1 && lift < 0; if (p.landed) { p.vx *= Math.exp(-6 * dt); p.vz *= Math.exp(-6 * dt); p.y = fl; }
  p.floor = fl; p.alt = p.y - fl; p.v = Math.hypot(p.vx, p.vz); p.dist += Math.hypot(nx - ox, nz - oz); p.thr = p.landed ? 0 : .5 + clamp(p.vy / 10, -.3, .3) + (p.sprint ? .2 : 0);
  // the body leans the way it is being driven
  const calm = Math.min(1, p.alt / 3), k = Math.min(1, dt * 3.2); p.pitch += (clamp(-push * .026 - u * .0022, -.34, .3) * calm - p.pitch) * k; p.lean += (clamp(p.yaw * (.10 + p.v * .011) - s * .02, -.55, .55) * calm - p.lean) * k; if (hit > 3) p.shake = Math.min(1, hit / 9); p.pose(dt); return hit;
}
/** Where to hover for a good look at a landmark: near the way we come from, above the roofs around, with nothing in between. */
export function viewpoint(A, place, x, z) {
  const [X, Z, H] = place.look, g = A.land(X, Z) ? 12 : 0, a0 = Math.atan2(z - Z, x - X), aim = g + H * .55, R = clamp(H * .85 + 55, 80, 330); let best = null, bc = 1e9;
  for (let i = 0; i < 16; i++) for (const r of [R, R * .7]) for (const up of [0, 45, 100, 170]) {
    const a = a0 + i * Math.PI / 8, sx = X + Math.cos(a) * r, sz = Z + Math.sin(a) * r, y = Math.max(g + clamp(H * .8, 38, 400) + up, A.around(sx, sz, 16) + 14), dy = y - aim; let block = 0; for (let t = .06; t < .8; t += .06) if (A.top(sx + (X - sx) * t, sz + (Z - sz) * t) > y - dy * t - 2) block++;
    const c = block * 60 + Math.abs(wrap(a - a0)) * 14 + (y - g) * .22 + (r === R ? 0 : 6) + Math.max(0, dy / r - 1.1) * 90; if (c < bc) { bc = c; best = { x: sx, z: sz, y, block }; }
  }
  return best;
}
/** Flies the tour by itself: looks at the roofs ahead, climbs in good time, and circles slowly at each landmark. */
export class AirPilot {
  constructor(world) { this.w = world; this.pace = 1; this.out = { pedal: 0, brake: 0, steer: 0, sprint: false, lift: 0 }; this.clear(); }
  clear() { this.look = 0; this.need = 0; this.side = 0; this.still = 0; }
  /** Height that clears everything within the next stretch, and the speed that leaves time to climb to it. */
  scan(p, x, z, D, n = 460) { const A = this.w.air, dx = (x - p.x) / (D || 1), dz = (z - p.z) / (D || 1); let need = 0, v = 99; for (let s = 0; s < Math.min(D, n); s += 3) { let t = 0; for (let l = -8; l <= 8; l += 2) t = Math.max(t, A.top(p.x + dx * s - dz * l, p.z + dz * s + dx * l)); t += 16; /* close enough together not to miss a spire */ if (t > need) need = t; const q = t - 9 - p.y; if (q > 0) v = Math.min(v, Math.max(0, s - 22) * 8 / q); } this.need = need; this.vmax = v; }
  hold(p, y) { return clamp((y - p.y) * .16 - p.vy * .05, -1, 1); }
  step(dt, p, nav) {
    const o = this.out, dx = nav.x - p.x, dz = nav.z - p.z, D = Math.hypot(dx, dz); o.help = false; if ((this.look -= dt) <= 0) { this.look = .2; this.scan(p, nav.x, nav.z, D); }
    const e = wrap(Math.atan2(-dx, -dz) - p.h), y = D < 260 ? Math.max(nav.alt, this.need) : Math.max(this.need, nav.alt * .6, 60); o.steer = D < 8 ? 0 : clamp(e * 1.6 - (p.yaw || 0) * .25, -1, 1); o.lift = p.landed ? 1 : this.hold(p, y); o.sprint = false;
    const top = Math.min(p.ride.max, p.ride.top * this.pace), full = top > p.ride.top ? p.ride.max : p.ride.top, off = Math.abs(e), v = Math.min(this.vmax, off > .9 ? 0 : off > .35 ? 4 : top, Math.sqrt(2 * 5 * Math.max(0, D - 10)) + 2), fx = -Math.sin(p.h), fz = -Math.cos(p.h), u = p.vx * fx + p.vz * fz; o.sprint = full > p.ride.top; o.pedal = clamp(v / full, 0, 1); o.brake = u > v + 3 ? .02 : 0; if (u > v + 1.5) o.pedal = 0; this.wary(p); return o;
  }
  /** Round and round the landmark, slowly, nose along the circle. */
  circle(dt, p, at, calm) {
    const o = this.out; o.sprint = false; o.brake = 0; if (!at) { o.pedal = o.steer = 0; o.lift = 0; return o; } const [X, Z] = at.look, rx = p.x - X, rz = p.z - Z, r = Math.hypot(rx, rz) || 1; if (!this.side) { const h = [-Math.sin(p.h), -Math.cos(p.h)]; this.side = h[0] * -rz + h[1] * rx > 0 ? 1 : -1; this.r = clamp(r, 60, 340); this.y = p.y; }
    if ((this.look -= dt) <= 0) { this.look = .3; let m = 0; for (let q = 0; q < 12; q++) { const a = Math.atan2(rz, rx) + this.side * q * 9 / this.r; m = Math.max(m, this.w.air.around(X + Math.cos(a) * this.r, Z + Math.sin(a) * this.r, 8)); } this.y = Math.max(this.y, m + 14); }
    const k = clamp((r - this.r) / 40, -.5, .5), tx = (-rz / r) * this.side - rx / r * k, tz = (rx / r) * this.side - rz / r * k, e = wrap(Math.atan2(-tx, -tz) - p.h); o.steer = calm ? 0 : clamp(e * 1.5 - (p.yaw || 0) * .25, -1, 1); o.pedal = calm || p.y < this.y - 10 || Math.abs(e) > 1.2 ? 0 : 11 / p.ride.top; o.lift = this.hold(p, this.y); this.wary(p); return o;
  }
  /** Something as high as we are where we are drifting: stop there and climb. */
  wary(p) { if (p.v < 1) return; const A = this.w.air, x = p.vx / p.v, z = p.vz / p.v; for (let s = 7; s < 14 + p.v * 1.6; s += 5) if (A.top(p.x + x * s, p.z + z * s) > p.y - 4) { this.out.pedal = 0; this.out.brake = .06; this.out.lift = Math.max(this.out.lift, .8); return; } }
}
