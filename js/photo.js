// Photo mode: the ride stops, the camera moves freely round the bike, and the picture is saved as a PNG.
export const FILTERS = [['원본', ''], ['필름', 'contrast(.94) saturate(.82) sepia(.18) brightness(1.05)'], ['흑백', 'grayscale(1) contrast(1.15)'], ['노을', 'sepia(.28) saturate(1.35) hue-rotate(-12deg)'], ['선명', 'contrast(1.12) saturate(1.25)'], ['새벽', 'saturate(.85) hue-rotate(12deg) brightness(1.03)']];
export class Photo {
  constructor(canvas, cam, world) { Object.assign(this, { canvas, cam, world, on: false }); this.pts = new Map(); this.f = 0; }
  open(p, yaw, d = 5) { this.on = true; this.p = p; this.yaw = yaw + 2.6; this.el = .16; this.d = d; this.h = 1.05; this.fov = 45; this.pan = 0; this.setFilter(0); }
  close() { this.on = false; this.canvas.style.filter = ''; this.pts.clear(); }
  setFilter(i) { this.f = i; this.canvas.style.filter = FILTERS[i][1]; }
  down(e) { this.pts.set(e.pointerId, [e.clientX, e.clientY]); }
  move(e) { const a = this.pts.get(e.pointerId); if (!a) return; if (this.pts.size === 1) { this.yaw -= (e.clientX - a[0]) * .006; this.el = Math.min(1.45, Math.max(-.2, this.el + (e.clientY - a[1]) * .005)); } else { const o = [...this.pts].find(([k]) => k !== e.pointerId)[1], l0 = Math.hypot(a[0] - o[0], a[1] - o[1]), l1 = Math.hypot(e.clientX - o[0], e.clientY - o[1]); this.zoom(l0 / Math.max(1, l1)); } this.pts.set(e.pointerId, [e.clientX, e.clientY]); }
  up(e) { this.pts.delete(e.pointerId); }
  zoom(k) { this.d = Math.min(this.p?.ride.air ? 140 : 60, Math.max(1.2, this.d * k)); }
  camera(look, dt) { this.yaw -= look[0] * dt * 2; this.el = Math.min(1.45, Math.max(-.2, this.el + look[1] * dt * 1.5)); const p = this.p, c = this.cam, x = p.x + Math.sin(this.yaw) * Math.cos(this.el) * this.d, z = p.z + Math.cos(this.yaw) * Math.cos(this.el) * this.d; let y = p.y + this.h + Math.sin(this.el) * this.d; y = Math.max(y, (p.way ? p.y : this.world.gh(x, z)) + .2); c.up.set(0, 1, 0); c.position.set(x, y, z); const s = this.pan * this.d * .5; c.lookAt(p.x + Math.cos(this.yaw) * s, p.y + this.h, p.z - Math.sin(this.yaw) * s); if (c.fov !== this.fov) { c.fov = this.fov; c.updateProjectionMatrix(); } }
  /** Call right after a frame has been drawn, in the same task. */
  save(caption) {
    const c = this.canvas, o = document.createElement('canvas'), g = o.getContext('2d'); o.width = c.width; o.height = c.height; if ('filter' in g) g.filter = FILTERS[this.f][1] || 'none'; g.drawImage(c, 0, 0); if ('filter' in g) g.filter = 'none';
    const s = Math.max(14, o.height * .026), m = s * 1.2; g.font = `700 ${s}px Overpass,"Noto Sans KR",sans-serif`; g.textBaseline = 'alphabetic'; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = s * .4; g.fillStyle = '#fff'; g.fillText(caption, m, o.height - m); g.textAlign = 'right'; g.globalAlpha = .85; g.fillText('맨하탄 라이드', o.width - m, o.height - m);
    return new Promise(r => o.toBlob(r, 'image/png'));
  }
}
const claudeSave = self.claude?.use?.('downloads'); // only inside a Claude artifact
export async function download(blob, name) {
  const d = await Promise.race([claudeSave, new Promise(r => setTimeout(r, 1500))]).catch(() => null); if (d) { await d.save({ filename: name, data: blob }); return; }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 9000);
}
