// Road paint, covers, cracks and kerbs for one 128 m tile, as geometry so that they stay sharp under the wheels. Runs in the worker.
import { C, hash, dec, at, layout } from './data.js';
export const KIND = { paint: 0, cover: 1, patch: 2, crack: 3, drain: 4, bike: 5, arrow: 6, turnL: 7, turnR: 8, cobble: 9, bus: 10 };
/** Streets that still have their granite setts, with the stretch (z in metres) where they do. */
const SETTS = { 'Greene Street': [3500, 4400], 'Mercer Street': [3500, 4400], 'Wooster Street': [3500, 4400], 'Crosby Street': [3500, 4400], 'Bond Street': [3200, 3600], 'Harrison Street': 0, 'Jay Street': 0, 'Staple Street': 0, 'Vestry Street': 0, 'Laight Street': 0, 'Hubert Street': 0, 'Collister Street': 0, 'Gansevoort Street': 0, 'Little West 12th Street': 0, 'Stone Street': 0, 'South William Street': 0, 'Mill Lane': 0, 'Peck Slip': 0, 'Front Street': [5300, 5700], 'Water Street': [5250, 5600], 'Washington Mews': 0, 'MacDougal Alley': 0, 'Bank Street': [1900, 2700] };
export const sett = (e, name) => { const q = SETTS[name]; return q === 0 || !!q && e.p[1] > q[0] && e.p[1] < q[1]; };
/** Avenues and crosstown streets with red bus lanes. */
export const BUSLANE = new Set(['1st Avenue', '2nd Avenue', '3rd Avenue', 'Lexington Avenue', 'Madison Avenue', '5th Avenue', '6th Avenue', '8th Avenue', 'East 34th Street', 'West 34th Street', 'East 14th Street', 'West 14th Street', 'Broadway']);
const WHITE = [214, 212, 202], YELLOW = [214, 160, 38], GREEN = [58, 118, 72], DARK = [30, 30, 32], BUS = [124, 44, 38];
class Quads {
  constructor(x0, z0, size, gh) { Object.assign(this, { x0, z0, x1: x0 + size, z1: z0 + size, gh, p: [], u: [], c: [], x: [] }); }
  has(x, z) { return x >= this.x0 && x < this.x1 && z >= this.z0 && z < this.z1; }
  add(P, U, col, kind) { const k = this.p.length / 3; for (let i = 0; i < 4; i++) { this.p.push(P[i][0] - this.x0, this.gh(P[i][0], P[i][1]) + (P[i][2] ?? .012), P[i][1] - this.z0); this.u.push(...U[i]); this.c.push(...col, kind); } const up = (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]) - (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) > 0; up ? this.x.push(k, k + 1, k + 2, k, k + 2, k + 3) : this.x.push(k, k + 2, k + 1, k, k + 3, k + 2); }
  out() { return { p: new Float32Array(this.p), u: new Float32Array(this.u), c: new Uint8Array(this.c), x: new Uint32Array(this.x) }; }
}
const A = [], B = [], M = [];
/** A strip of width w at sideways offset o, from s0 to s1 along the edge. dash = [on, off]. */
function ribbon(Q, e, o, w, s0, s1, col, kind = 0, dash = null, u = 0) {
  const step = dash ? dash[0] : kind > 8 ? 2 : 4, gap = dash ? dash[1] : 0;
  for (let a = s0; a < s1 - .05; a += step + gap) {
    const b = Math.min(s1, a + step); at(e, (a + b) / 2, M); if (!Q.has(M[0] - M[3] * o, M[1] + M[2] * o)) continue;
    at(e, a, A); at(e, b, B); const l = o - w / 2, r = o + w / 2;
    Q.add([[A[0] - A[3] * l, A[1] + A[2] * l], [A[0] - A[3] * r, A[1] + A[2] * r], [B[0] - B[3] * r, B[1] + B[2] * r], [B[0] - B[3] * l, B[1] + B[2] * l]], [[u, a], [u + w, a], [u + w, b], [u, b]], col, kind);
  }
}
/** A whole lane or carriageway, in strips narrow enough to follow the ground. */
function wide(Q, e, o, w, s0, s1, col, kind) { const n = Math.ceil(w / 1.7), d = w / n; for (let i = 0; i < n; i++) ribbon(Q, e, o - w / 2 + d * (i + .5), d + .01, s0, s1, col, kind, null, d * i); }
/** One symbol w wide and len long, centred at (s, o) and reading in direction dir. */
function stamp(Q, e, s, o, w, len, col, kind, dir = 1) {
  at(e, s, M); const x = M[0] - M[3] * o, z = M[1] + M[2] * o; if (!Q.has(x, z)) return; const tx = M[2] * dir, tz = M[3] * dir, q = (u, v) => [x + tx * v * len - tz * u * w, z + tz * v * len + tx * u * w, .014];
  Q.add([q(-.5, -.5), q(.5, -.5), q(.5, .5), q(-.5, .5)], [[0, 0], [1, 0], [1, 1], [0, 1]], col, kind);
}
function edgeMarks(Q, e, name, walks) {
  const ly = layout(e, name), a = e.ta ? e.ta + 5 : 0, b = e.L - (e.tb ? e.tb + 5 : 0);
  if (sett(e, name)) wide(Q, e, 0, e.w * 2 - .1, 0, e.L, DARK, KIND.cobble);
  if (b > a) {
    if (BUSLANE.has(name) && e.w > 6.5 && ly.lanes.length > 1) { const q = ly.lanes.filter(l => l.d > 0).pop(), w = 3.05; for (const s of e.ow ? [1] : [1, -1]) if (ly.lanes.length > (e.ow ? 1 : 2)) wide(Q, e, s * q.o, w, a, b, BUS, KIND.bus); }
    if (ly.bike) { const o = -e.w + 1.25, d = e.ow; ribbon(Q, e, o, 1.9, a, b, GREEN); for (const q of [2.3, 2.95, .2]) ribbon(Q, e, -e.w + q, q === .2 ? .1 : .13, a, b, WHITE); for (let s = a + 6; s < b - 4; s += 46) { stamp(Q, e, s, o, 1.15, 1.9, WHITE, KIND.bike, d); stamp(Q, e, s + d * 2.6, o, .9, 1.6, WHITE, KIND.arrow, d); } }
    if (e.ow) for (let i = 1; i < ly.lanes.length; i++) ribbon(Q, e, (ly.lanes[i - 1].o + ly.lanes[i].o) / 2, .13, a, b, WHITE, 0, [3, 6]);
    else if (e.w > 3.6) { ribbon(Q, e, -.13, .11, a, b, YELLOW); ribbon(Q, e, .13, .11, a, b, YELLOW); const r = ly.lanes.filter(l => l.d > 0); for (let i = 1; i < r.length; i++) for (const s of [1, -1]) ribbon(Q, e, s * (r[i - 1].o + r[i].o) / 2, .13, a, b, WHITE, 0, [3, 6]); }
    if (ly.pr && e.w > 6.5) ribbon(Q, e, ly.r, .1, a, b, WHITE); if (ly.pl && e.w > 6.5) ribbon(Q, e, ly.l, .1, a, b, WHITE);
  }
  if (e.L > 24 && e.k >= 2) for (const end of [0, 1]) {
    const t = end ? e.tb : e.ta; if (!t || e.k >= 5 && hash(e.id * 2 + end) < .25) continue; const s0 = end ? e.L - t - 3.2 : t + .1, s1 = s0 + 3.1;
    for (let o = -e.w + .55; o < e.w - .3; o += 1.15) ribbon(Q, e, o, .55, s0, s1, WHITE);
    for (const sd of [1, -1]) { at(e, (s0 + s1) / 2, M); walks.push([M[0] - M[3] * e.w * sd, M[1] + M[2] * e.w * sd]); }
    const inb = end ? e.ow >= 0 : e.ow <= 0; if (!inb) continue; const s = end ? s0 - 1.5 : s1 + 1.1, l = e.ow ? -e.w + .4 : end ? .25 : -e.w + .4, r = e.ow ? e.w - .4 : end ? e.w - .4 : -.25; ribbon(Q, e, (l + r) / 2, r - l, s, s + .42, WHITE);
    if (e.k <= 4 && e.L > 60) { const ls = ly.lanes.filter(q => e.ow || (q.d > 0) === !!end), d = end ? 1 : -1; ls.forEach((q, i) => { const side = (q.o - (ls[0].o + ls[ls.length - 1].o) / 2) * d, kd = ls.length < 2 || side === 0 ? KIND.arrow : i === 0 || i === ls.length - 1 ? (side < 0 ? KIND.turnL : KIND.turnR) : KIND.arrow; stamp(Q, e, s - d * 9, q.o, 1.5, 3.2, WHITE, kd, d); }); }
  }
  for (let i = 0, n = sett(e, name) ? 0 : e.L / 9 | 0; i < n; i++) { // covers, patches and cracks
    const s = (i + hash(e.id * 7 + i)) * 9, o = (hash(e.id * 11 + i) - .5) * e.w * 1.5, h = hash(e.id * 13 + i); if (s > e.L - 2) continue;
    if (h < .28) stamp(Q, e, s, o, .84, .84, DARK, KIND.cover, 1); else if (h < .62) stamp(Q, e, s, o, 1.2 + hash(e.id + i) * 2.2, 2 + hash(e.id * 3 + i) ** 2 * 14, DARK, KIND.patch, 1); else stamp(Q, e, s, o, 3.4, 5 + h * 5, DARK, KIND.crack, h < .75 ? 1 : -1);
  }
  if (e.k >= 2 && e.k <= 6) for (const [t, q] of [[e.ta, e.ta + 6.5], [e.tb, e.L - e.tb - 6.5]]) if (t && e.L > 40) for (const sd of [1, -1]) stamp(Q, e, q, sd * (e.w - .38), .62, .95, DARK, KIND.drain, 1);
}
/** Kerbs stand along the outlines of the carriageway, and drop at the crossings. */
function kerbs(x0, z0, size, gh, chunks, walks) {
  const p = [], n = [], x = [], H = .125, near = walks.filter(w => w[0] > x0 - 6 && w[0] < x0 + size + 6 && w[1] > z0 - 6 && w[1] < z0 + size + 6);
  const quad = (a, b, c, d, N) => { const k = p.length / 3; for (const q of [a, b, c, d]) { p.push(q[0] - x0, q[1], q[2] - z0); n.push(...N); } const e = b.map((v, i) => v - a[i]), f = c.map((v, i) => v - a[i]), up = (e[1] * f[2] - e[2] * f[1]) * N[0] + (e[2] * f[0] - e[0] * f[2]) * N[1] + (e[0] * f[1] - e[1] * f[0]) * N[2] > 0; up ? x.push(k, k + 1, k + 2, k, k + 2, k + 3) : x.push(k, k + 2, k + 1, k, k + 3, k + 2); };
  for (const [i, j, ch] of chunks) {
    const R = ch.kr ||= ch.r.map(g => g.map(dec)), ox = i * C, oz = j * C;
    for (const g of R) g.forEach((r, ri) => {
      const m = r.length / 2; let ar = 0; for (let q = 0; q < m; q++) { const u = (q + 1) % m; ar += r[2 * q] * r[2 * u + 1] - r[2 * u] * r[2 * q + 1]; } const sg = (ar > 0 ? 1 : -1) * (ri ? -1 : 1);
      for (let q = 0; q < m; q++) {
        const u = (q + 1) % m, ax = r[2 * q], az = r[2 * q + 1], bx = r[2 * u], bz = r[2 * u + 1], L = Math.hypot(bx - ax, bz - az); if (L < .02) continue;
        if (ax === bx && (ax < .2 || ax > C - .2) || az === bz && (az < .2 || az > C - .2)) continue; // cut line between chunks
        const tx = (bx - ax) / L, tz = (bz - az) / L, nx = -tz * sg, nz = tx * sg, parts = Math.ceil(L / 3); // n points into the road
        for (let f = 0; f < parts; f++) {
          const s0 = L * f / parts, s1 = L * (f + 1) / parts, X0 = ax + ox + tx * s0, Z0 = az + oz + tz * s0, X1 = ax + ox + tx * s1, Z1 = az + oz + tz * s1, mx = (X0 + X1) / 2, mz = (Z0 + Z1) / 2; if (mx < x0 || mx >= x0 + size || mz < z0 || mz >= z0 + size) continue;
          const h = (X, Z) => { let v = 1; for (const w of near) v = Math.min(v, Math.max(0, (Math.hypot(w[0] - X, w[1] - Z) - 1.7) / 1.3)); return .015 + H * v; }, y0 = gh(X0, Z0), y1 = gh(X1, Z1), h0 = h(X0, Z0), h1 = h(X1, Z1), o = (X, Z, d) => [X - nx * d, Z - nz * d];
          const A0 = o(X0, Z0, .17), A1 = o(X1, Z1, .17), B0 = o(X0, Z0, .62), B1 = o(X1, Z1, .62), rev = sg > 0, F = (a, b, c, d, N) => rev ? quad(a, b, c, d, N) : quad(b, a, d, c, N);
          F([X1, y1 - .03, Z1], [X0, y0 - .03, Z0], [X0, y0 + h0, Z0], [X1, y1 + h1, Z1], [nx, .15, nz]); F([X1, y1 + h1, Z1], [X0, y0 + h0, Z0], [A0[0], y0 + h0, A0[1]], [A1[0], y1 + h1, A1[1]], [0, 1, 0]); F([A1[0], y1 + h1, A1[1]], [A0[0], y0 + h0, A0[1]], [B0[0], gh(...B0) + .004, B0[1]], [B1[0], gh(...B1) + .004, B1[1]], [-nx * .2, .98, -nz * .2]);
        }
      }
    });
  }
  return { p: new Float32Array(p), n: new Float32Array(n), x: new Uint32Array(x) };
}
export function tileMarks(x0, z0, size, gh, edges, names, chunks) { const Q = new Quads(x0, z0, size, gh), walks = []; for (const e of edges) if (e.k >= 1 && (e.k <= 6 || e.k === 10)) edgeMarks(Q, e, names[e.n], walks); return { mk: Q.out(), kb: kerbs(x0, z0, size, gh, chunks, walks) }; }
