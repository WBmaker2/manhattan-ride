import * as THREE from 'three';
import { U } from './materials.js';
// over: cloud cover, fog: extra density, rain/snow: precipitation, wet: how wet streets get, dim: how much sunlight is left
export const WEATHER = {
  clear: { ko: '맑음', over: 0, fog: 0, rain: 0, snow: 0, wet: 0, dim: 1 },
  cloudy: { ko: '흐림', over: .85, fog: .0002, rain: 0, snow: 0, wet: 0, dim: .28 },
  rain: { ko: '비', over: 1, fog: .0011, rain: 1, snow: 0, wet: 1, dim: .1 },
  fog: { ko: '안개', over: .9, fog: .0095, rain: 0, snow: 0, wet: .25, dim: .14 },
  snow: { ko: '눈', over: 1, fog: .0022, rain: 0, snow: 1, wet: .1, dim: .2 },
};
export const SEASONS = ['봄', '여름', '가을', '겨울'];
const mixTo = (a, b, k) => Math.abs(b - a) < k ? b : a + Math.sign(b - a) * k;
/** Eases between weather states, dries the streets slowly, and draws the falling rain or snow round the camera. */
export class Weather {
  constructor(scene) {
    this.now = { ...WEATHER.clear }; this.name = 'clear'; this.auto = false; this.left = 0; this.lie = 0; this.rainM = this.fall(5200, true); this.snowM = this.fall(4200, false); scene.add(this.rainM, this.snowM);
  }
  fall(n, rain) {
    const p = new Float32Array(n * (rain ? 6 : 3)), e = new Float32Array(n * (rain ? 2 : 1)); for (let i = 0; i < n; i++) { const v = [Math.random(), Math.random(), Math.random()]; if (rain) { p.set(v, i * 6); p.set(v, i * 6 + 3); e[2 * i + 1] = 1; } else { p.set(v, i * 3); e[i] = Math.random(); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aE', new THREE.BufferAttribute(e, 1));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { ...U, uCam: { value: new THREE.Vector3() }, uAmt: { value: 0 }, uTint: { value: new THREE.Color() } },
      vertexShader: rain ? `attribute float aE;uniform vec3 uCam;uniform float uTime,uAmt;varying float vA;void main(){ vec3 S=vec3(26.,17.,26.),v=vec3(1.6,-15.,.9); vec3 p=mod(position*S+v*uTime-uCam,S)-S*.5+uCam; p-=v*aE*.032; vec4 q=viewMatrix*vec4(p,1.); vA=(aE<.5?.5:0.)*step(fract(position.x*91.7+position.z*37.),uAmt)*smoothstep(13.,5.,-q.z)*smoothstep(.6,1.6,-q.z); gl_Position=projectionMatrix*q; }`
        : `attribute float aE;uniform vec3 uCam;uniform float uTime,uAmt;varying float vA;void main(){ vec3 S=vec3(30.,18.,30.); vec3 p=mod(position*S+vec3(.7,-1.25-aE*.7,.4)*uTime-uCam,S)-S*.5+uCam; p.xz+=vec2(sin(uTime*1.1+aE*40.),cos(uTime*.9+aE*30.))*.28; vec4 q=viewMatrix*vec4(p,1.); vA=step(fract(position.x*91.7),uAmt)*smoothstep(15.,7.,-q.z)*smoothstep(.5,1.6,-q.z); gl_PointSize=clamp((13.+aE*13.)/max(.5,-q.z)*2.,1.5,11.); gl_Position=projectionMatrix*q; }`,
      fragmentShader: `uniform vec3 uTint;varying float vA;void main(){ ${rain ? 'float a=vA*.62;' : 'float a=vA*smoothstep(.5,.15,length(gl_PointCoord-.5))*.9;'} if(a<.01) discard; gl_FragColor=vec4(uTint,a); }` });
    const o = rain ? new THREE.LineSegments(g, m) : new THREE.Points(g, m); o.frustumCulled = false; o.visible = false; o.renderOrder = 5; return o;
  }
  set(name, now = false) { this.name = WEATHER[name] ? name : 'clear'; if (now) { Object.assign(this.now, WEATHER[this.name]); this.lie = this.now.snow; this.apply(); } }
  apply() { const w = this.now; U.uOver.value = w.over; U.uRain.value = w.rain; U.uWet.value = w.wet; U.uSnow.value = this.lie; }
  /** Returns true when the light has changed enough to redo the sky. */
  step(dt, cam, light) {
    const w = this.now, t = WEATHER[this.name]; if (this.auto && (this.left -= dt) < 0) { this.left = 150 + Math.random() * 180; const r = Math.random(), winter = U.uSeason.value > 2.5; this.set(r < .42 ? 'clear' : r < .66 ? 'cloudy' : r < .88 ? (winter ? 'snow' : 'rain') : 'fog'); }
    for (const k of ['over', 'dim', 'rain', 'snow']) w[k] = mixTo(w[k], t[k], dt / 9); w.fog = mixTo(w.fog, t.fog, dt * .0012); w.wet = mixTo(w.wet, t.wet, dt / (t.wet > w.wet ? 14 : 100)); this.lie = mixTo(this.lie, t.snow, dt / (t.snow ? 40 : 90)); this.apply();
    for (const [m, a] of [[this.rainM, w.rain], [this.snowM, w.snow]]) { m.visible = a > .02; if (m.visible) { m.material.uniforms.uCam.value.copy(cam); m.material.uniforms.uAmt.value = a; m.material.uniforms.uTint.value.copy(light); } }
    const s = w.over + w.dim + w.fog * 60, ch = Math.abs(s - (this.s ?? -9)) > .035; if (ch) this.s = s; return ch;
  }
}
