// Builds building geometry and paints ground textures off the main thread.
import earcut from '../lib/earcut.js';
import { C, makeTerrain, hash, dec, makeEdge, layout } from './data.js';
import { tileMarks } from './marks.js';
import { blocked, clearBridges } from './bridges.js';
let city, gh, E, byChunk, coast;
const BAY = [2.8, 3.2, 3.6, 3.2, 3, 3.2, 3, 3, 3, 3, 2.9, 3.2, 2, 3], FLR = [3, 3.2, 3, 3.6, 4, 3.6, 4, 3.8, 4.2, 3.6, 3.4, 2.8, 2, 3];
const BRICK = new Set([0, 1, 10, 11]), OLD = new Set([0, 1, 3, 4, 10]);
const TINTS = [
  [[1, 1, 1], [1.12, .95, .86], [.86, .8, .8], [1.25, 1.05, .9], [.95, .82, .74], [1.35, 1.25, 1.1]],
  [[1, 1, 1], [1.12, 1.1, 1.05], [.85, .78, .72], [1.2, 1.12, 1], [.95, .86, .84]],
  [[1, 1, 1], [.92, .9, .86], [1.05, 1.02, .96], [.85, .8, .74]],
  [[1, 1, 1], [1.08, 1.06, 1.04], [.88, .86, .84], [1.05, .98, .88]],
  [[1, 1, 1], [.75, .82, .8], [1.05, .95, .82], [.62, .6, .6], [.8, .74, .68], [1.1, 1.08, 1.05]],
  [[1, 1, 1], [.85, .85, .87], [1.1, 1.05, .98], [.72, .7, .68]],
  [[1, 1, 1], [.85, 1, 1.1], [1.1, 1.1, 1.1], [.8, .9, 1]],
  [[1, 1, 1], [1.2, 1.05, .9], [.9, .95, 1.1]],
  [[1, 1, 1], [.9, 1.05, 1.05], [1.05, 1.05, 1.1]],
  [[1, 1, 1], [1.08, 1.02, .95], [.88, .84, .8]],
  [[1, 1, 1], [1.2, 1.12, 1.05], [.82, .8, .82], [1.5, 1.45, 1.35]],
  [[1, 1, 1], [.9, .85, .82], [1.1, 1.05, 1]]];
class Buf {
  constructor(n = 4096) { this.p = new Float32Array(n * 3); this.n = new Int8Array(n * 4); this.u = new Float32Array(n * 3); this.i = new Uint8Array(n * 4); this.t = new Uint8Array(n * 4); this.x = new Uint32Array(n * 2); this.v = 0; this.k = 0; }
  grow() { for (const a of ['p', 'n', 'u', 'i', 't']) { const b = new this[a].constructor(this[a].length * 2); b.set(this[a]); this[a] = b; } }
  vert(x, y, z, nx, ny, nz, u, v, h, l, s, f, t) {
    if (this.v * 3 + 3 > this.p.length) this.grow();
    const k = this.v; this.p[k * 3] = x; this.p[k * 3 + 1] = y; this.p[k * 3 + 2] = z; this.n[k * 4] = nx * 127; this.n[k * 4 + 1] = ny * 127; this.n[k * 4 + 2] = nz * 127;
    this.u[k * 3] = u; this.u[k * 3 + 1] = v; this.u[k * 3 + 2] = h; this.i[k * 4] = l; this.i[k * 4 + 1] = s; this.i[k * 4 + 2] = f;
    this.t[k * 4] = Math.min(255, t[0] * 127); this.t[k * 4 + 1] = Math.min(255, t[1] * 127); this.t[k * 4 + 2] = Math.min(255, t[2] * 127); this.t[k * 4 + 3] = 255; return this.v++;
  }
  tri(a, b, c) { if (this.k + 3 > this.x.length) { const b2 = new Uint32Array(this.x.length * 2); b2.set(this.x); this.x = b2; } this.x[this.k++] = a; this.x[this.k++] = b; this.x[this.k++] = c; }
  /** wall quad from a to b (outward normal n), y0..y1, uv in tiles; u grows to the viewer's right */
  wall(a, b, n, y0, y1, u0, u1, v0, v1, g, l, s, f, t) {
    const A = this.vert(b[0], y0, b[1], n[0], 0, n[1], u0, v0, y0 - g, l, s, f, t), B = this.vert(a[0], y0, a[1], n[0], 0, n[1], u1, v0, y0 - g, l, s, f, t);
    const D = this.vert(a[0], y1, a[1], n[0], 0, n[1], u1, v1, y1 - g, l, s, f, t), F = this.vert(b[0], y1, b[1], n[0], 0, n[1], u0, v1, y1 - g, l, s, f, t);
    this.tri(A, B, D); this.tri(A, D, F);
  }
  face(P, nx, ny, nz, l, s, t, g) { const b = this.v; for (const q of P) this.vert(q[0], q[1], q[2], nx, ny, nz, q[0] / 6, q[2] / 6, q[1] - g, l, s, 0, t); for (let i = 1; i < P.length - 1; i++) this.tri(b, b + i, b + i + 1); }
  out() { return { p: this.p.slice(0, this.v * 3), n: this.n.slice(0, this.v * 4), u: this.u.slice(0, this.v * 3), i: this.i.slice(0, this.v * 4), t: this.t.slice(0, this.v * 4), x: this.x.slice(0, this.k) }; }
}
const nrm = v => { const l = Math.hypot(...v) || 1; return v.map(a => a / l); };
function hexTint(c) { const m = /^#([0-9a-f]{6})$/i.exec(c || ''); if (!m) return null; const v = parseInt(m[1], 16); return [(v >> 16) / 255, (v >> 8 & 255) / 255, (v & 255) / 255]; }
function building(b, B, lod, ex, ox, oz) {
  let [st, zb, h0, h1, rs, rh, rd, sd, fc, rings, et, tot] = b; zb /= 10; h0 /= 10; h1 /= 10; rh /= 10; tot /= 10;
  const seed = sd & 255, tl = TINTS[st] || TINTS[0], t = tl[sd % tl.length], blank = BRICK.has(st) ? 12 : 13, H = h1 - h0;
  const blankT = st === 0 || st === 11 ? t : st === 10 ? [.62, .56, .54] : st === 1 ? [1.3, 1.25, 1.1] : [t[0] * 1.05, t[1] * 1.02, t[2] * .97];
  const R = rings.map(dec), outer = R[0], n = outer.length / 2;
  let cx = 0, cz = 0, mx = 0; for (let i = 0; i < n; i++) { cx += outer[2 * i] / n; cz += outer[2 * i + 1] / n; } for (let i = 0; i < n; i++) mx = Math.max(mx, Math.hypot(outer[2 * i] - cx, outer[2 * i + 1] - cz));
  if (rs && !rh) rh = Math.min(rs === 2 ? mx : mx * .6, H * .6); if (rs) rh = Math.min(rh, H);
  const sd2 = Math.sin(rd * Math.PI / 180), cd2 = -Math.cos(rd * Math.PI / 180); let lo = 1e9, hi = -1e9;
  if (rs === 3) for (let i = 0; i < n; i++) { const q = outer[2 * i] * sd2 + outer[2 * i + 1] * cd2; lo = Math.min(lo, q); hi = Math.max(hi, q); }
  const top = zb + h1 - (rs ? rh : 0), yb = zb + h0, topAt = (x, z) => rs === 3 ? top + rh * (1 - (x * sd2 + z * cd2 - lo) / (hi - lo || 1)) : top;
  const grounded = h0 < 3, tall = tot > 60, office = st >= 5 && st <= 9, parapet = !lod && !rs && H > 5 ? .95 : 0;
  R.forEach((r, ri) => {
    const m = r.length / 2, ty = et[ri];
    for (let i = 0; i < m; i++) {
      const j = (i + 1) % m, a = [r[2 * i], r[2 * i + 1]], c = [r[2 * j], r[2 * j + 1]], L = Math.hypot(c[0] - a[0], c[1] - a[1]); if (L < .05) continue;
      const nn = [(c[1] - a[1]) / L, -(c[0] - a[0]) / L], T = +ty[i];
      if (T === 4 && !parapet) continue;
      const ya = topAt(a[0], a[1]), yc = topAt(c[0], c[1]);
      if (T === 4) { B.wall(a, c, nn, ya - .1, ya + parapet, 0, L / 4, 0, .25, zb, blank, seed, 0, blankT); continue; }
      let y0 = grounded ? yb - 1.6 : yb;
      const bays = Math.max(1, Math.round(L / BAY[st])), street = T === 1 || T === 2;
      if (rs === 3 && ya !== yc) { // sloped top
        const k = B.v, s = FLR[st] * 2; for (const [q, y, u] of [[c, y0, 0], [a, y0, bays / 2], [a, ya, bays / 2], [c, yc, 0]]) B.vert(q[0], y, q[1], nn[0], 0, nn[1], u, (y - y0) / s, y - zb, st, seed, 0, t); B.tri(k, k + 1, k + 2); B.tri(k, k + 2, k + 3); continue;
      }
      if (T === 3 || L < 1.7 || H < 2.4) { const s = blank === 12 ? 4 : 6; B.wall(a, c, nn, y0, ya + parapet, 0, L / s, 0, (ya - y0) / s, zb, blank, seed, 0, L < 1.7 && T !== 3 && !BRICK.has(st) ? t : blankT); continue; }
      let g = zb;
      if (!lod && grounded && street && H > 6.5) {
        // ground floor, cut into shop units
        const gf = zb + (H > 16 && !BRICK.has(st) ? 5 : 4.5), units = Math.max(1, Math.round(L / 7)), res = T === 2 && (BRICK.has(st) || st === 3);
        const lobby = office && tall && hash(sd * 7 + i) < .55;
        for (let q = 0; q < units; q++) {
          const f0 = q / units, f1 = (q + 1) / units, p0 = [a[0] + (c[0] - a[0]) * f0, a[1] + (c[1] - a[1]) * f0], p1 = [a[0] + (c[0] - a[0]) * f1, a[1] + (c[1] - a[1]) * f1], hs = hash(sd * 131 + i * 17 + q), ul = L / units;
          const shop = !res && !lobby || res && hs < .16; let ly = shop ? [14, 15, 16, 19, 14, 16, 15][(hs * 991 | 0) % 7] : lobby ? 17 : st === 3 || st === 9 ? 20 : office ? 17 : 18;
          const uu = ul < 4.8 ? .5 : 1; B.wall(p0, p1, nn, zb - 1.6, zb, 0, uu, .0, .01, zb, ly, seed, 0, [1, 1, 1]); B.wall(p0, p1, nn, zb, gf, 0, uu, 0, 1, zb, ly, (hs * 255) | 0, 1, shop ? [1, 1, 1] : ly === 18 && st !== 3 ? [t[0] * .9, t[1] * .82, t[2] * .78] : t);
          const mid = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2], sc = (gf - zb) / 5;
          if (shop && ul > 2.6) {
            if (hash(sd + q * 91 + i) < .34) awning(ex.awn, p0, p1, nn, zb + 3.45 * sc, ul, hs);
            else sign(ex.sg, mid, nn, zb + 3.95 * sc, Math.min(ul * .86, 5.6), .8, (hs * 7919 | 0) % 128);
            if (hash(sd * 3 + q) < .3) blade(ex.sg, p0, nn, zb + 5.2, (hs * 3571 | 0) % 128);
          } else if (ly === 18 && zb && hs > .35 && ul > 4 && st === 10) ex.stoop.push(mid[0] + ox, gh(mid[0] + ox + nn[0], mid[1] + oz + nn[1]), mid[1] + oz, Math.atan2(nn[0], nn[1]));
        }
        y0 = g = gf;
        if (OLD.has(st)) ledge(B, a, c, nn, gf - .05, .35, .28, zb, t, seed);
        if (st === 0 && H > 11 && H < 27 && L > 5 && hash(sd * 5 + i) < .62) { const fl = Math.round((ya - gf) / 3), fh = (ya - gf) / fl, mid = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2]; for (let q = 0; q < fl; q++) ex.fire.push(mid[0] + ox, gf + q * fh + .25, mid[1] + oz, Math.atan2(nn[0], nn[1]), fh / 3); }
      }
      const fl = Math.max(1, Math.round((ya - y0) / FLR[st]));
      B.wall(a, c, nn, y0, ya, 0, bays / 2, 0, fl / 2, zb, st, seed, 2, t);
      if (parapet) {
        B.wall(a, c, nn, ya, ya + parapet, 0, L / 4, 0, .25, zb, blank, seed, 0, blankT);
        if (OLD.has(st) && street && L > 3) ledge(B, a, c, nn, ya + .1, .75, st === 4 || st === 3 ? .8 : .6, zb, st === 0 ? [.7, .66, .6] : t, seed);
      }
      if (!lod && T === 1 && ex.ts && L > 6 && h1 > 14 && h0 < 25) {
        const X = (a[0] + c[0]) / 2 + ox, Z = (a[1] + c[1]) / 2 + oz; // Times Square bow-tie
        if (Z > -190 && Z < 260 && Math.abs(X + Z * .15 - 10) < 135) { let y = Math.max(zb + 6, yb + 1), q = 0; while (y < zb + Math.min(h1 - 3, 52) && q < 3) { const hh = Math.min(6 + hash(sd + q * 7 + i) * 15, zb + h1 - y); if (hh > 3.5 && !ex.bs.some(b => Math.hypot(b[0] - X, b[1] - Z) < (b[4] + L) / 2 + 1 && y < b[3] && y + hh > b[2] && Math.abs(b[5] * nn[0] + b[6] * nn[1]) > .8)) ex.bs.push([X, Z, y, y + hh, L, nn[0], nn[1]]), board(ex.bb, a, c, nn, y, hh, (hash(sd * 11 + q * 3 + i) * 16) | 0); y += hh + 1; q++; } }
      }
    }
  });
  // roof
  const rt = .75 + hash(sd * 13) * .5, rc = st === 10 && hash(sd) < .5 ? [.6, .5, .45] : [rt, rt, rt * .98], fcx = hexTint(null);
  if (!rs || rs === 3 || R.length > 1) {
    const flat = [], holes = []; R.forEach((r, i) => { if (i) holes.push(flat.length / 2); for (const v of r) flat.push(v); });
    const ix = earcut(flat, holes.length ? holes : null), k = B.v; let ny = 1, nx = 0, nz = 0; if (rs === 3) { const s = rh / (hi - lo || 1);[nx, ny, nz] = nrm([sd2 * s, 1, cd2 * s]); }
    for (let i = 0; i < flat.length; i += 2) B.vert(flat[i], topAt(flat[i], flat[i + 1]) + .01, flat[i + 1], nx, ny, nz, flat[i] / 6, flat[i + 1] / 6, h1, rs === 3 && office ? 6 : 21, seed, 0, rc);
    for (let i = 0; i < ix.length; i += 3) B.tri(k + ix[i], k + ix[i + 1], k + ix[i + 2]);
  } else if (rs === 4 && n === 4) {
    const P = [0, 1, 2, 3].map(i => [outer[2 * i], outer[2 * i + 1]]), l0 = Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]), l1 = Math.hypot(P[2][0] - P[1][0], P[2][1] - P[1][1]), Q = l0 < l1 ? P : [P[1], P[2], P[3], P[0]];
    const m0 = [(Q[0][0] + Q[1][0]) / 2, top + rh, (Q[0][1] + Q[1][1]) / 2], m1 = [(Q[2][0] + Q[3][0]) / 2, top + rh, (Q[2][1] + Q[3][1]) / 2], q3 = q => [q[0], top, q[1]];
    for (const F of [[q3(Q[1]), q3(Q[2]), m1, m0], [q3(Q[3]), q3(Q[0]), m0, m1], [q3(Q[0]), q3(Q[1]), m0], [q3(Q[2]), q3(Q[3]), m1]]) slope(B, F, seed, rc, zb);
  } else {
    const steps = rs === 2 ? 5 : 1, col = tot > 100 ? [.75, 1.0, .92] : rc; let prev = null;
    for (let s = 0; s <= steps; s++) {
      const f = s / steps, k = rs === 2 ? Math.cos(f * Math.PI / 2) : 1 - f, y = top + rh * (rs === 2 ? Math.sin(f * Math.PI / 2) : f), ring = [];
      for (let i = 0; i < n; i++) ring.push([cx + (outer[2 * i] - cx) * k, y, cz + (outer[2 * i + 1] - cz) * k]);
      if (prev) for (let i = 0; i < n; i++) { const j = (i + 1) % n; slope(B, s === steps ? [prev[i], prev[j], ring[i]] : [prev[i], prev[j], ring[j], ring[i]], seed, col, zb); }
      prev = ring;
    }
  }
  if (!lod && !rs && mx > 5) {
    const y = top + .02, inn = (dx, dz) => { let c = false; for (let i = 0, j = n - 1; i < n; j = i++) { const xi = outer[2 * i], zi = outer[2 * i + 1], xj = outer[2 * j], zj = outer[2 * j + 1]; if ((zi > cz + dz) !== (zj > cz + dz) && cx + dx < (xj - xi) * (cz + dz - zi) / (zj - zi) + xi) c = !c; } return c; };
    if (OLD.has(st) && tot > 19 && tot < 90 && hash(sd * 17) < .42 && inn(0, 0)) ex.tank.push(cx + ox, y, cz + oz, hash(sd) * 6);
    const nh = Math.min(5, mx / 6 | 0); for (let q = 0; q < nh; q++) { const dx = (hash(sd * 19 + q) - .5) * mx * 1.2, dz = (hash(sd * 23 + q) - .5) * mx * 1.2; if (inn(dx, dz) && Math.hypot(dx, dz) > 3) ex.hvac.push(cx + dx + ox, y, cz + dz + oz, (sd % 4) * 1.57 + .505); }
  }
}
function slope(B, F, seed, c, g) { const a = F[0], b = F[1], d = F[F.length - 1]; let n = nrm([(b[1] - a[1]) * (d[2] - a[2]) - (b[2] - a[2]) * (d[1] - a[1]), (b[2] - a[2]) * (d[0] - a[0]) - (b[0] - a[0]) * (d[2] - a[2]), (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])]); if (n[1] < 0) { n = n.map(v => -v); F = F.slice().reverse(); } B.face(F, n[0], n[1], n[2], 21, seed, c, g); }
function ledge(B, a, c, n, y, h, d, g, t, seed) {
  const A = [a[0] + n[0] * d, a[1] + n[1] * d], D = [c[0] + n[0] * d, c[1] + n[1] * d], tt = [t[0] * 1.15, t[1] * 1.15, t[2] * 1.12], L = Math.hypot(c[0] - a[0], c[1] - a[1]) / 6;
  B.wall(A, D, n, y + h * .45, y + h, 0, L, 0, .06, g, 13, seed, 0, tt); B.wall([a[0] + n[0] * d * .5, a[1] + n[1] * d * .5], [c[0] + n[0] * d * .5, c[1] + n[1] * d * .5], n, y, y + h * .45, 0, L, 0, .06, g, 13, seed, 0, [tt[0] * .8, tt[1] * .8, tt[2] * .8]);
  B.face([[c[0], y + h, c[1]], [D[0], y + h, D[1]], [A[0], y + h, A[1]], [a[0], y + h, a[1]]].reverse(), 0, 1, 0, 13, seed, tt, g); B.face([[a[0], y + h * .45, a[1]], [A[0], y + h * .45, A[1]], [D[0], y + h * .45, D[1]], [c[0], y + h * .45, c[1]]], 0, -1, 0, 13, seed, [.5, .5, .5], g);
  for (const [p, P, s] of [[a, A, 1], [c, D, -1]]) { const m = [-(c[0] - a[0]) * s / (L * 6), -(c[1] - a[1]) * s / (L * 6)]; s > 0 ? B.wall(P, p, m, y + h * .45, y + h, 0, .1, 0, .06, g, 13, seed, 0, tt) : B.wall(p, P, m, y + h * .45, y + h, 0, .1, 0, .06, g, 13, seed, 0, tt); }
}
class QBuf { constructor() { this.p = []; this.u = []; this.c = []; this.x = []; } quad(P, U, c) { const k = this.p.length / 3; for (let i = 0; i < 4; i++) { this.p.push(...P[i]); this.u.push(...U[i]); this.c.push(...c); } this.x.push(k, k + 1, k + 2, k, k + 2, k + 3); } out() { return { p: new Float32Array(this.p), u: new Float32Array(this.u), c: new Float32Array(this.c), x: new Uint32Array(this.x) }; } }
const cellUV = (i, nx, ny) => { const x = i % nx, y = i / nx | 0, e = .004; return [[x / nx + e, 1 - (y + 1) / ny + e], [(x + 1) / nx - e, 1 - (y + 1) / ny + e], [(x + 1) / nx - e, 1 - y / ny - e], [x / nx + e, 1 - y / ny - e]]; };
function sign(S, m, n, y, w, h, i) { const r = [n[1], -n[0]], q = (s, yy) => [m[0] + n[0] * .22 + r[0] * s * w / 2, yy, m[1] + n[1] * .22 + r[1] * s * w / 2]; S.quad([q(-1, y - h / 2), q(1, y - h / 2), q(1, y + h / 2), q(-1, y + h / 2)], cellUV(i, 8, 16), [1, 1, 1]); }
function blade(S, p, n, y, i) { for (const s of [1, -1]) { const a = [p[0] + n[0] * .25, p[1] + n[1] * .25], b = [p[0] + n[0] * 2.05, p[1] + n[1] * 2.05], [l, r] = s > 0 ? [a, b] : [b, a]; S.quad([[l[0], y, l[1]], [r[0], y, r[1]], [r[0], y + .55, r[1]], [l[0], y + .55, l[1]]], cellUV(i, 8, 16), [1, 1, 1]); } }
const AW = [[.42, .05, .05], [.04, .2, .11], [.05, .09, .24], [.03, .03, .035], [.45, .26, .05], [.3, .05, .1], [.5, .47, .4]];
function awning(S, a, c, n, y, L, h) {
  const k = .06, A = [a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k], D = [a[0] + (c[0] - a[0]) * (1 - k), a[1] + (c[1] - a[1]) * (1 - k)], d = 1.35, o = p => [p[0] + n[0] * d, p[1] + n[1] * d], col = AW[(h * 777 | 0) % AW.length], u = [[0, 0], [1, 0], [1, 1], [0, 1]], Ao = o(A), Do = o(D), t = y + 1.05, b = y - .1;
  S.quad([[Do[0], b, Do[1]], [Ao[0], b, Ao[1]], [A[0], t, A[1]], [D[0], t, D[1]]], u, col); S.quad([[Do[0], b - .28, Do[1]], [Ao[0], b - .28, Ao[1]], [Ao[0], b, Ao[1]], [Do[0], b, Do[1]]], u, col.map(v => v * .85));
  for (const [p, P] of [[A, Ao], [D, Do]]) S.quad([[p[0], b, p[1]], [P[0], b, P[1]], [P[0], b, P[1]], [p[0], t, p[1]]], u, col.map(v => v * .7));
}
function board(S, a, c, n, y, h, i) {
  const k = .05, d = .7, A = [a[0] + (c[0] - a[0]) * k + n[0] * d, a[1] + (c[1] - a[1]) * k + n[1] * d], D = [a[0] + (c[0] - a[0]) * (1 - k) + n[0] * d, a[1] + (c[1] - a[1]) * (1 - k) + n[1] * d];
  S.quad([[D[0], y, D[1]], [A[0], y, A[1]], [A[0], y + h, A[1]], [D[0], y + h, D[1]]], cellUV(i, 4, 4), [i, 1, 1]);
  for (const [p, P] of [[a, A], [c, D]]) { const q = [P[0] - n[0] * d, P[1] - n[1] * d]; S.quad([[q[0], y, q[1]], [P[0], y, P[1]], [P[0], y + h, P[1]], [q[0], y + h, q[1]]], [[0, 0], [0, 0], [0, 0], [0, 0]], [99, 1, 1]); }
}
function chunkGeo(k, lod) {
  const [i, j] = k.split(',').map(Number), B = new Buf(), ox = i * C, oz = j * C, ex = { fire: [], stoop: [], tank: [], hvac: [], awn: new QBuf(), sg: new QBuf(), bb: new QBuf(), bs: [], ts: Math.abs(i) < 2 && Math.abs(j) < 2 };
  for (const b of city.chunks[k].b) building(b, B, lod, ex, ox, oz);
  const o = { k, lod, g: B.out() }; if (!lod) { for (const a of ['fire', 'stoop', 'tank', 'hvac']) o[a] = new Float32Array(ex[a]); for (const a of ['awn', 'sg', 'bb']) o[a] = ex[a].out(); } return o;
}
function outerGeo() { // skyline across the rivers
  const B = new Buf(65536);
  city.obox.forEach(([x, z, w, d, a, h], i) => {
    if (blocked(x, z, Math.max(w, d) / 2)) return; a /= 100; const c = Math.cos(a), s = Math.sin(a), P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => [x + (u * w * c - v * d * s) / 2, z + (u * w * s + v * d * c) / 2]), sd = i * 37 + 5, st = h > 70 ? [6, 5, 8, 2][i % 4] : h > 35 ? [2, 1, 11, 5][i % 4] : [0, 1, 11, 5][i % 4], tl = TINTS[st], t = tl[i % tl.length];
    let ar = 0; for (let q = 0; q < 4; q++) { const n = P[(q + 1) % 4]; ar += P[q][0] * n[1] - n[0] * P[q][1]; } if (ar < 0) P.reverse();
    for (let q = 0; q < 4; q++) { const A = P[q], D = P[(q + 1) % 4], L = Math.hypot(D[0] - A[0], D[1] - A[1]); if (L > .1) B.wall(A, D, [(D[1] - A[1]) / L, -(D[0] - A[0]) / L], 2, 4 + h, 0, Math.max(1, Math.round(L / BAY[st])) / 2, 0, Math.max(1, Math.round(h / FLR[st])) / 2, 2, st, sd & 255, 2, t); }
    B.face(P.map(p => [p[0], 4 + h, p[1]]).reverse(), 0, 1, 0, 21, sd & 255, [.8, .8, .8], 4);
  });
  return B.out();
}
// ---------------------------------------------------------------- ground painting
const paths = new Map();
function chunkPaths(k) {
  let c = paths.get(k); if (c) return c; const s = city.chunks[k]; if (!s) return null;
  const poly = (P, rings) => { for (const r of rings) { const q = dec(r); for (let i = 0; i < q.length; i += 2) i ? P.lineTo(q[i], q[i + 1]) : P.moveTo(q[i], q[i + 1]); P.closePath(); } };
  c = { a: s.a.map(a => { const P = new Path2D(); poly(P, a.slice(1)); return [a[0], P]; }), r: new Path2D(), l: {}, b: new Path2D() };
  for (const r of s.r) poly(c.r, r);
  for (const [kk, w, pts] of s.l) { const id = kk + ':' + w; const P = c.l[id] ||= new Path2D(), q = dec(pts); for (let i = 0; i < q.length; i += 2) i ? P.lineTo(q[i], q[i + 1]) : P.moveTo(q[i], q[i + 1]); }
  for (const b of s.b) if (b[2] < 25) poly(c.b, b[9]);
  if (paths.size > 24) paths.delete(paths.keys().next().value); paths.set(k, c); return c;
}
const texs = {};
function pat(name, size, fn) { const c = new OffscreenCanvas(size, size), g = c.getContext('2d'); fn(g, size); texs[name] = c; }
function noise(g, S, n, a, b, r0, r1, al) { for (let i = 0; i < n; i++) { const x = Math.random() * S, y = Math.random() * S, r = r0 + Math.random() * (r1 - r0); g.fillStyle = Math.random() < .5 ? a : b; g.globalAlpha = al * Math.random(); for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) if (x + ox > -r && x + ox < S + r && y + oy > -r && y + oy < S + r) { g.beginPath(); g.arc(x + ox, y + oy, r, 0, 7); g.fill(); } } g.globalAlpha = 1; }
function makePatterns() {
  pat('asphalt', 512, (g, S) => { g.fillStyle = '#47474a'; g.fillRect(0, 0, S, S); noise(g, S, 60, '#3a3a3d', '#525154', 20, 80, .35); noise(g, S, 5000, '#2e2e30', '#66656a', .5, 1.4, .5); g.strokeStyle = '#2b2b2d'; g.lineWidth = 1.2; for (let i = 0; i < 9; i++) { let x = Math.random() * S, y = Math.random() * S, a = Math.random() * 7; g.globalAlpha = .55; g.beginPath(); g.moveTo(x, y); for (let q = 0; q < 26; q++) { a += (Math.random() - .5) * 1.1; x += Math.cos(a) * 7; y += Math.sin(a) * 7; g.lineTo(x, y); } g.stroke(); } g.globalAlpha = 1; });
  pat('walk', 512, (g, S) => { g.fillStyle = '#a29e96'; g.fillRect(0, 0, S, S); const n = 4, q = S / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = 156 + Math.random() * 9; g.fillStyle = `rgb(${v},${v - 4},${v - 12})`; g.fillRect(i * q, j * q, q, q); } noise(g, S, 1800, '#7c786f', '#b6b2a8', .5, 1.6, .5); noise(g, S, 40, '#6f6b64', '#5f5c57', 1.5, 3.5, .7); g.strokeStyle = '#716d66'; g.lineWidth = 2.4; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * q, 0); g.lineTo(i * q, S); g.moveTo(0, i * q); g.lineTo(S, i * q); g.stroke(); } });
  pat('grass', 512, (g, S) => { g.fillStyle = '#58743a'; g.fillRect(0, 0, S, S); noise(g, S, 90, '#4a6530', '#6c8645', 15, 60, .3); noise(g, S, 7000, '#3f5a2a', '#83994f', .5, 1.8, .55); });
  pat('wood', 512, (g, S) => { g.fillStyle = '#4c5a33'; g.fillRect(0, 0, S, S); noise(g, S, 120, '#55482f', '#3e5228', 12, 50, .4); noise(g, S, 5000, '#33421f', '#7a6b46', .6, 2.2, .5); });
  pat('plaza', 512, (g, S) => { const n = 16, q = S / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = 150 + Math.random() * 13; g.fillStyle = `rgb(${v},${v - 5},${v - 14})`; g.fillRect(((i + (j % 2) * .5) * q) % S, j * q, q - 1.4, q - 1.4); if (i === n - 1 && j % 2) g.fillRect(-q * .5, j * q, q - 1.4, q - 1.4); } noise(g, S, 900, '#6f6b62', '#bbb', .5, 1.5, .4); });
}
const ROT = -28.9 * Math.PI / 180;
function pattern(g, name, metres) { const p = g.createPattern(texs[name], 'repeat'), s = metres / 512; p.setTransform(new DOMMatrix().rotateSelf(-ROT * 180 / Math.PI).scaleSelf(s, s)); return p; }
function offLine(g, e, o, s0, s1) { // polyline shifted sideways between two distances
  const { p, c } = e, n = c.length; let st = false; if (s1 - s0 < .3) return;
  for (let i = 1; i < n; i++) {
    if (c[i] <= s0 || c[i - 1] >= s1) continue; const L = c[i] - c[i - 1] || 1e-6, tx = (p[2 * i] - p[2 * i - 2]) / L, tz = (p[2 * i + 1] - p[2 * i - 1]) / L, a = Math.max(0, s0 - c[i - 1]), b = Math.min(L, s1 - c[i - 1]), x = p[2 * i - 2] - tz * o, z = p[2 * i - 1] + tx * o;
    st ? g.lineTo(x + tx * a, z + tz * a) : g.moveTo(x + tx * a, z + tz * a); st = true; g.lineTo(x + tx * b, z + tz * b);
  }
}
function marks(g, e) {
  const nm = city.names[e.n], ly = layout(e, nm), a = e.ta ? e.ta + 5 : 0, b = e.L - (e.tb ? e.tb + 5 : 0), W = '#d9d7ce', Y = '#d8a62c'; if (e.k < 1 || e.k > 6 && e.k !== 10) return;
  const line = (o, w, col, dash) => { g.beginPath(); offLine(g, e, o, a, b); g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash || []); g.stroke(); };
  g.lineCap = 'butt'; g.globalAlpha = .86;
  if (b > a) {
    if (ly.bike) { g.globalAlpha = .8; line(-e.w + 1.25, 1.9, '#3f7a4c'); g.globalAlpha = .86; line(-e.w + 2.3, .13, W); line(-e.w + 2.95, .13, W); line(-e.w + .2, .1, W); }
    if (e.ow) for (let i = 1; i < ly.lanes.length; i++) line((ly.lanes[i - 1].o + ly.lanes[i].o) / 2, .13, W, [3, 6]);
    else if (e.w > 3.6) { line(-.13, .11, Y); line(.13, .11, Y); const r = ly.lanes.filter(l => l.d > 0); for (let i = 1; i < r.length; i++) { const o = (r[i - 1].o + r[i].o) / 2; line(o, .13, W, [3, 6]); line(-o, .13, W, [3, 6]); } }
    if (ly.pr && e.w > 6.5) line(ly.r, .1, W); if (ly.pl && e.w > 6.5) line(ly.l, .1, W);
  }
  if (e.L > 24 && e.k >= 2) for (const end of [0, 1]) {
    const t = end ? e.tb : e.ta; if (!t) continue; if (e.k >= 5 && hash(e.id * 2 + end) < .25) continue;
    const s0 = end ? e.L - t - 3.2 : t + .1, s1 = s0 + 3.1; g.globalAlpha = .85; g.beginPath(); for (let o = -e.w + .55; o < e.w - .3; o += 1.15) offLine(g, e, o, s0, s1); g.strokeStyle = W; g.lineWidth = .55; g.setLineDash([]); g.stroke();
    const inb = end ? e.ow >= 0 : e.ow <= 0; if (inb) { const s = end ? s0 - 1.5 : s1 + 1.1, l = e.ow ? -e.w + .4 : end ? .25 : -e.w + .4, r = e.ow ? e.w - .4 : end ? e.w - .4 : -.25; g.beginPath(); const q = [0, 0]; for (let o = l; o < r; o += .3) offLine(g, e, o + .15, s, s + .42); g.lineWidth = .32; g.stroke(); }
  }
  // utility covers and patches
  g.setLineDash([]); g.globalAlpha = .8; const n = e.L / 24 | 0; for (let i = 0; i < n; i++) { const s = (i + hash(e.id * 7 + i)) * 24, o = (hash(e.id * 11 + i) - .5) * e.w * 1.3; let q = 1; while (q < e.c.length - 1 && e.c[q] < s) q++; const L = e.c[q] - e.c[q - 1] || 1, tx = (e.p[2 * q] - e.p[2 * q - 2]) / L, tz = (e.p[2 * q + 1] - e.p[2 * q - 1]) / L, x = e.p[2 * q - 2] + tx * (s - e.c[q - 1]) - tz * o, z = e.p[2 * q - 1] + tz * (s - e.c[q - 1]) + tx * o; if (hash(e.id * 13 + i) < .55) { g.fillStyle = '#2a2a2b'; g.beginPath(); g.arc(x, z, .38, 0, 7); g.fill(); g.strokeStyle = '#5c5b59'; g.lineWidth = .06; g.stroke(); } else { g.save(); g.translate(x, z); g.rotate(Math.atan2(tz, tx)); g.globalAlpha = .35; g.fillStyle = '#232325'; g.fillRect(-1.6 - hash(i) * 2, -.7, 3.4 + hash(i) * 3, 1.5); g.restore(); } }
  g.globalAlpha = 1;
}
const AC = { 1: 'grass', 2: 'grass', 3: 'wood', 4: '#6d7f4a', 5: '#7d6f68', 6: 'plaza', 7: '#1c3f66', 8: '#77736b', 9: '#8a4a3a', 10: '#b8a983', 11: '#8a7f6d' };
function ground(x0, z0, size, res, det) {
  const cv = new OffscreenCanvas(res, res), g = cv.getContext('2d'), s = res / size, fine = s >= 1.5, near = s >= 4;
  g.setTransform(s, 0, 0, s, -x0 * s, -z0 * s); g.save(); g.clip(coast, 'evenodd');
  g.fillStyle = fine ? pattern(g, 'walk', 6) : '#9d9991'; g.fillRect(x0, z0, size, size);
  const ks = []; for (let i = Math.floor((x0 - 12) / C); i <= Math.floor((x0 + size + 12) / C); i++) for (let j = Math.floor((z0 - 12) / C); j <= Math.floor((z0 + size + 12) / C); j++) if (city.chunks[i + ',' + j]) ks.push([i, j, chunkPaths(i + ',' + j)]);
  const each = f => { for (const [i, j, c] of ks) { g.save(); g.translate(i * C, j * C); f(c, i + ',' + j); g.restore(); } };
  each(c => { for (const [t, P] of c.a) { const q = AC[t]; g.fillStyle = q[0] === '#' ? q : fine ? pattern(g, q, q === 'plaza' ? 5 : 9) : { grass: '#58743a', wood: '#4c5a33', plaza: '#9a958b' }[q]; g.fill(P, 'evenodd'); if (near && (t === 4 || t === 5)) { g.strokeStyle = '#d8d5ca'; g.lineWidth = .12; g.stroke(P); } } });
  g.lineCap = 'round'; g.lineJoin = 'round';
  each(c => { for (const id in c.l) { const [t, w] = id.split(':').map(Number), P = c.l[id]; if (t === 2) { g.strokeStyle = fine ? pattern(g, 'plaza', 5) : '#9a958b'; g.lineWidth = w / 5; g.stroke(P); continue; } if (near) { g.strokeStyle = t === 3 ? '#8d8a82' : 'rgba(60,58,50,.5)'; g.lineWidth = w / 5 + (t === 3 ? .5 : .25); g.stroke(P); } g.strokeStyle = t === 1 || t === 3 ? (fine ? pattern(g, 'asphalt', 10) : '#4a4a4c') : t === 4 ? '#8c877c' : '#8f8b82'; g.lineWidth = w / 5; g.stroke(P); if (near && t === 1) { g.strokeStyle = '#d8a62c'; g.lineWidth = .1; g.setLineDash([1.2, 1.8]); g.stroke(P); g.setLineDash([]); } if (near && t === 3) { g.strokeStyle = '#d9d7ce'; g.lineWidth = .11; g.setLineDash([2, 4]); g.stroke(P); g.setLineDash([]); } } });
  if (near) { // tree pits
    each((c, k) => { g.fillStyle = '#4b3f30'; for (const [x, z, t] of city.chunks[k].t) if (!t) { g.save(); g.translate(x / 10, z / 10); g.rotate(-ROT); g.fillRect(-.75, -.75, 1.5, 1.5); g.strokeStyle = '#77736a'; g.lineWidth = .12; g.strokeRect(-.75, -.75, 1.5, 1.5); g.restore(); } });
    each(c => { g.save(); g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = 1.6 * s; g.fillStyle = '#55524d'; g.fill(c.b, 'evenodd'); g.restore(); });
  } else each(c => { g.fillStyle = '#5a5752'; g.fill(c.b, 'evenodd'); });
  if (fine) each(c => { g.strokeStyle = 'rgba(25,25,25,.55)'; g.lineWidth = .62; g.stroke(c.r); g.strokeStyle = '#c3beb2'; g.lineWidth = .4; g.stroke(c.r); });
  each(c => { g.fillStyle = fine ? pattern(g, 'asphalt', 10) : '#48484a'; g.fill(c.r, 'evenodd'); });
  if (near) each(c => { g.save(); g.clip(c.r, 'evenodd'); g.strokeStyle = 'rgba(20,20,22,.34)'; g.lineWidth = 1.1; g.stroke(c.r); g.strokeStyle = 'rgba(20,20,22,.4)'; g.lineWidth = .35; g.stroke(c.r); g.restore(); });
  if (fine && !det) { const seen = new Set(); for (const [i, j] of ks) for (const id of byChunk.get(i + ',' + j) || []) if (!seen.has(id)) { seen.add(id); const e = E[id]; if (e.x1 > x0 - 12 && e.x0 < x0 + size + 12 && e.z1 > z0 - 12 && e.z0 < z0 + size + 12) marks(g, e); } }
  g.restore(); return cv.transferToImageBitmap();
}
/** Street edges and chunks that touch a square of ground. */
function around(x0, z0, size) {
  const es = [], ch = [], seen = new Set(); for (let i = Math.floor((x0 - 12) / C); i <= Math.floor((x0 + size + 12) / C); i++) for (let j = Math.floor((z0 - 12) / C); j <= Math.floor((z0 + size + 12) / C); j++) { const k = i + ',' + j; if (!city.chunks[k]) continue; ch.push([i, j, city.chunks[k]]); for (const id of byChunk.get(k) || []) if (!seen.has(id)) { seen.add(id); const e = E[id]; if (e.x1 > x0 - 12 && e.x0 < x0 + size + 12 && e.z1 > z0 - 12 && e.z0 < z0 + size + 12) es.push(e); } }
  return { es, ch };
}
onmessage = ({ data: m }) => {
  if (m.t === 'init') {
    city = JSON.parse(new TextDecoder().decode(m.buf)); clearBridges(city); gh = makeTerrain(city.grid, city.h); byChunk = new Map();
    E = city.edges.map((e, i) => { const o = makeEdge(e, i); o.x0 = o.z0 = 1e9; o.x1 = o.z1 = -1e9; for (let q = 0; q < o.p.length; q += 2) { o.x0 = Math.min(o.x0, o.p[q]); o.x1 = Math.max(o.x1, o.p[q]); o.z0 = Math.min(o.z0, o.p[q + 1]); o.z1 = Math.max(o.z1, o.p[q + 1]); } for (let a = Math.floor((o.x0 - 12) / C); a <= Math.floor((o.x1 + 12) / C); a++) for (let b = Math.floor((o.z0 - 12) / C); b <= Math.floor((o.z1 + 12) / C); b++) { const k = a + ',' + b; byChunk.has(k) ? byChunk.get(k).push(i) : byChunk.set(k, [i]); } return o; });
    coast = new Path2D(); for (const r of city.coast) { for (let i = 0; i < r.length; i += 2) i ? coast.lineTo(r[i] / 10, r[i + 1] / 10) : coast.moveTo(r[i] / 10, r[i + 1] / 10); coast.closePath(); }
    makePatterns(); postMessage({ t: 'ready' });
  } else if (m.t === 'geo') { const o = chunkGeo(m.k, m.lod), tr = Object.values(o.g).map(a => a.buffer); o.t = 'geo'; postMessage(o, tr); }
  else if (m.t === 'outer') { const g = outerGeo(); postMessage({ t: 'outer', g }, Object.values(g).map(a => a.buffer)); }
  else if (m.t === 'ground') { const b = ground(m.x0, m.z0, m.size, m.res, m.det), o = { t: 'ground', id: m.id, b }, tr = [b]; if (m.det) { const { es, ch } = around(m.x0, m.z0, m.size); Object.assign(o, tileMarks(m.x0, m.z0, m.size, gh, es, city.names, ch)); for (const g of [o.mk, o.kb]) tr.push(...Object.values(g).map(a => a.buffer)); } postMessage(o, tr); }
};
