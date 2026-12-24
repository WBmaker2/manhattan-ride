// Makes the bridges ridable: adds a bike lane edge per bridge to the street graph, and builds lane, rails, plaza and traffic on the deck.
import * as THREE from 'three';
import { BRIDGES, PLAZA, fromBridge } from './bridges.js';
import { dec, C } from './data.js';
const STEP = 5;
const cross = (ax, az, bx, bz, w) => { const rx = bx - ax, rz = bz - az, sx = w[2] - w[0], sz = w[3] - w[1], d = rx * sz - rz * sx; if (Math.abs(d) < 1e-9) return false; const u = ((w[0] - ax) * sz - (w[1] - az) * sx) / d, v = ((w[0] - ax) * rz - (w[1] - az) * rx) / d; return u >= 0 && u <= 1 && v >= 0 && v <= 1; };
/** Adds one node and one edge per bridge. Must run before the spatial index is built. */
export function joinBridges(world) {
  const { edges, adj, gh, city } = world; let nodes = Array.from(world.nodes); world.ways = [];
  const wallsNear = (x, z) => { const o = []; for (let i = Math.floor((x - 260) / C); i <= Math.floor((x + 260) / C); i++) for (let j = Math.floor((z - 260) / C); j <= Math.floor((z + 260) / C); j++) for (const b of city.chunks[i + ',' + j]?.b || []) if (b[2] < 28) for (const r of b[9].map(dec)) for (let q = 0; q < r.length; q += 2) { const u = (q + 2) % r.length; o.push([r[q] + i * C, r[q + 1] + j * C, r[u] + i * C, r[u + 1] + j * C]); } return o; };
  for (const b of BRIDGES) {
    const [ex, ez] = fromBridge(b, b.nearS, b.lane), W = wallsNear(ex, ez); let J = -1, bd = 1e9;
    for (const e of edges) if (e.k >= 2 && e.k <= 6 && !e.iso) for (const n of [e.a, e.b]) { const x = nodes[2 * n], z = nodes[2 * n + 1], d = Math.hypot(x - ex, z - ez); if (d > 240 || d > bd) continue; const back = ((x - ex) * b.d[0] + (z - ez) * b.d[1]) * b.man < -6; if (back || W.some(w => cross(x, z, ex, ez, w))) continue; bd = d; J = n; }
    if (J < 0) continue;
    const jx = nodes[2 * J], jz = nodes[2 * J + 1], raw = [], jy = gh(jx, jz), top = s => b.top(s), ny = Math.max(top(b.nearS), gh(ex, ez) + .08);
    for (let d = 0; d < bd; d += STEP) { const t = d / bd, x = jx + (ex - jx) * t, z = jz + (ez - jz) * t; raw.push([x, z, Math.max(jy + (ny - jy) * t, gh(x, z) + .05 * Math.min(1, t * 9))]); }
    const L = Math.abs(b.farS - b.nearS), dir = -b.man; for (let d = 0; d <= L; d += STEP) { const s = b.nearS + dir * d, [x, z] = fromBridge(b, s, b.lane); raw.push([x, z, Math.max(top(s) + .03, gh(x, z) * (d < 260 ? 1 : 0) + .08)]); }
    const end = fromBridge(b, b.farS + dir * PLAZA, b.lane), fy = raw[raw.length - 1][2]; for (let d = STEP; d <= PLAZA; d += STEP) { const [x, z] = fromBridge(b, b.farS + dir * d, b.lane); raw.push([x, z, fy]); }
    const lo = raw.map(p => p[2]); for (let q = 0; q < 14; q++) for (let i = 1; i < raw.length - 1; i++) if (raw[i][2] <= lo[i] + .8) raw[i][2] = Math.max(lo[i], (raw[i - 1][2] + raw[i][2] * 2 + raw[i + 1][2]) / 4);
    const p = new Float32Array(raw.length * 2), y = new Float32Array(raw.length), c = new Float32Array(raw.length); raw.forEach((q, i) => { p[2 * i] = q[0]; p[2 * i + 1] = q[1]; y[i] = q[2]; if (i) c[i] = c[i - 1] + Math.hypot(q[0] - raw[i - 1][0], q[1] - raw[i - 1][1]); });
    const n = nodes.length / 2; nodes.push(raw[raw.length - 1][0], raw[raw.length - 1][1]); adj.push([]); const e = { id: edges.length, a: J, b: n, k: 8, w: b.half, ow: 0, n: -1, name: b.name, ta: 0, tb: 0, dual: 0, p, c, y, L: c[c.length - 1], br: b }; edges.push(e); adj[J].push([e, 0]); adj[n].push([e, 1]);
    e.join = bd; b.edge = e; b.end = [end[0], end[1], fy]; world.ways.push(e);
  }
  world.nodes = Float32Array.from(nodes);
}
/** Nearest point on a bridge lane: distance along, signed offset to the right, height, slope and heading. */
export function onWay(e, x, z) {
  const { p, c, y } = e; let bd = 1e9, o = null; for (let i = 1; i < c.length; i++) { const ax = p[2 * i - 2], az = p[2 * i - 1], dx = p[2 * i] - ax, dz = p[2 * i + 1] - az, l = c[i] - c[i - 1]; if (Math.abs(ax - x) + Math.abs(az - z) > 60) continue; const t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (l * l))), qx = x - ax - dx * t, qz = z - az - dz * t, d = Math.hypot(qx, qz); if (d < bd) { bd = d; o = { s: c[i - 1] + t * l, d, o: (qx * -dz + qz * dx) / l, y: y[i - 1] + (y[i] - y[i - 1]) * t, tx: dx / l, tz: dz / l, i }; } } return o;
}
export const wayY = (e, s) => { let i = Math.min(e.c.length - 1, Math.max(1, Math.ceil(s / STEP))); while (i > 1 && e.c[i - 1] > s) i--; while (i < e.c.length - 1 && e.c[i] < s) i++; const t = Math.min(1, Math.max(0, (s - e.c[i - 1]) / (e.c[i] - e.c[i - 1]))); return e.y[i - 1] + (e.y[i] - e.y[i - 1]) * t; };
/** Side limits at distance s: wide open at the street, then between the rails, then the round plaza. */
export function room(e, s) { const w = e.br.half; if (s < 14) return 4.5; if (s < 40) return 4.5 + (w - 4.5) * (s - 14) / 26; return w; }
/** Lane surface, rails, barrier, plaza, and a slow stream of cars on the deck. */
export class BridgeView {
  constructor(world, scene) {
    this.w = world; this.cars = []; this.t = 0; const P = [], Cc = [], X = [], quad = (a, b, c, d, col) => { const k = P.length / 3; P.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) Cc.push(...col); X.push(k, k + 1, k + 2, k, k + 2, k + 3); }, G = [.045, .16, .07], W = [.62, .61, .56], K = [.30, .29, .27], S = [.10, .11, .12], Y = [.55, .33, .03];
    const box = (x, y, z, w, h, d, r, col) => { const cs = Math.cos(r), sn = Math.sin(r), q = (u, v, t) => [x + u * w / 2 * cs + t * d / 2 * sn, y + v * h, z - u * w / 2 * sn + t * d / 2 * cs]; quad(q(-1, 0, 1), q(1, 0, 1), q(1, 1, 1), q(-1, 1, 1), col); quad(q(1, 0, -1), q(-1, 0, -1), q(-1, 1, -1), q(1, 1, -1), col); quad(q(1, 0, 1), q(1, 0, -1), q(1, 1, -1), q(1, 1, 1), col); quad(q(-1, 0, -1), q(-1, 0, 1), q(-1, 1, 1), q(-1, 1, -1), col); quad(q(-1, 1, 1), q(1, 1, 1), q(1, 1, -1), q(-1, 1, -1), col); };
    for (const e of world.ways) {
      const b = e.br, at = (i, o, dy) => { const j = Math.min(e.c.length - 1, i + 1), h = Math.max(0, i - 1), dx = e.p[2 * j] - e.p[2 * h], dz = e.p[2 * j + 1] - e.p[2 * h + 1], l = Math.hypot(dx, dz) || 1; return [e.p[2 * i] - dz / l * o, e.y[i] + dy, e.p[2 * i + 1] + dx / l * o]; }, last = e.c.findIndex(v => v > e.L - PLAZA - .5);
      for (let i = 0; i < last; i++) {
        const s = e.c[i], r = room(e, s), r2 = room(e, e.c[i + 1]), strip = (o0, o1, dy, col, q0 = o0, q1 = o1) => quad(at(i, o0, dy), at(i, o1, dy), at(i + 1, q1, dy), at(i + 1, q0, dy), col);
        strip(-r - .35, r + .35, .0, K, -r2 - .35, r2 + .35); if (s > 10) { strip(-1.45, 1.45, .02, G); for (const o of [-1.5, 1.5]) strip(o - .06, o + .06, .03, W); if (i % 2) strip(-.06, .06, .032, Y); }
        if (s < 14) continue; const side = (o, q, h, col, lo = 0) => quad(at(i, o, lo), at(i + 1, q, lo), at(i + 1, q, h), at(i, o, h), col), R = r + .45, R2 = r2 + .45, g0 = world.gh(e.p[2 * i], e.p[2 * i + 1]);
        for (const sg of [-1, 1]) { side(sg * R, sg * R2, .82, K, s < e.join + 6 ? Math.min(0, g0 - e.y[i] - 1) : -.4); side(sg * (R + .22), sg * (R2 + .22), .82, K, s < e.join + 6 ? Math.min(0, g0 - e.y[i] - 1) : -.4); quad(at(i, sg * R, .82), at(i + 1, sg * R2, .82), at(i + 1, sg * (R2 + .22), .82), at(i, sg * (R + .22), .82), K); for (const h of [1.05, 1.3]) side(sg * (R + .1), sg * (R2 + .1), h + .045, S, h); const a = at(i, sg * (R + .1), .8); box(a[0], a[1], a[2], .06, .56, .06, 0, S); }
      }
      // plaza at the far end
      const [cx, cz, cy] = b.end, lo = b.name.startsWith('George') ? -2 : 2.4, N = 40, ring = (r, y) => Array.from({ length: N }, (_, i) => [cx + Math.cos(i / N * 6.2832) * r, y, cz + Math.sin(i / N * 6.2832) * r]), o = ring(PLAZA + 1.2, cy + .01), m = ring(PLAZA * .62, cy + .02), low = ring(PLAZA + (cy > 20 ? 26 : 2.5), lo);
      for (let i = 0; i < N; i++) { const j = (i + 1) % N; quad(o[i], o[j], m[j], m[i], i % 2 ? [.40, .37, .32] : [.36, .33, .29]); quad(m[i], m[j], [cx, cy + .02, cz], [cx, cy + .02, cz], [.27, .25, .23]); quad(low[i], low[j], o[j], o[i], cy > 20 ? [.17 + .05 * (i % 3), .14 + .035 * (i % 4), .11] : K); const a = Math.atan2(o[i][2] - b.end[1], o[i][0] - b.end[0]), hx = fromBridge(b, b.farS, b.lane), da = Math.abs(Math.atan2(Math.sin(a - Math.atan2(hx[1] - cz, hx[0] - cx)), Math.cos(a - Math.atan2(hx[1] - cz, hx[0] - cx)))); if (da < .2) continue; const q = [o[i][0], cy, o[i][2]], q2 = [o[j][0], cy, o[j][2]]; quad(q, q2, [q2[0], cy + .9, q2[2]], [q[0], cy + .9, q[2]], K); quad([q[0], cy + 1.1, q[2]], [q2[0], cy + 1.1, q2[2]], [q2[0], cy + 1.16, q2[2]], [q[0], cy + 1.16, q[2]], S); }
      for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283 + .5, x = cx + Math.cos(a) * PLAZA * .72, z = cz + Math.sin(a) * PLAZA * .72; box(x, cy, z, 2.2, .46, .6, -a + Math.PI / 2, [.22, .12, .06]); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3)); g.setIndex(X); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -6 })); m.castShadow = m.receiveShadow = true; scene.add(m); this.mesh = m;
    this.trees = world.ways.flatMap(e => { const [cx, cz, cy] = e.br.end; return Array.from({ length: 5 }, (_, i) => { const a = i / 5 * 6.283 + 1.1; return [cx + Math.cos(a) * PLAZA * .86, cy, cz + Math.sin(a) * PLAZA * .86]; }); });
  }
  /** Cars keep to the deck lanes behind the barrier; they are only alive while the rider is on or near a bridge. */
  step(dt, p) {
    const e = this.w.ways.find(e => { const b = e.br, u = p.x - b.m[0], v = p.z - b.m[1], s = u * b.d[0] + v * b.d[1], o = -u * b.d[1] + v * b.d[0]; return s > b.s0 - 60 && s < b.s1 + 60 && Math.abs(o) < 160; }); if (!e) { this.cars.length = 0; this.e = null; return; }
    const b = e.br, lanes = b.w > 30 ? [-13, -9.4, -5.8, -2.2, 2.2, 5.8, 9.2] : b.w > 28 ? [-10.5, -6.8, -2.4, 2.4, 6.6] : [-9, -5.6, -2.2, 2.2, 5.4]; if (this.e !== e) { this.e = e; this.cars = []; for (const o of lanes) for (let s = b.s0 + Math.random() * 60; s < b.s1; s += 45 + Math.random() * 110) { const h = Math.random(); this.cars.push({ s, o, d: o > 0 ? 1 : -1, v: 11 + Math.random() * 3, ty: h < .22 ? 0 : h < .55 ? 1 : h < .88 ? 2 : 3, cl: [[.02, .02, .025], [.7, .7, .68], [.2, .21, .22], [.25, .02, .02], [.03, .06, .14]][Math.random() * 5 | 0], hl: 2.4 }); } }
    for (const c of this.cars) { c.s += c.v * c.d * dt; if (c.s > b.s1) c.s = b.s0; if (c.s < b.s0) c.s = b.s1; }
  }
  each(f) { const b = this.e?.br; if (!b) return; for (const c of this.cars) { const [x, z] = fromBridge(b, c.s, c.o), y = b.top(c.s), y1 = b.top(c.s + 2 * c.d), g = this.w.gh(x, z); if (g > y - .2) continue; f(c, x, y + .02, z, Math.atan2(-b.d[0] * c.d, -b.d[1] * c.d), Math.atan2(y1 - y, 2)); } }
}
