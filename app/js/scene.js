// Draws an area: base picture plus one patch per finished task (pictures and pins come from art/pack.py).
import { PINS, SCENE_H, SCENE_W } from './pins.js';

const cache = new Map();
export const img = (src) => {
  if (!cache.has(src)) {
    cache.set(src, new Promise((ok, fail) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = () => { cache.delete(src); fail(new Error(src)); };
      i.src = src;
    }));
  }
  return cache.get(src);
};
const base = (a) => img(`img/areas/${a}-0.webp`);
const patch = (a, n) => img(`img/areas/${a}-${n}.webp`);
let token = 0;

/** Draw area `a` with `n` finished tasks. */
export async function drawArea(stage, a, n) {
  const my = ++token;
  const pics = await Promise.all([base(a), ...Array.from({ length: n }, (_, i) => patch(a, i + 1))]);
  if (my !== token) return;
  const c = stage.getContext('2d');
  pics.forEach((p, i) => (i ? c.drawImage(p, PINS[a][i].x, PINS[a][i].y) : c.drawImage(p, 0, 0, SCENE_W, SCENE_H)));
}

/** Uncover patch `n` in a growing circle around its pin. */
export async function reveal(stage, a, n, ms = 1300) {
  const my = ++token;
  const p = await patch(a, n);
  const { x, y, px, py } = PINS[a][n];
  const c = stage.getContext('2d');
  const before = Object.assign(document.createElement('canvas'), { width: SCENE_W, height: SCENE_H });
  before.getContext('2d').drawImage(stage, 0, 0);
  const far = Math.max(...[[x, y], [x + p.width, y], [x, y + p.height], [x + p.width, y + p.height]].map(([u, v]) => Math.hypot(u - px, v - py)));
  const t0 = performance.now();
  await new Promise((done) => {
    const step = (t) => {
      if (my !== token) return done();
      const k = Math.min(1, Math.max(0, (t - t0) / ms));
      const r = far * k * k * (3 - 2 * k);
      c.drawImage(before, 0, 0);
      c.save();
      c.beginPath();
      c.arc(px, py, r, 0, 7);
      c.clip();
      c.drawImage(p, x, y);
      c.restore();
      if (k < 1) {
        c.strokeStyle = `rgba(255,240,190,${0.9 * (1 - k)})`;
        c.lineWidth = 14;
        c.beginPath();
        c.arc(px, py, r, 0, 7);
        c.stroke();
        requestAnimationFrame(step);
      } else done();
    };
    requestAnimationFrame(step);
  });
}

// Phones are narrower than the picture: `pan` (0 left … 1 right) selects the visible part.
let pan = 0.5;
const fit = (stage) => {
  const [w, h] = [stage.clientWidth, stage.clientHeight];
  const k = Math.max(w / SCENE_W, h / SCENE_H);
  return { w, h, k, spare: SCENE_W * k - w };
};
export function panBy(stage, dx) {
  const { spare } = fit(stage);
  if (spare > 1) setPan(stage, pan - dx / spare);
}
function setPan(stage, p) {
  pan = Math.min(1, Math.max(0, p));
  stage.style.objectPosition = `${pan * 100}% 50%`;
}
/** Slide the picture so that the pin of task `n` is as central as possible. */
export function focusPin(stage, a, n, ms = 500) {
  const { w, k, spare } = fit(stage);
  if (spare <= 1) return;
  const [from, to] = [pan, Math.min(1, Math.max(0, (PINS[a][n].px * k - w / 2) / spare))];
  const t0 = performance.now();
  return new Promise((done) => {
    const step = (t) => {
      const q = ms ? Math.min(1, Math.max(0, (t - t0) / ms)) : 1;
      setPan(stage, from + (to - from) * q * (2 - q));
      if (q < 1) requestAnimationFrame(step); else done();
    };
    if (ms) requestAnimationFrame(step); else step(t0);
  });
}

/** Position of a task pin in CSS pixels for the current pan. */
export function pinAt(stage, a, n) {
  const { h, k, spare } = fit(stage);
  const { px, py } = PINS[a][n];
  return [px * k - spare * pan, (h - SCENE_H * k) / 2 + py * k];
}
