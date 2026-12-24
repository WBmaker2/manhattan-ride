// Best times. They are kept on this device only; the game talks to no server.
export const COURSES = { park: { name: '센트럴 파크 한 바퀴', km: '9.8 km' }, bridge: { name: '브루클린 브리지 스프린트', km: '1.7 km' } };
export class Board {
  constructor(store) { this.store = store; }
  get name() { return this.store.get('nick', ''); }
  set name(v) { this.store.set('nick', String(v).trim().slice(0, 16)); }
  mine(course) { return this.store.get('board.' + course, []); }
  /** Saves a time and returns its rank. */
  add(course, time) { const row = { name: this.name || '라이더', time: Math.round(time * 100) / 100, at: Date.now() }, l = [...this.mine(course), row].sort((a, b) => a.time - b.time).slice(0, 20); this.store.set('board.' + course, l); return l.indexOf(row) + 1; }
}
