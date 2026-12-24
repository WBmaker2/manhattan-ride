// A short hands-on lesson, with one of its own for the helicopter. Each step ends when the rider has really done it.
const AIR = {
  key: { up: i => `<kbd>${i.label('up')}</kbd> 또는 <kbd>스페이스</kbd> 를 눌러 떠올라 보세요`, go: i => `<kbd>${i.label('f')}</kbd> 를 눌러 앞으로 날아 보세요`, turn: i => `<kbd>${i.label('l')}</kbd> 와 <kbd>${i.label('r')}</kbd> 로 양쪽으로 돌아 보세요`, down: i => `<kbd>${i.label('dn')}</kbd> 를 눌러 내려가 보세요` },
  touch: { up: () => '오른쪽의 상승 버튼을 길게 눌러 보세요', go: () => '왼쪽 조이스틱을 위로 밀어 앞으로 날아 보세요', turn: () => '왼쪽 조이스틱을 양옆으로 기울여 돌아 보세요', down: () => '하강 버튼을 눌러 내려가 보세요' },
  pad: { up: () => '오른쪽 트리거를 당겨 떠올라 보세요', go: () => '왼쪽 스틱을 위로 밀어 앞으로 날아 보세요', turn: () => '왼쪽 스틱을 양옆으로 기울여 돌아 보세요', down: () => '왼쪽 트리거를 당겨 내려가 보세요' } };
const HOW = {
  key: { go: i => `<kbd>${i.label('f')}</kbd> 를 눌러 페달을 밟아 보세요`, turn: i => `<kbd>${i.label('l')}</kbd> 와 <kbd>${i.label('r')}</kbd> 로 양쪽으로 꺾어 보세요`, stop: i => `<kbd>${i.label('b')}</kbd> 를 눌러 멈춰 보세요`, bell: i => `<kbd>${i.label('bell')}</kbd> 로 벨을 울려 보세요` },
  touch: { go: () => '오른쪽의 페달 버튼을 길게 눌러 보세요', turn: () => '왼쪽 조이스틱을 양옆으로 기울여 보세요', stop: () => '브레이크 버튼을 눌러 멈춰 보세요', bell: () => '벨 버튼을 눌러 보세요' },
  pad: { go: () => '오른쪽 트리거를 당겨 페달을 밟아 보세요', turn: () => '왼쪽 스틱을 양옆으로 기울여 보세요', stop: () => '왼쪽 트리거를 당겨 멈춰 보세요', bell: () => 'X 버튼으로 벨을 울려 보세요' } };
const STEPS = [['go', '출발'], ['turn', '핸들'], ['stop', '브레이크'], ['bell', '벨']], AIRS = [['up', '이륙'], ['go', '전진'], ['turn', '방향'], ['down', '하강']];
export class Tutorial {
  constructor({ el, title, text, bar, skip, input, done, motor, air }) { Object.assign(this, { el, title, text, bar, input, done, motor, air, on: false }); skip.onclick = () => this.end(false); }
  start(touch) { this.on = true; this.fly = !!this.air?.(); this.i = 0; this.p = 0; this.lr = [0, 0]; this.pause = 0; this.rang = false; if (touch) this.input.last = 'touch'; this.el.hidden = false; this.paint(); }
  get steps() { return this.fly ? AIRS : STEPS; }
  paint() { if (this.fly !== !!this.air?.()) { this.fly = !this.fly; this.i = this.p = 0; } const [k, n] = this.steps[this.i], H = this.fly ? AIR : HOW, h = H[this.input.last] || H.key; const w = s => this.motor?.() && !this.fly ? s.replace('페달을 밟아', '가속해').replace('페달 버튼', '가속 버튼').replace('벨을', '경적을').replace('벨 버튼', '경적 버튼').replace(/^벨$/, '경적') : s; this.title.textContent = `${this.i + 1}/${this.steps.length} ${w(n)}`; this.text.innerHTML = w(h[k](this.input)); this.dev = this.input.last; }
  bell() { this.rang = true; }
  step(dt, player, out) {
    if (!this.on) return; if (this.dev !== this.input.last) this.paint(); if (this.pause > 0) { if ((this.pause -= dt) <= 0) { if (++this.i >= this.steps.length) return this.end(true); this.p = 0; this.rang = false; this.paint(); } this.bar.style.width = (this.pause > 0 ? 100 : 0) + '%'; return; }
    const k = this.steps[this.i][0]; if (k === 'up') this.p = Math.max(this.p, out.lift > 0 ? this.p + dt / 1.2 : 0); if (k === 'down') this.p = Math.max(this.p, out.lift < 0 ? this.p + dt / 1 : 0); if (k === 'go' && this.fly) this.p = Math.max(this.p, player.v / 14); else if (k === 'go') this.p = Math.max(this.p, player.v / 3.6); if (k === 'turn') { if (out.steer > .5) this.lr[0] += dt; if (out.steer < -.5) this.lr[1] += dt; this.p = Math.min(1, this.lr[0] / .45) / 2 + Math.min(1, this.lr[1] / .45) / 2; } if (k === 'stop') { this.top = Math.max(this.top || 0, player.v); this.p = out.brake ? 1 - Math.min(1, player.v / Math.max(2, this.top)) : 0; if (player.v < .4 && (out.brake || this.top > 1)) this.p = 1; } if (k === 'bell') this.p = this.rang ? 1 : 0;
    this.bar.style.width = Math.min(1, this.p) * 100 + '%'; if (this.p >= .97) { this.pause = .7; this.title.textContent = '좋습니다'; this.done('step'); }
  }
  end(ok) { if (!this.on) return; this.on = false; this.el.hidden = true; this.done(ok ? 'all' : 'skip'); }
}
