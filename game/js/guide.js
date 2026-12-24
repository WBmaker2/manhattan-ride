// Turn-by-turn directions worked out from the route itself.
const ang = a => Math.atan2(Math.sin(a), Math.cos(a));
export const shortName = n => n.replace(/^East /, 'E ').replace(/^West /, 'W ').replace('Street', 'St').replace('Avenue', 'Ave').replace('Boulevard', 'Blvd').replace('Broadway', 'Bdwy').replace('Place', 'Pl').replace('Drive', 'Dr').replace('Parkway', 'Pkwy');
/** Finds the places where the path bends, and names the street that follows. path is [[x, z], ...]. */
export function findTurns(P, streetAt) {
  const c = [0], T = []; for (let i = 1; i < P.length; i++) c.push(c[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const L = c[c.length - 1];
  let j = 0; const pt = s => { s = Math.min(L, Math.max(0, s)); while (j < P.length - 2 && c[j + 1] < s) j++; while (j > 0 && c[j] > s) j--; const t = (s - c[j]) / (c[j + 1] - c[j] || 1); return [P[j][0] + (P[j + 1][0] - P[j][0]) * t, P[j][1] + (P[j + 1][1] - P[j][1]) * t]; };
  const W = 13, bend = s => { const a = pt(s - W), m0 = pt(s - 2), m1 = pt(s + 2), b = pt(s + W); return ang(Math.atan2(b[0] - m1[0], -(b[1] - m1[1])) - Math.atan2(m0[0] - a[0], -(m0[1] - a[1]))); };
  for (let s = W; s < L - 8; s += 3) {
    let a = bend(s); if (Math.abs(a) < .52) continue; let best = s, u = s; while (u < L - 8 && u < s + 34) { u += 3; const q = bend(u); if (Math.abs(q) > Math.abs(a) && Math.sign(q) === Math.sign(a)) { a = q; best = u; } if (Math.abs(q) < .3) break; }
    const from = streetAt(...pt(best - 22)), to = streetAt(...pt(best + 22)); if (Math.abs(a) > .8 || from !== to) T.push({ s: best, a, to, kind: Math.abs(a) > 2.5 ? 'uturn' : (a > 0 ? 'right' : 'left') + (Math.abs(a) < .95 ? '-slight' : '') }); s = u + 6;
  }
  return { turns: T, c, L };
}
export const TURN = { left: '좌회전', right: '우회전', 'left-slight': '왼쪽 길', 'right-slight': '오른쪽 길', uturn: '유턴' };
export const TURN_ICON = { left: 'M17 21V12H7M11 7l-5 5 5 5', right: 'M7 21V12h10M13 7l5 5-5 5', 'left-slight': 'M15 21V14L7 6M7 12V5.5h6.5', 'right-slight': 'M9 21V14l8-8M17 12V5.5h-6.5', uturn: 'M17 21V10a5 5 0 0 0-10 0v6M3 12l4 4 4-4', ahead: 'M12 21V5M6 11l6-6 6 6', flag: 'M6 21V4h11l-2.5 4L17 12H6' };
export const dist = m => m < 40 ? '잠시 후' : m < 1000 ? `${Math.round(m / 10) * 10} m 앞` : `${(m / 1000).toFixed(1)} km 앞`;
