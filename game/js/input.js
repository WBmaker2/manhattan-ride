// Keyboard, gamepad and on-screen joystick behind one set of actions. Every key can be changed in the settings.
export const ACTIONS = [
  ['f', '페달, 가속, 앞으로', ['KeyW', 'ArrowUp']], ['b', '브레이크, 뒤로', ['KeyS', 'ArrowDown', 'Space']], ['l', '왼쪽', ['KeyA', 'ArrowLeft']], ['r', '오른쪽', ['KeyD', 'ArrowRight']], ['s', '전력 질주, 빠르게', ['ShiftLeft', 'ShiftRight']],
  ['bell', '벨, 경적, 헬리콥터 조명', ['KeyB', 'KeyH']], ['view', '시점 바꾸기', ['KeyC']], ['map', '지도', ['KeyM']], ['photo', '사진 모드', ['KeyO']], ['info', '주행 정보 펼치기', ['KeyI']], ['ebike', '전기 자전거', ['KeyE']], ['ride', '탈것 바꾸기', ['KeyV']], ['auto', '투어 자율 주행', ['KeyT']], ['slow', '자율 주행 느리게', ['Minus', 'NumpadSubtract']], ['fast', '자율 주행 빠르게', ['Equal', 'NumpadAdd']], ['up', '헬리콥터 상승', ['KeyE', 'PageUp']], ['dn', '헬리콥터 하강', ['KeyQ', 'PageDown']], ['mini', '미니맵: 주변과 섬 전체', ['KeyN']], ['reset', '도로로 복귀', ['KeyR']], ['pause', '일시 정지', ['KeyP']]];
const HOLD = new Set(['f', 'b', 'l', 'r', 's', 'up', 'dn']), FLY = new Set(['up', 'dn']); // up and down only count in the air, where the e-bike key is free
const NAMES = { Space: '스페이스', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', ShiftLeft: 'Shift', ShiftRight: '오른쪽 Shift', ControlLeft: 'Ctrl', AltLeft: 'Alt', Minus: '-', Equal: '+', Enter: 'Enter', Tab: 'Tab' };
export const keyName = c => NAMES[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, '키패드 ');
export class Input {
  constructor(store, fire) {
    this.store = store; this.fire = fire; this.key = {}; this.touch = { x: 0, y: 0, p: 0, b: 0, s: 0 }; this.air = false; this.pad = null; this.was = []; this.out = { pedal: 0, brake: 0, steer: 0, sprint: false, lift: 0 }; this.look = [0, 0]; this.last = 'key'; this.capture = null; this.enabled = () => true;
    const saved = store.get('keys', {}); this.bind = {}; for (const [a, , d] of ACTIONS) this.bind[a] = Array.isArray(saved[a]) && saved[a].length ? saved[a] : d.slice();
    addEventListener('keydown', e => this.down(e)); addEventListener('keyup', e => { const a = this.action(e.code); if (HOLD.has(a)) this.key[a] = 0; }); addEventListener('blur', () => { for (const k in this.key) this.key[k] = 0; });
    addEventListener('gamepadconnected', e => this.fire('pad', e.gamepad.id)); addEventListener('gamepaddisconnected', () => { this.pad = null; this.fire('unpad'); });
  }
  action(code) { if (this.air) { for (const a of FLY) if (this.bind[a].includes(code)) return a; if (code === 'Space' && this.bind.b.includes(code)) return 'up'; } for (const a in this.bind) if (!FLY.has(a) && this.bind[a].includes(code)) return a; return null; }
  label(a) { return keyName(this.bind[a][0]); }
  down(e) {
    if (this.capture) { e.preventDefault(); e.stopPropagation(); const f = this.capture; this.capture = null; f(e.code === 'Escape' ? null : e.code); return; }
    if (e.target.matches?.('input,select,textarea') && e.code !== 'Escape') return; if (e.code === 'Escape') { if (!e.repeat) this.fire('esc'); return; } const a = this.action(e.code); if (!a || e.ctrlKey || e.metaKey) return; if (e.target.matches?.('button') && (e.code === 'Space' || e.code === 'Enter')) return;
    if (HOLD.has(a)) { this.key[a] = 1; if (this.enabled()) { e.preventDefault(); this.last = 'key'; } } else if (!e.repeat) this.fire(a);
  }
  /** Waits for the next key and gives it to an action. Whoever had that key loses it. */
  rebind(a, done) { this.capture = code => { if (code) { for (const k in this.bind) if (k !== a && !(FLY.has(a) && k === 'ebike' || FLY.has(k) && a === 'ebike') && this.bind[k].includes(code)) { this.bind[k] = this.bind[k].filter(c => c !== code); if (!this.bind[k].length) this.bind[k] = [this.bind[a][0]]; } this.bind[a] = [code]; this.store.set('keys', this.bind); } done(); }; }
  resetKeys() { for (const [a, , d] of ACTIONS) this.bind[a] = d.slice(); this.store.set('keys', {}); }
  poll() { // standard mapping: RT/A pedal, LT/B brake, left stick steers, right stick looks
    const g = [...(navigator.getGamepads?.() || [])].find(p => p && p.connected && p.mapping === 'standard') || null; this.pad = g; this.look[0] = this.look[1] = 0; if (!g) return null;
    const dz = v => Math.abs(v) < .14 ? 0 : (v - Math.sign(v) * .14) / .86, b = i => g.buttons[i]?.value || (g.buttons[i]?.pressed ? 1 : 0), press = (i, a) => { const v = b(i) > .5; if (v && !this.was[i]) this.fire(a); this.was[i] = v; };
    press(2, 'bell'); press(3, 'view'); press(8, 'map'); press(9, 'pause'); press(4, 'reset'); press(5, 'photo'); this.look[0] = dz(g.axes[2] || 0); this.look[1] = dz(g.axes[3] || 0);
    const x = dz(g.axes[0] || 0) + (b(15) - b(14)), y = dz(g.axes[1] || 0) + (b(13) - b(12)), o = { y: -y, steer: -Math.sign(x) * Math.pow(Math.min(1, Math.abs(x)), 1.4), pedal: Math.max(b(7), b(0)), brake: Math.max(b(6), b(1)), sprint: b(10) > .5 || b(11) > .5 }; if (o.steer || o.pedal || o.brake || o.y) this.last = 'pad'; return o;
  }
  read(dt) {
    const k = this.key, t = this.touch, g = this.poll(), o = this.out; if (t.x || t.p || t.b || t.y) this.last = 'touch';
    if (this.air) { const y = t.y || g?.y || 0; o.pedal = Math.max(k.f || 0, y); o.brake = Math.max(k.b || 0, -y); o.lift = Math.min(1, Math.max(-1, (k.up || 0) - (k.dn || 0) + t.p - t.b + (g ? g.pedal - g.brake : 0))); } else { o.lift = 0;
    o.pedal = Math.max(k.f || 0, t.p, g?.pedal || 0); o.brake = Math.max(k.b || 0, t.b, g?.brake || 0); } o.sprint = !!(k.s || t.s || g?.sprint); const d = (k.l ? 1 : 0) - (k.r ? 1 : 0), an = t.x ? -t.x : g?.steer || 0, want = d || an; o.steer += (want - o.steer) * Math.min(1, dt * (d || !want ? 7 : 13)); return o;
  }
  /** Joystick: sideways travel steers; in the helicopter, up and down also mean forwards and back. The knob follows the thumb and springs back. */
  stick(base, knob) {
    let id = null, x0 = 0, y0 = 0; const R = 46, move = e => { let x = e.clientX - x0, y = e.clientY - y0; const l = Math.hypot(x, y); if (l > R) { x *= R / l; y *= R / l; } knob.style.transform = `translate(${x}px,${y}px)`; const v = x / R; this.touch.x = Math.abs(v) < .1 ? 0 : Math.sign(v) * Math.pow((Math.abs(v) - .1) / .9, 1.25); const w = -y / R; this.touch.y = Math.abs(w) < .18 ? 0 : Math.sign(w) * Math.min(1, (Math.abs(w) - .18) / .7); }, end = e => { if (e.pointerId !== id) return; id = null; this.touch.x = this.touch.y = 0; knob.style.transform = ''; };
    base.addEventListener('pointerdown', e => { e.preventDefault(); id = e.pointerId; base.setPointerCapture(id); const r = base.getBoundingClientRect(); x0 = r.left + r.width / 2; y0 = r.top + r.height / 2; move(e); }); base.addEventListener('pointermove', e => { if (e.pointerId === id) move(e); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) base.addEventListener(n, end);
  }
}
