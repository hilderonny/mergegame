// The published folder is complete and consistent.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { AREAS, CAST, CHAINS, TASKS_PER_AREA } from '../app/js/data.js';
import { PINS } from '../app/js/pins.js';
import { build } from '../scripts/build-sw.mjs';

const app = new URL('../app/', import.meta.url);
const has = (f) => assert.ok(existsSync(new URL(f, app)) && statSync(new URL(f, app)).size > 500, f);

test('every item, character and area state has its picture', () => {
  for (const [c, { items }] of Object.entries(CHAINS)) items.forEach((_, i) => has(`img/items/${c}${i + 1}.webp`));
  for (const c of Object.keys(CAST)) has(`img/chars/${c}.webp`);
  for (const a of AREAS) for (let n = 0; n <= TASKS_PER_AREA; n++) { has(`img/areas/${a.id}-${n}.webp`); if (n) assert.ok(PINS[a.id][n].px > 0); }
});

test('index.html and manifest only point to existing files, all relative (Pages serves under /<repo>/)', () => {
  const html = readFileSync(new URL('index.html', app), 'utf8');
  const links = [...html.matchAll(/(?:src|href)="([^"]+)"/g)].map((m) => m[1]);
  for (const l of [...links, ...JSON.parse(readFileSync(new URL('manifest.webmanifest', app))).icons.map((i) => i.src)]) {
    assert.doesNotMatch(l, /^(\/|https?:)/);
    assert.ok(existsSync(new URL(l, app)), l);
  }
});

test('service worker is up to date (run: npm run build)', () => {
  assert.equal(readFileSync(new URL('sw.js', app), 'utf8'), build());
});
