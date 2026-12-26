// Sound effects and music, synthesised with Web Audio: an original alpine waltz for zither, bass and glockenspiel.
let ctx, master, musicBus, sfxBus, echo;
let timer = null;
const on = { music: true, sfx: true };

export function initAudio(settings) {
  Object.assign(on, settings);
  if (ctx) { ctx.resume?.(); return; }
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  ctx = new AC();
  master = new DynamicsCompressorNode(ctx, { threshold: -14, ratio: 5 });
  master.connect(ctx.destination);
  musicBus = new GainNode(ctx, { gain: on.music ? 0.32 : 0 });
  sfxBus = new GainNode(ctx, { gain: on.sfx ? 0.55 : 0 });
  echo = new DelayNode(ctx, { delayTime: 0.31, maxDelayTime: 1 });
  const fb = new GainNode(ctx, { gain: 0.32 });
  const tone = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: 1900 });
  echo.connect(tone).connect(fb).connect(echo);
  fb.connect(master);
  musicBus.connect(master); musicBus.connect(echo);
  sfxBus.connect(master);
  document.addEventListener('visibilitychange', () => (document.hidden ? ctx.suspend() : ctx.resume()));
  startMusic();
}

export function setAudio(kind, value) {
  on[kind] = value;
  if (ctx) (kind === 'music' ? musicBus : sfxBus).gain.setTargetAtTime(value ? (kind === 'music' ? 0.32 : 0.55) : 0, ctx.currentTime, 0.05);
}

const hz = (m) => 440 * 2 ** ((m - 69) / 12);

function note(bus, m, t, len, { type = 'triangle', vol = 0.3, attack = 0.004, bright = 6, slide = 0 } = {}) {
  const o = new OscillatorNode(ctx, { type, frequency: hz(m) });
  if (slide) o.frequency.exponentialRampToValueAtTime(hz(m + slide), t + len);
  const f = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: Math.min(15000, hz(m) * bright) });
  f.frequency.exponentialRampToValueAtTime(Math.max(200, hz(m) * 1.3), t + len);
  const g = new GainNode(ctx, { gain: 0 });
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(vol, t + attack);
  g.gain.exponentialRampToValueAtTime(0.0008, t + len);
  o.connect(f).connect(g).connect(bus);
  o.start(t);
  o.stop(t + len + 0.02);
}

function hiss(bus, t, len, freq, vol, q = 1) {
  const n = Math.floor(ctx.sampleRate * len);
  const b = ctx.createBuffer(1, n, ctx.sampleRate);
  const d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
  const s = new AudioBufferSourceNode(ctx, { buffer: b });
  s.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: freq, Q: q })).connect(new GainNode(ctx, { gain: vol })).connect(bus);
  s.start(t);
}

const zither = (bus, m, t, vol, len = 1.6) => {
  note(bus, m, t, len, { vol, bright: 9 });
  note(bus, m + 0.06, t, len * 0.8, { vol: vol * 0.5, type: 'sawtooth', bright: 4 });
};
const bell = (bus, m, t, vol, len = 1.2) => {
  note(bus, m, t, len, { type: 'sine', vol, bright: 20 });
  note(bus, m + 19, t, len * 0.4, { type: 'sine', vol: vol * 0.3, bright: 20 });
};

// Each bar: root (MIDI), chord tones, melody as [beat, note] over 3 beats.
const VALLEY = [
  [38, [62, 66, 69], [[0, 78], [1, 76], [2, 74]]], [38, [62, 66, 69], [[0, 73], [1.5, 74], [2, 78]]], [43, [59, 62, 67], [[0, 79], [2, 78]]], [45, [61, 64, 69], [[0, 76]]],
  [35, [62, 66, 71], [[0, 78], [1, 81], [2, 78]]], [43, [59, 62, 67], [[0, 79], [1.5, 76], [2, 74]]], [45, [61, 64, 69], [[0, 73], [1, 76], [2, 73]]], [38, [62, 66, 69], [[0, 74]]],
  [43, [59, 62, 67], [[0, 71], [1, 74], [2, 79]]], [38, [62, 66, 69], [[0, 78], [2, 74]]], [40, [59, 64, 67], [[0, 76], [1, 79], [2, 83]]], [45, [61, 64, 69], [[0, 81], [2, 76]]],
  [35, [62, 66, 71], [[0, 74], [1, 78], [2, 83]]], [43, [59, 62, 67], [[0, 79], [1, 78], [2, 76]]], [45, [61, 64, 67], [[0, 73], [1.5, 71], [2, 73]]], [38, [62, 66, 69], [[0, 74]]],
];
const SUMMIT = [
  [40, [59, 64, 67], [[0, 83], [2, 79]]], [36, [60, 64, 67], [[0, 76]]], [43, [59, 62, 67], [[0, 74], [1, 79], [2, 83]]], [38, [57, 62, 66], [[0, 81]]],
  [40, [59, 64, 67], [[0, 79], [1.5, 78], [2, 76]]], [45, [60, 64, 69], [[0, 72], [2, 76]]], [47, [59, 63, 66], [[0, 75], [1, 78], [2, 81]]], [40, [59, 64, 67], [[0, 79]]],
];
let bar = 0;
let area = 1;
let next = 0;
export const setArea = (a) => { area = a; };

function startMusic() {
  clearInterval(timer);
  next = ctx.currentTime + 0.3;
  timer = setInterval(() => {
    if (ctx.state !== 'running') return;
    if (next < ctx.currentTime) next = ctx.currentTime + 0.1;
    while (next < ctx.currentTime + 1.2) {
      const tune = area === 3 ? SUMMIT : VALLEY;
      const beat = area === 3 ? 0.74 : area === 2 ? 0.6 : 0.52;
      const shift = area === 2 ? -2 : 0;
      const [root, chord, mel] = tune[bar % tune.length];
      const round = Math.floor(bar / tune.length);
      note(musicBus, root + shift, next, beat * 2.4, { vol: 0.34, bright: 3 });
      if (area === 3) chord.forEach((m, i) => zither(musicBus, m, next + beat * i * 0.5, 0.1, 2.4));
      else for (const b of [1, 2]) chord.forEach((m, i) => zither(musicBus, m + shift, next + beat * b + i * 0.012, 0.075, 0.7));
      if (round % 4 !== 3) for (const [b, m] of mel) (round % 2 || area === 3 ? bell : zither)(musicBus, m + shift, next + beat * b, round % 2 || area === 3 ? 0.13 : 0.2);
      next += beat * 3;
      bar++;
    }
  }, 250);
}

/** Short effects; `n` tunes them, e.g. the level of the merged item. */
export function sfx(name, n = 1) {
  if (!ctx || !on.sfx || ctx.state !== 'running') return;
  const t = ctx.currentTime;
  const S = {
    tap: () => note(sfxBus, 74, t, 0.09, { vol: 0.2, slide: 5 }),
    pick: () => note(sfxBus, 79, t, 0.06, { vol: 0.12 }),
    drop: () => note(sfxBus, 57, t, 0.1, { vol: 0.25, slide: -5 }),
    spawn: () => { hiss(sfxBus, t, 0.09, 1500, 0.35); note(sfxBus, 67, t, 0.16, { vol: 0.24, slide: 10 }); },
    merge: () => [0, 4, 7, 12].forEach((k, i) => bell(sfxBus, 66 + n * 2 + k, t + i * 0.045, 0.24, 0.5)),
    thaw: () => { hiss(sfxBus, t, 0.35, 5200, 0.4, 3); [88, 93, 97].forEach((m, i) => bell(sfxBus, m, t + i * 0.05, 0.08, 0.3)); },
    coin: () => { bell(sfxBus, 88, t, 0.16, 0.2); bell(sfxBus, 93, t + 0.07, 0.18, 0.4); },
    no: () => note(sfxBus, 50, t, 0.16, { type: 'square', vol: 0.09, slide: -3, bright: 3 }),
    done: () => [62, 66, 69, 74, 78, 81].forEach((m, i) => zither(sfxBus, m, t + i * 0.07, 0.24, 1)),
    level: () => [62, 66, 69, 74, 69, 74, 78, 86].forEach((m, i) => bell(sfxBus, m, t + i * 0.09, 0.22, 0.9)),
    build: () => [0, 0.16, 0.32, 0.5].forEach((d, i) => { hiss(sfxBus, t + d, 0.08, 700 + i * 160, 0.9, 2); note(sfxBus, 45 + i * 2, t + d, 0.09, { vol: 0.35 }); }),
    whistle: () => { note(sfxBus, 96, t, 0.18, { type: 'sine', vol: 0.12, slide: 3 }); note(sfxBus, 99, t + 0.2, 0.3, { type: 'sine', vol: 0.12, slide: -4 }); },
  };
  S[name]?.();
}
