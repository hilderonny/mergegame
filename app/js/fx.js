// Particles on two canvases: falling snow in the scene, sparks and confetti above everything.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let fx, fxc, snow, snc, W = 0, H = 0;
const parts = [];
const flakes = Array.from({ length: calm ? 0 : 70 }, () => ({ x: Math.random(), y: Math.random(), r: 0.8 + Math.random() * 2.4, v: 0.03 + Math.random() * 0.05, p: Math.random() * 6 }));
let last = 0;
let running = false;
export let snowOn = true;
export const setSnow = (v) => { snowOn = v; wake(); };

export function initFx() {
  fx = document.getElementById('fx'); fxc = fx.getContext('2d');
  snow = document.getElementById('snow'); snc = snow.getContext('2d');
  const size = () => {
    const r = document.getElementById('game').getBoundingClientRect();
    const d = Math.min(2, devicePixelRatio || 1);
    [W, H] = [r.width, r.height];
    for (const c of [fx, snow]) { c.width = W * d; c.height = H * d; c.getContext('2d').setTransform(d, 0, 0, d, 0, 0); }
    wake();
  };
  addEventListener('resize', size);
  size();
}

function wake() {
  if (running || !fx) return;
  running = true;
  last = performance.now();
  requestAnimationFrame(loop);
}

function loop(t) {
  const dt = Math.min(0.05, (t - last) / 1000);
  last = t;
  fxc.clearRect(0, 0, W, H);
  for (let i = parts.length - 1; i >= 0; i--) {
    const p = parts[i];
    p.life -= dt;
    if (p.life <= 0) { parts.splice(i, 1); continue; }
    if (p.wait > 0) { p.wait -= dt; p.life += dt; continue; }
    p.vy += p.g * dt;
    p.x += p.vx * dt; p.y += p.vy * dt; p.a += p.va * dt;
    fxc.save();
    fxc.translate(p.x, p.y);
    fxc.rotate(p.a);
    fxc.globalAlpha = Math.min(1, p.life / p.fade);
    fxc.fillStyle = p.c;
    if (p.star) {
      fxc.beginPath();
      for (let k = 0; k < 8; k++) { const r = k % 2 ? p.r * 0.32 : p.r; fxc.lineTo(r * Math.cos(k * Math.PI / 4), r * Math.sin(k * Math.PI / 4)); }
      fxc.fill();
    } else fxc.fillRect(-p.r / 2, -p.r / 3, p.r, p.r * 0.66 * Math.abs(Math.cos(p.a * 2)) + 1);
    fxc.restore();
  }
  snc.clearRect(0, 0, W, H);
  if (snowOn) {
    snc.fillStyle = '#fff';
    for (const f of flakes) {
      f.y += f.v * dt; f.p += dt;
      if (f.y > 1.02) { f.y = -0.02; f.x = Math.random(); }
      snc.globalAlpha = 0.35 + f.r * 0.2;
      snc.beginPath();
      snc.arc((f.x + Math.sin(f.p) * 0.012) * W, f.y * H, f.r, 0, 7);
      snc.fill();
    }
  }
  if (parts.length || (snowOn && flakes.length && !document.hidden)) requestAnimationFrame(loop);
  else running = false;
}
document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); });

const GOLD = ['#fff', '#ffe28a', '#f0b63c'];
const ICE = ['#fff', '#cfeaff', '#8fd0ff'];
export function sparks(x, y, n = 14, kind = 'gold', size = 9) {
  if (calm) return;
  const c = kind === 'ice' ? ICE : GOLD;
  for (let i = 0; i < n; i++) {
    const a = Math.random() * 6.28;
    const v = 50 + Math.random() * 150;
    parts.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 40, g: 260, a, va: 4, r: size * (0.5 + Math.random()), c: c[i % 3], star: true, life: 0.4 + Math.random() * 0.4, fade: 0.35 });
  }
  wake();
}
export function confetti(n = 110) {
  if (calm) return;
  const c = ['#d6402f', '#f0b63c', '#138a8c', '#fbeed2', '#8d6bff'];
  for (let i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: -20, vx: (Math.random() - 0.5) * 90, vy: 90 + Math.random() * 190, g: 60, a: Math.random() * 6, va: 5 - Math.random() * 10, r: 7 + Math.random() * 7, c: c[i % 5], life: 3.4, fade: 0.8, wait: Math.random() * 0.9 });
  wake();
}
