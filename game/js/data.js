// Shared by the page and the worker: terrain sampling and small helpers.
export const C = 512;
export function makeTerrain(grid, h) {
  const [gx, gz, nx, nz, S] = grid, H = new Float32Array(h.length);
  for (let i = 0; i < h.length; i++) H[i] = h[i] / 20;
  const f = (x, z) => {
    let u = (x - gx) / S, v = (z - gz) / S;
    u = Math.min(Math.max(u, 0), nx - 1.001); v = Math.min(Math.max(v, 0), nz - 1.001);
    const i = u | 0, j = v | 0, k = j * nx + i; u -= i; v -= j;
    const a = H[k], b = H[k + 1], c = H[k + nx], d = H[k + nx + 1];
    return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
  };
  f.grid = grid; return f;
}
export const hash = n => { n = Math.imul(n ^ (n >>> 15), 0x2c1b3c6d); n = Math.imul(n ^ (n >>> 12), 0x297a2d39); return ((n ^ (n >>> 15)) >>> 0) / 4294967296; };
/** Decode a delta-coded ring/line (decimetres, chunk-relative) to flat metres. */
export function dec(a) { const o = new Float32Array(a.length); let x = 0, z = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; z += a[i + 1]; o[i] = x / 10; o[i + 1] = z / 10; } return o; }
/** Edge record -> object with metres polyline, cumulative length and sampling. */
export function makeEdge(e, id) {
  const p = Float32Array.from(e[9], v => v / 10), n = p.length / 2, c = new Float32Array(n);
  for (let i = 1; i < n; i++) c[i] = c[i - 1] + Math.hypot(p[2 * i] - p[2 * i - 2], p[2 * i + 1] - p[2 * i - 1]);
  return { id, a: e[0], b: e[1], k: e[2], w: e[3] / 10, ow: e[4], n: e[5], ta: e[6] / 10, tb: e[7] / 10, dual: e[8], p, c, L: c[n - 1] };
}
/** Point and unit tangent at distance s. Writes [x, z, tx, tz]. */
export function at(e, s, o) {
  const { p, c } = e; let i = 1; const n = c.length; s = Math.min(Math.max(s, 0), e.L);
  while (i < n - 1 && c[i] < s) i++;
  const d = c[i] - c[i - 1] || 1e-6, t = (s - c[i - 1]) / d, x0 = p[2 * i - 2], z0 = p[2 * i - 1], x1 = p[2 * i], z1 = p[2 * i + 1];
  o[0] = x0 + (x1 - x0) * t; o[1] = z0 + (z1 - z0) * t; o[2] = (x1 - x0) / d; o[3] = (z1 - z0) / d; return o;
}
export const BIKELANE = new Set(['1st Avenue', '2nd Avenue', '6th Avenue', '7th Avenue', '8th Avenue', '9th Avenue', 'Columbus Avenue', 'Amsterdam Avenue', '5th Avenue', 'Lafayette Street', '10th Avenue', 'Hudson Street', 'Broadway']);
/** Lane layout shared by road painting, traffic and parked cars. Offsets are to the right of the edge direction. */
export function layout(e, name) {
  const w = e.w, bike = e.k <= 5 && e.k >= 1 && e.ow && !e.dual && w >= 6.5 && BIKELANE.has(name);
  const park = e.k >= 2 && e.k <= 6 && w >= 4.3 ? 2.15 : 0;
  const pl = bike ? 0 : (e.dual ? (e.dual * e.ow > 0 ? 0 : park) : park), pr = e.dual ? (e.dual * e.ow > 0 ? park : park) : park;
  const l = -w + (bike ? 3.0 : pl), r = w - pr, lanes = [];
  if (e.ow) { const n = Math.max(1, Math.round((r - l) / 3.3)), q = (r - l) / n; for (let i = 0; i < n; i++) lanes.push({ o: l + q * (i + .5), d: 1 }); }
  else { const n = Math.max(1, Math.round(r / 3.3)), q = r / n; for (let i = 0; i < n; i++) { lanes.push({ o: q * (i + .5), d: 1 }); lanes.push({ o: -q * (i + .5), d: -1 }); } }
  return { bike, pl, pr, l, r, lanes };
}
