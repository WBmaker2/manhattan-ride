// Records a timed ride as small numbers and plays the best one back beside the rider.
import * as THREE from 'three';
import { Player } from './player.js';
const DT = .25;
export class Ghost {
  constructor(world, scene, store) { this.w = world; this.scene = scene; this.store = store; this.rec = null; this.run = null; this.mat = new THREE.MeshBasicMaterial({ color: 0x7fe9ff, transparent: true, opacity: .34, depthWrite: false }); }
  /** Begin recording a course and, if there is a best ride for it, load that ride. */
  begin(course, ride = 'bike') { this.course = course; this.rec = { t: 0, a: [] }; const g = this.store.get('ghost.' + course, null); this.run = g && Array.isArray(g.d) ? this.unpack(g) : null; if (this.run && !this.p) { this.p = new Player(this.w, this.scene, this.mat); } if (this.p) { this.p.setRide(ride); this.p.g.visible = !!this.run; } this.k = 0; }
  unpack(g) { const n = g.d.length / 5, o = []; let v = [0, 0, 0, 0, 0]; for (let i = 0; i < n; i++) { v = v.map((q, j) => q + g.d[i * 5 + j]); o.push([v[0] / 20, v[1] / 20, v[2] / 20, v[3] / 100, v[4] / 5]); } return { time: g.t, pts: o }; }
  step(t, dt, p, left) {
    if (!this.rec) return; const r = this.rec; while (r.t <= t) { r.a.push([Math.round(p.x * 20), Math.round(p.z * 20), Math.round(p.y * 20), Math.round(p.h * 100), Math.round(left * 5)]); r.t += DT; }
    const g = this.run; if (!g) return; const u = t / DT, i = Math.min(g.pts.length - 1, u | 0), q = g.pts[i], n = g.pts[Math.min(g.pts.length - 1, i + 1)], f = Math.min(1, u - i), G = this.p; const ox = G.x, oz = G.z; G.x = q[0] + (n[0] - q[0]) * f; G.z = q[1] + (n[1] - q[1]) * f; G.y = q[2] + (n[2] - q[2]) * f; let dh = n[3] - q[3]; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); G.h = q[3] + dh * f; const d = Math.min(3, Math.hypot(G.x - ox, G.z - oz)); G.dist += d; G.v = d / Math.max(dt, .001); G.lean = -Math.max(-.5, Math.min(.5, 0)); G.crank += d * 1.15; G.pose(dt); G.g.visible = Math.hypot(G.x - p.x, G.z - p.z) > 1.2;
    while (this.k < g.pts.length - 1 && g.pts[this.k][4] > left) this.k++; this.gap = t - this.k * DT; // plus means behind the ghost
  }
  /** Ends the ride; keeps it if it is the new best. */
  finish(t, best) { const r = this.rec; this.rec = null; if (this.p) this.p.g.visible = false; this.run = null; if (!best || !r) return; let v = [0, 0, 0, 0, 0]; const d = []; for (const a of r.a) { for (let j = 0; j < 5; j++) d.push(a[j] - v[j]); v = a; } this.store.set('ghost.' + this.course, { t, d }); }
  stop() { this.rec = null; this.run = null; if (this.p) this.p.g.visible = false; }
}
