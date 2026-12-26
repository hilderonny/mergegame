// Start-up: loading, saving, service worker.
import * as D from './data.js';
import { load, newGame, tick } from './engine.js';
import { initAudio } from './audio.js';
import { initFx } from './fx.js';
import { enter, start } from './ui.js';

const KEY = 'gondel-sieben';
const read = (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const write = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: play without saving */ } };

const settings = { music: true, sfx: true, ...read(`${KEY}-prefs`) };
const state = load(read(KEY)) ?? newGame(Date.now());
tick(state, Date.now(), Math.random);

initFx();
start(state, (s) => { write(KEY, s); write(`${KEY}-prefs`, settings); }, settings);

// Decode every sprite before play so that nothing pops in while merging.
const ids = [...Object.entries(D.CHAINS).flatMap(([c, { items }]) => items.map((_, i) => `items/${c}${i + 1}`)), 'items/schnee', 'items/krone', 'items/album', ...D.PORTRAITS.map((c) => `chars/${c}`)];
let n = 0;
const text = document.getElementById('load');
await Promise.all(ids.map((id) => new Promise((ok) => {
  const i = new Image();
  i.onload = i.onerror = () => { text.textContent = `Gondel wird beladen … ${Math.round((++n / ids.length) * 100)} %`; ok(); };
  i.src = `img/${id}.webp`;
})));
text.textContent = 'Die Bahn, deren letzte Gondel nie ankam';
const go = document.getElementById('start');
go.hidden = false;
go.onclick = () => {
  initAudio(settings);
  const sp = document.getElementById('splash');
  sp.style.opacity = 0;
  sp.style.pointerEvents = 'none';
  setTimeout(() => sp.remove(), 500);
  enter();
};
if ('serviceWorker' in navigator) navigator.serviceWorker.register('../sw.js').catch(() => {});
navigator.storage?.persist?.().catch(() => {});
