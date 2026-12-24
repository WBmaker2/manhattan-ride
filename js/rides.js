// What the player can ride. Lengths in metres, speeds in m/s. The bike has its own pedalling model in player.js.
// cir: collision circles along the body, R: their radius, hw/hl: half width and length, wb: wheelbase,
// air: flies (see heli.js), with back as its speed in reverse.
// auto: how many times its usual speed the autopilot goes at each setting (see PACES).
// eye: the first-person view point, down: how far that view looks down over ten metres.
export const RIDES = {
  bike: { ko: '자전거', note: '페달로 달리기', motor: false, wb: 1.02, lim: .62, grip: 5.2, R: .48, cir: [.42, -.42], hw: .32, hl: .9, rail: .32, D: [4.6, 0, 2.5, 24], H: [1.95, 0, 1.25, 30], ty: 1.32, eye: [0, 1.6, .38], down: 2.3, lamp: [0, .95, -.5], beam: 1, pace: 5.2, auto: [.65, 1, 1.35, 1.7, 2.1] },
  moto: { ko: '오토바이', note: '최고 130 km/h', motor: true, acc: 6.4, top: 25.5, boost: 9, max: 36.5, brake: 9.5, rev: 1.6, wb: 1.42, lim: .6, grip: 10, R: .5, cir: [.6, 0, -.6], hw: .4, hl: 1.05, rail: .4, D: [5.1, 0, 2.9, 26], H: [2, 0, 1.3, 32], ty: 1.25, eye: [0, 1.56, .06], down: 2.6, lamp: [0, .9, -.72], beam: 1.7, pace: 11, auto: [.6, 1, 1.4, 1.8, 2.3], idle: 38, span: 95, gears: [0, 8, 15, 22, 29, 44] },
  car: { ko: '자동차', note: '최고 150 km/h', motor: true, acc: 5.2, top: 28, boost: 7.2, max: 42, brake: 10.5, rev: 4.5, wb: 2.62, lim: .56, grip: 10, R: .93, cir: [1.24, 0, -1.24], hw: .95, hl: 2.2, rail: 1, D: [6.7, 0, 4.7, 30], H: [2.35, 0, 1.6, 36], ty: 1, eye: [-.37, 1.2, .3], down: 1.3, lamp: [0, .66, -2.25], beam: 2.2, pace: 10, auto: [.6, 1, 1.4, 1.8, 2.3], idle: 27, span: 58, gears: [0, 9, 17, 26, 36, 52] },
  heli: { ko: '헬리콥터', note: '하늘에서 구경', motor: true, air: true, acc: 8, top: 40, boost: 13, max: 72, brake: 13, back: 14, wb: 3, lim: 1, grip: 10, R: 4.6, cir: [0], hw: 1.3, hl: 5, rail: 5, D: [15.5, 0, 10, 44], H: [4.6, 0, 2.6, 17], ty: 2.1, eye: [.42, 1.93, -1.12], down: 2.6, lamp: [0, .5, -2.4], beam: 6, pace: 30, auto: [.5, 1, 1.25, 1.5, 1.8] } };
export const PACES = ['느린 속도', '보통 속도', '빠른 속도', '더 빠른 속도', '최고 속도'];
export const rideOf = id => RIDES[id] ? id : 'bike';
/** Records of each vehicle are kept apart. The bike keeps the names it always had. */
export const recKey = (k, id) => id === 'bike' ? k : `${k}.${id}`;
