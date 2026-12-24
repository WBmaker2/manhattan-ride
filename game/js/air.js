// What fills the sky over the city: how high every roof, tower and bridge reaches, looked up in cells of two metres.
import { C, dec } from './data.js';
const S = 2, N = 32, T = S * N; // a tile is 64 m across
export const SEA = 0, HOVER = 2.4; // over water the helicopter stays this high
/** Marks the cells of a tile whose middle lies inside a set of rings. */
function fill(x0, z0, rings, f) {
  for (let j = 0; j < N; j++) { const z = z0 + (j + .5) * S, X = []; for (const r of rings) for (let i = 0, n = r.length; i < n; i += 2) { const k = (i + 2) % n, a = r[i + 1], b = r[k + 1]; if ((a > z) !== (b > z)) X.push(r[i] + (z - a) / (b - a) * (r[k] - r[i])); } X.sort((a, b) => a - b); for (let q = 0; q + 1 < X.length; q += 2) for (let i = Math.max(0, Math.ceil((X[q] - x0) / S - .5)); i < N && x0 + (i + .5) * S < X[q + 1]; i++) f(j * N + i); }
}
export class Airspace {
  constructor(world) {
    this.w = world; this.tiles = new Map(); const c = world.city; this.coast = c.coast.map(r => Float32Array.from(r, v => v / 10)); this.outer = c.outer.map(r => Float32Array.from(r));
    this.boxes = new Map(); for (const [x, z, w, d, h, a] of c.obox) { const r = Math.hypot(w, d) / 2, k = Math.floor(x / 256) + ',' + Math.floor(z / 256); (this.boxes.get(k) || this.boxes.set(k, []).get(k)).push([x, z, w / 2, d / 2, 4 + h, a / 100, r]); }
    this.things = []; const add = (o, bridge) => { const m = []; o.updateMatrixWorld(true); o.traverse(q => { if (q.isMesh) m.push(q); }); let b = null; for (const q of m) { q.geometry.computeBoundingBox(); const e = q.geometry.boundingBox.clone().applyMatrix4(q.matrixWorld); b = b ? b.union(e) : e; } if (b) this.things.push({ m, b, bridge, g: null }); };
    for (const [n, o] of Object.entries(world.lm)) add(o, /brooklyn|manhattan|williamsburg|queensboro|gwb/.test(n)); for (const h of world.hero) if (!h.det && h.name !== 'LM_xmas') add(h.G, false);
  }
  /** Heights of one landmark on its own grid, made from its triangles the first time someone comes near. */
  stamp(t) {
    const b = t.b, x0 = Math.floor(b.min.x / S) * S, z0 = Math.floor(b.min.z / S) * S, nx = Math.ceil((b.max.x - x0) / S) + 1, nz = Math.ceil((b.max.z - z0) / S) + 1, hi = new Float32Array(nx * nz).fill(-99), lo = t.bridge ? new Float32Array(nx * nz).fill(999) : null;
    for (const m of t.m) {
      const p = m.geometry.attributes.position, ix = m.geometry.index, e = m.matrixWorld.elements, n = ix ? ix.count : p.count, P = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); P[3 * i] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[3 * i + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[3 * i + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; }
      for (let q = 0; q < n; q += 3) {
        const a = 3 * (ix ? ix.getX(q) : q), c = 3 * (ix ? ix.getX(q + 1) : q + 1), d = 3 * (ix ? ix.getX(q + 2) : q + 2), ux = P[c] - P[a], uy = P[c + 1] - P[a + 1], uz = P[c + 2] - P[a + 2], vx = P[d] - P[a], vy = P[d + 1] - P[a + 1], vz = P[d + 2] - P[a + 2];
        // steps follow the size on the map, so that a tall flat wall does not cost more than its outline
        const nu = Math.max(1, Math.ceil(Math.hypot(ux, uz) / 1.5)), nv = Math.max(1, Math.ceil(Math.hypot(vx, vz) / 1.5)), k = Math.max(nu, nv);
        for (let i = 0; i <= k; i++) for (let j = 0; j <= k - i; j++) { const u = i / k, v = j / k, y = P[a + 1] + uy * u + vy * v, o = ((P[a + 2] + uz * u + vz * v - z0) / S | 0) * nx + ((P[a] + ux * u + vx * v - x0) / S | 0); if (y > hi[o]) hi[o] = y; if (lo && y < lo[o]) lo[o] = y; }
      }
    }
    t.g = { x0, z0, nx, nz, hi, lo };
  }
  tile(i, j) {
    const k = (i + 4096) * 8192 + j + 4096; let t = this.tiles.get(k); if (t) return t; const W = this.w, x0 = i * T, z0 = j * T, hi = new Float32Array(N * N).fill(SEA), land = new Uint8Array(N * N); t = { hi, land, blo: null, bhi: null }; const put = (o, y) => { if (y > hi[o]) hi[o] = y; };
    fill(x0, z0, this.outer, o => { hi[o] = 3.6; land[o] = 2; }); fill(x0, z0, this.coast, o => { land[o] = 1; }); if (x0 < -6250 || x0 > 7150) for (let o = 0; o < N * N; o++) { hi[o] = 3.6; land[o] = 2; }
    for (let o = 0; o < N * N; o++) if (land[o] === 1) hi[o] = W.gh(x0 + (o % N + .5) * S, z0 + ((o / N | 0) + .5) * S);
    for (let a = Math.floor((x0 - 60) / C); a <= Math.floor((x0 + T + 60) / C); a++) for (let b = Math.floor((z0 - 60) / C); b <= Math.floor((z0 + T + 60) / C); b++) {
      const ch = W.city.chunks[a + ',' + b]; if (!ch) continue; ch.air ||= ch.b.map(q => { const r = q[9].map(dec); let x1 = 1e9, z1 = 1e9, x2 = -1e9, z2 = -1e9; for (const g of r) for (let i = 0; i < g.length; i += 2) { g[i] += a * C; g[i + 1] += b * C; x1 = Math.min(x1, g[i]); x2 = Math.max(x2, g[i]); z1 = Math.min(z1, g[i + 1]); z2 = Math.max(z2, g[i + 1]); } return { r, y: (q[1] + q[3]) / 10, x1, z1, x2, z2 }; });
      for (const q of ch.air) if (q.x1 < x0 + T && q.x2 > x0 && q.z1 < z0 + T && q.z2 > z0) fill(x0, z0, q.r, o => put(o, q.y));
    }
    for (let a = Math.floor((x0 - 90) / 256); a <= Math.floor((x0 + T + 90) / 256); a++) for (let b = Math.floor((z0 - 90) / 256); b <= Math.floor((z0 + T + 90) / 256); b++) for (const [x, z, w, d, h, an, r] of this.boxes.get(a + ',' + b) || []) { if (x + r < x0 || x - r > x0 + T || z + r < z0 || z - r > z0 + T) continue; const c = Math.cos(an), s = Math.sin(an); fill(x0, z0, [[-w, -d, w, -d, w, d, -w, d].map((_, i, m) => i % 2 ? z + m[i - 1] * s + m[i] * c : x + m[i] * c - m[i + 1] * s)], o => put(o, h)); }
    for (const [, w, h, p] of W.city.decks) for (let i = 2; i < p.length; i += 2) { const ax = p[i - 2] / 10, az = p[i - 1] / 10, dx = p[i] / 10 - ax, dz = p[i + 1] / 10 - az; if (Math.max(ax, ax + dx) + w < x0 || Math.min(ax, ax + dx) - w > x0 + T || Math.max(az, az + dz) + w < z0 || Math.min(az, az + dz) - w > z0 + T) continue; const l = Math.hypot(dx, dz) || 1, nx = -dz / l * w, nz = dx / l * w; fill(x0, z0, [[ax + nx, az + nz, ax + dx + nx, az + dz + nz, ax + dx - nx, az + dz - nz, ax - nx, az - nz]], o => put(o, W.gh(ax, az) + h + 1)); }
    for (const q of this.things) { if (q.b.min.x > x0 + T || q.b.max.x < x0 || q.b.min.z > z0 + T || q.b.max.z < z0) continue; if (!q.g) this.stamp(q); const g = q.g; if (g.lo && !t.blo) { t.blo = new Float32Array(N * N).fill(999); t.bhi = new Float32Array(N * N).fill(-99); }
      for (let v = 0; v < N; v++) for (let u = 0; u < N; u++) { const a = (x0 - g.x0) / S + u, b = (z0 - g.z0) / S + v; if (a < 0 || b < 0 || a >= g.nx || b >= g.nz) continue; const y = g.hi[b * g.nx + a], o = v * N + u; if (y < -90) continue; if (g.lo) { t.bhi[o] = Math.max(t.bhi[o], y); t.blo[o] = Math.min(t.blo[o], g.lo[b * g.nx + a]); } else put(o, y); } }
    if (this.tiles.size > 3000) for (const q of this.tiles.keys()) { this.tiles.delete(q); if (this.tiles.size < 2400) break; } this.tiles.set(k, t); return t;
  }
  cell(x, z) { const i = Math.floor(x / T), j = Math.floor(z / T); this.o = Math.min(N - 1, (z - j * T) / S | 0) * N + Math.min(N - 1, (x - i * T) / S | 0); return this.tile(i, j); }
  /** The highest thing at a point. */
  top(x, z) { const t = this.cell(x, z); return t.bhi ? Math.max(t.hi[this.o], t.bhi[this.o]) : t.hi[this.o]; }
  /** 0 water, 1 the island, 2 the shores across the rivers. */
  land(x, z) { return this.cell(x, z).land[this.o]; }
  /** Is anything in the way of a body h metres tall whose underside is at y? */
  hit(x, z, y, h) { const t = this.cell(x, z), o = this.o; return t.hi[o] > y || t.bhi !== null && t.bhi[o] > y && t.blo[o] < y + h; }
  /** What lies underneath, counting a step up of at most one metre. */
  floor(x, z, y) { const t = this.cell(x, z), o = this.o, a = t.land[o] ? t.hi[o] : Math.max(t.hi[o], HOVER); return t.bhi && t.bhi[o] < y + 1 && t.bhi[o] > a ? t.bhi[o] : a; }
  /** The underside of a bridge overhead, if there is one. */
  roof(x, z, y) { const t = this.cell(x, z), o = this.o; return t.blo && t.bhi[o] > y + 1 ? t.blo[o] : 1e9; }
  /** Highest point within r metres. */
  around(x, z, r) { let m = this.top(x, z); for (let q = 4; q <= r; q += 4) for (let i = 0; i < 12; i++) m = Math.max(m, this.top(x + Math.cos(i * .5236) * q, z + Math.sin(i * .5236) * q)); return m; }
}
