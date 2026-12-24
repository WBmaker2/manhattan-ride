// Things to buy with delivery money. Colours are sRGB hex and go straight onto the Blender materials.
export const PARTS = [
  { id: 'frame', ko: '차체', items: [['red', '브루클린 레드', 0, '#c43a22'], ['navy', '허드슨 네이비', 40, '#17355f'], ['mint', '리버티 민트', 60, '#6fb8a2'], ['yellow', '택시 옐로', 90, '#f0b21a'], ['violet', '재즈 바이올렛', 120, '#5b3a92'], ['chrome', '크라이슬러 크롬', 260, '#dfe3e6', { metal: 1, rough: .14 }], ['gold', '5번가 골드', 400, '#d9a441', { metal: 1, rough: .2 }]] },
  { id: 'jersey', ko: '저지', items: [['blue', '기본 블루', 0, '#2f6f8f'], ['white', '화이트', 25, '#eceae4'], ['black', '블랙', 25, '#1a1b1e'], ['orange', '선셋 오렌지', 45, '#e2662a'], ['green', '센트럴 그린', 45, '#2f7a48'], ['pink', '네온 핑크', 80, '#ee4f8b']] },
  { id: 'helmet', ko: '헬멧', items: [['white', '화이트', 0, '#f1efe9'], ['black', '매트 블랙', 20, '#1b1c1f', { rough: .7 }], ['red', '레드', 30, '#c5281f'], ['sky', '스카이', 30, '#5fa8d8'], ['gold', '골드', 200, '#d9a441', { metal: 1, rough: .22 }]] },
  { id: 'bag', ko: '배낭', items: [['amber', '앰버', 0, '#c98a2b'], ['ink', '잉크', 20, '#23262d'], ['forest', '포레스트', 30, '#2d5a3c'], ['coral', '코랄', 40, '#e56a54']] },
  { id: 'tyre', ko: '타이어와 안장', items: [['black', '블랙', 0, '#141414'], ['cream', '크림', 50, '#d8c9a4'], ['blue', '블루', 70, '#24549c'], ['red', '레드', 70, '#a02a22']] }];
const MAT = { frame: ['frame', 'PAINT'], jersey: 'SHIRT', helmet: 'HELMET', bag: 'BAG', tyre: 'rubber' };
export class Garage {
  constructor(store) { this.store = store; const g = store.get('garage', {}); this.own = new Set(g.own || []); this.use = { frame: 'red', jersey: 'blue', helmet: 'white', bag: 'amber', tyre: 'black', ...g.use }; this.cash = g.cash ?? 0; }
  save() { this.store.set('garage', { own: [...this.own], use: this.use, cash: Math.round(this.cash * 100) / 100 }); }
  earn(v) { this.cash += v; this.save(); }
  owned(p, i) { return !i[2] || this.own.has(p.id + ':' + i[0]); }
  /** Puts an item on, paying for it first if needed. Returns 'poor', 'bought' or 'on'. */
  pick(p, i) { let r = 'on'; if (!this.owned(p, i)) { if (this.cash < i[2]) return 'poor'; this.cash -= i[2]; this.own.add(p.id + ':' + i[0]); r = 'bought'; } this.use[p.id] = i[0]; this.save(); return r; }
  dress(player, look = this.use) { for (const p of PARTS) { const i = p.items.find(q => q[0] === look[p.id]) || p.items[0], l = [MAT[p.id]].flat(); for (const n of l) { const m = player.mats[n]; if (!m) continue; m.userData.r0 ??= m.roughness; m.userData.m0 ??= m.metalness; m.color.set(i[3]); m.roughness = i[4]?.rough ?? m.userData.r0; m.metalness = i[4]?.metal ?? m.userData.m0; } } }
}
