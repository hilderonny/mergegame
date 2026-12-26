// Sound effects and music, synthesised with Web Audio. The pieces are in music.js.
import { barNotes, TUNES } from './music.js';

let ctx, master, musicBus, sfxBus, echo;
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

/** A held tone that swells in and out: two voices, slightly out of tune with each other. */
function hold(bus, m, t, len, { type, vol, attack, release, cut }) {
  const f = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: cut });
  const g = new GainNode(ctx, { gain: 0 });
  const full = t + Math.min(attack, len / 2);
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(vol, full);
  g.gain.setValueAtTime(vol, Math.max(full, t + len - release / 2));
  g.gain.linearRampToValueAtTime(0, Math.max(full, t + len - release / 2) + release);
  f.connect(g).connect(bus);
  for (const d of [-5, 5]) {
    const o = new OscillatorNode(ctx, { type, frequency: hz(m), detune: d });
    o.connect(f);
    o.start(t);
    o.stop(t + len + attack + release);
  }
}

// How the instruments named in music.js sound: (note, start, seconds, volume).
const PLAY = {
  bass: (m, t, len, vol) => note(tuneBus, m, t, len, { vol, bright: 3 }),
  zither: (m, t, len, vol) => zither(tuneBus, m, t, vol, Math.max(0.6, len * 1.6)),
  bell: (m, t, len, vol) => bell(tuneBus, m, t, vol, Math.max(1.2, len * 1.5)),
  dulcimer: (m, t, len, vol) => { note(tuneBus, m, t, len, { vol, bright: 5 }); note(tuneBus, m + 12, t, len * 0.4, { vol: vol * 0.35, type: 'sine', bright: 8 }); },
  reed: (m, t, len, vol) => hold(tuneBus, m, t, len, { type: 'sawtooth', vol, attack: 0.07, release: 0.12, cut: 1700 }),
  pad: (m, t, len, vol) => hold(tuneBus, m, t, len, { type: 'triangle', vol, attack: 1.1, release: 1.4, cut: 900 }),
  glass: (m, t, len, vol) => note(tuneBus, m, t, Math.max(1.6, len * 1.5), { type: 'sine', vol, attack: 0.02, bright: 20 }),
  tick: (_, t, len, vol) => hiss(tuneBus, t, 0.03, 3200, vol, 4),
  crackle: (_, t, len, vol) => hiss(tuneBus, t, 0.02, 1800, vol * 3, 2),
};

const FADE = 0.35; // seconds, time constant when the place changes
let tuneBus; // gain of the current piece, so that a change can fade out what is already scheduled
let area = 1;
let bar = 0;
let next = 0;

/** Each place has its own piece; changing the place fades over and starts it from the top. */
export function setArea(a) {
  if (a === area) return;
  area = a;
  if (ctx) startTune();
}

function startTune() {
  if (tuneBus) {
    const old = tuneBus;
    old.gain.setTargetAtTime(0, ctx.currentTime, FADE);
    setTimeout(() => old.disconnect(), 6000);
  }
  tuneBus = new GainNode(ctx, { gain: 1 });
  tuneBus.connect(musicBus);
  bar = 0;
  next = ctx.currentTime + (next ? FADE * 2 : 0.3);
}

function startMusic() {
  startTune();
  setInterval(() => {
    if (ctx.state !== 'running') return;
    if (next < ctx.currentTime) next = ctx.currentTime + 0.1;
    while (next < ctx.currentTime + 1.2) {
      const tune = TUNES[area];
      const beat = 60 / tune.bpm;
      for (const [inst, b, m, len, vol] of barNotes(tune, bar)) PLAY[inst](m, next + b * beat, len * beat, vol);
      next += beat * tune.beats;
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
