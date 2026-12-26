// The published folder is complete and consistent.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { AREAS, CHAINS, PORTRAITS, TASKS_PER_AREA } from '../app/js/data.js';
import { barNotes, TUNES } from '../app/js/music.js';
import { PINS } from '../app/js/pins.js';
import { build } from '../scripts/build-sw.mjs';

const root = new URL('../', import.meta.url);
const app = new URL('app/', root);
const has = (f) => assert.ok(existsSync(new URL(f, app)) && statSync(new URL(f, app)).size > 500, f);

test('every item, character and area state has its picture', () => {
  for (const [c, { items }] of Object.entries(CHAINS)) items.forEach((_, i) => has(`img/items/${c}${i + 1}.webp`));
  for (const i of ['schnee', 'krone', 'album']) has(`img/items/${i}.webp`);
  for (const c of PORTRAITS) has(`img/chars/${c}.webp`);
  for (const a of AREAS) for (let n = 0; n <= TASKS_PER_AREA; n++) { has(`img/areas/${a.id}-${n}.webp`); if (n) assert.ok(PINS[a.id][n].px > 0); }
});

test('index.html and manifest only point to existing files, all relative (Pages serves under /<repo>/)', () => {
  const html = readFileSync(new URL('index.html', root), 'utf8');
  const links = [...html.matchAll(/(?:src|href)="([^"]+)"/g)].map((m) => m[1]).filter((l) => l !== 'app/');
  assert.match(html, /<base href="app\/">/);
  const icons = JSON.parse(readFileSync(new URL('manifest.webmanifest', root))).icons.map((i) => i.src);
  for (const [l, from] of [...links.map((l) => [l, app]), ...icons.map((l) => [l, root])]) {
    assert.doesNotMatch(l, /^(\/|https?:)/);
    assert.ok(existsSync(new URL(l, from)), l);
  }
});

test('service worker is up to date (run: npm run build)', () => {
  assert.equal(readFileSync(new URL('sw.js', root), 'utf8'), build());
});

test('every area has its own piece of music, with full bars and playable notes', () => {
  assert.deepEqual(Object.keys(TUNES).map(Number), AREAS.map((a) => a.id));
  const intervals = new Set();
  for (const t of Object.values(TUNES)) {
    const mel = t.bars.flatMap((b) => b.mel);
    intervals.add(mel.slice(1).map(([, m], i) => m - mel[i][1]).join());
    for (const b of t.bars) assert.ok(b.mel.every(([at, , len]) => at + len <= t.beats));
    for (let n = 0; n < t.bars.length * t.lead.length; n++) {
      for (const [inst, at, m, len, vol] of barNotes(t, n)) assert.ok(inst && at >= 0 && at < t.beats && m >= 0 && m < 100 && len > 0 && vol > 0, `${n}: ${inst} ${at} ${m}`);
    }
  }
  assert.equal(intervals.size, AREAS.length, 'no melody is another one transposed');
});
