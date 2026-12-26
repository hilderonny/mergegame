// The published folder is complete and consistent.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { AREAS, CHAINS, PORTRAITS, TASKS_PER_AREA } from '../app/js/data.js';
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
