export class Sound {
  constructor() { this.on = true; }
  start() {
    if (this.c) { this.c.resume(); return; } try { this.c = new AudioContext(); } catch { return; } const c = this.c, m = this.m = c.createGain(); m.gain.value = this.on ? .8 : 0; m.connect(c.destination);
    const nb = c.createBuffer(1, c.sampleRate * 4, c.sampleRate), d = nb.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = (l + .04 * w) / 1.02; d[i] = w * .35 + l * 2.2; }
    const loop = (type, f, q, g) => { const s = c.createBufferSource(); s.buffer = nb; s.loop = true; const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; const G = c.createGain(); G.gain.value = g; s.connect(b); b.connect(G); G.connect(m); s.start(0, Math.random() * 3); return { b, G }; };
    this.city = loop('lowpass', 210, .4, .16); this.hiss = loop('bandpass', 900, .5, .012); this.wind = loop('bandpass', 500, .6, 0); this.tyre = loop('bandpass', 160, 1.1, 0); this.rain = loop('highpass', 1400, .3, 0); this.nb = nb; this.tk = 0;
  }
  setOn(v) { this.on = v; if (this.m) this.m.gain.value = v ? .8 : 0; }
  tone(f, t0, dur, g, type = 'sine') { const c = this.c, o = c.createOscillator(), G = c.createGain(); o.type = type; o.frequency.value = f; G.gain.setValueAtTime(0, t0); G.gain.linearRampToValueAtTime(g, t0 + .004); G.gain.exponentialRampToValueAtTime(.0005, t0 + dur); o.connect(G); G.connect(this.m); o.start(t0); o.stop(t0 + dur); }
  tick() { if (this.c) this.tone(880, this.c.currentTime, .16, .07, 'triangle'); }
  bell() { if (!this.c) return; const t = this.c.currentTime; for (const k of [0, .16]) for (const [f, g] of [[2350, .16], [3720, .08], [5210, .04]]) this.tone(f, t + k, .9, g); }
  chime(up = true) { if (!this.c) return; const t = this.c.currentTime; (up ? [523, 659, 784, 1047] : [440, 330]).forEach((f, i) => this.tone(f, t + i * .11, .55, .12, 'triangle')); }
  honk(d) { if (!this.c) return; const t = this.c.currentTime, g = Math.min(.07, .7 / Math.max(6, d)); for (const f of [392, 494]) { this.tone(f, t, .4, g, 'sawtooth'); } }
  thud(v) { if (!this.c) return; const c = this.c, s = c.createBufferSource(), b = c.createBiquadFilter(), G = c.createGain(), t = c.currentTime; s.buffer = this.nb; b.type = 'lowpass'; b.frequency.value = 240; G.gain.setValueAtTime(Math.min(.9, v * .12), t); G.gain.exponentialRampToValueAtTime(.001, t + .3); s.connect(b); b.connect(G); G.connect(this.m); s.start(t, Math.random()); s.stop(t + .32); }
  update(dt, p, park, rain = 0) { if (!this.c) return; const t = this.c.currentTime, s = (a, v) => a.setTargetAtTime(v, t, .12); s(this.wind.G.gain, Math.min(.35, p.v * p.v * .0016)); s(this.wind.b.frequency, 350 + p.v * 45); s(this.tyre.G.gain, Math.min(.2, p.v * .016)); s(this.tyre.b.frequency, 110 + p.v * 16); s(this.city.G.gain, park || p.way ? .06 : .17); s(this.rain.G.gain, rain * .07); if (p.power < 20 && p.v > 1) { this.tk += dt * p.v * 1.9; if (this.tk > 1) { this.tk = 0; this.tone(2600 + Math.random() * 500, t, .018, .03, 'square'); } } }
}
