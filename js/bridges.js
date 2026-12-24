// The five East River and Hudson crossings: where the Blender decks are, how high they run, and how they join the streets.
// The numbers repeat source/landmarks.py. s is the distance along the deck from the middle of the river, positive in direction d.
const hang = (half, deck, land, e0 = 6, e1 = 6) => s => { const a = Math.abs(s); return a <= half ? deck + 3 * (1 - (a / half) ** 2) : deck - (deck - (s > 0 ? e1 : e0)) * Math.min(1, (a - half) / (land - half)); };
const queens = s => s > -503 && s < 589 ? 40 : Math.max(5, 40 - (Math.min(Math.abs(s + 383), Math.abs(s - 469)) - 120) * .075);
export const BRIDGES = [
  { name: 'Brooklyn Bridge', ko: '브루클린 브리지', far: '브루클린 쪽 광장', m: [-957.1, 5760.8], d: [-.69305, -.72089], man: 1, s0: -850, s1: 850, w: 26, top: hang(243, 40, 850), text: '1883년에 완공된 현수교입니다. 다리를 건너 이스트강과 로어 맨해튼의 스카이라인을 돌아보실 수 있습니다.' },
  { name: 'Manhattan Bridge', ko: '맨해튼 브리지', far: '덤보 쪽 광장', m: [-431.8, 5650.1], d: [-.38656, -.92227], man: 1, s0: -880, s1: 880, w: 36, top: hang(224, 41, 880), text: '1909년에 개통한 푸른 강철 다리입니다. 남쪽으로 브루클린 브리지가 나란히 보입니다.' },
  { name: 'Williamsburg Bridge', ko: '윌리엄스버그 브리지', far: '윌리엄스버그 쪽 광장', m: [1138.2, 4936.7], d: [-.92958, -.36862], man: 1, s0: -900, s1: 900, w: 36, top: hang(244, 41, 900), text: '1903년 개통 당시 세계에서 가장 긴 현수교였습니다. 로어 이스트 사이드와 브루클린을 잇습니다.' },
  { name: 'Queensboro Bridge', ko: '퀸스보로 브리지', far: '롱아일랜드시티 쪽 광장', m: [2584.5, 104], d: [.86336, .50459], man: -1, s0: -860, s1: 985, w: 30, top: queens, text: '1909년에 완공된 캔틸레버 다리로, 루스벨트 아일랜드 위를 지나 퀸스로 이어집니다.' },
  { name: 'George Washington Bridge', ko: '조지 워싱턴 브리지', far: '뉴저지 쪽 광장', m: [2739.2, -10399.3], d: [-.96157, -.27457], man: -1, s0: -880, s1: 880, w: 36, top: hang(533.5, 65, 880, 44, 50), text: '허드슨강을 가로지르는 가장 큰 현수교입니다. 강 상류의 절벽 팰리세이즈가 보입니다.' },
];
/** Bike lane on the deck: distance from the centre line and half width. */
for (const b of BRIDGES) { b.lane = b.w / 2 - 2.6; b.half = 1.9; b.farS = b.man > 0 ? b.s0 : b.s1; b.nearS = b.man > 0 ? b.s1 : b.s0; }
export const PLAZA = 22;
export const toBridge = (b, x, z) => { const u = x - b.m[0], v = z - b.m[1]; return [u * b.d[0] + v * b.d[1], -u * b.d[1] + v * b.d[0]]; };
export const fromBridge = (b, s, o) => [b.m[0] + b.d[0] * s - b.d[1] * o, b.m[1] + b.d[1] * s + b.d[0] * o];
/** True where a building across the river would stand on the approach or the plaza. */
export function blocked(x, z, r) { for (const b of BRIDGES) { const [s, o] = toBridge(b, x, z), e = b.farS - b.man * PLAZA; if (Math.hypot(s - e, o - b.lane) < PLAZA + 14 + r) return true; if (s * b.man < 0 && s > b.s0 - 5 && s < b.s1 + 5 && Math.abs(o) < b.w / 2 + 4 + r) return true; } return false; }
const D = 512;
/** Takes the buildings, trees and lamps off the strips where the bridges land. Page and worker both call it. */
export function clearBridges(city) {
  let n = 0; const inside = (x, z, pad) => BRIDGES.some(b => { const [s, o] = toBridge(b, x, z); return s > b.s0 - 30 && s < b.s1 + 30 && Math.abs(o) < b.w / 2 + pad; });
  for (const [k, ch] of Object.entries(city.chunks)) {
    const [i, j] = k.split(',').map(Number), X = i * D, Z = j * D; if (!BRIDGES.some(b => { const [s, o] = toBridge(b, X + D / 2, Z + D / 2); return s > b.s0 - 420 && s < b.s1 + 420 && Math.abs(o) < 400; })) continue;
    ch.b = ch.b.filter(b => { const r = b[9][0]; let x = 0, z = 0, cx = 0, cz = 0, hit = false; for (let q = 0; q < r.length; q += 2) { x += r[q]; z += r[q + 1]; cx += x; cz += z; if (inside(X + x / 10, Z + z / 10, 1)) hit = true; } if (inside(X + cx / 5 / r.length, Z + cz / 5 / r.length, 1)) hit = true; if (hit) n++; return !hit; });
    ch.t = ch.t.filter(t => !inside(X + t[0] / 10, Z + t[1] / 10, 5)); ch.p = ch.p.filter(t => !inside(X + t[1] / 10, Z + t[2] / 10, 3));
  }
  return n;
}
