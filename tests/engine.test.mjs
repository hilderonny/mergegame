// Rules of the game engine, plus a bot that plays the whole story to prove it can be finished.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as D from '../app/js/data.js';
import * as E from '../app/js/engine.js';

export const rng = (a) => () => {
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const T0 = 1_800_000_000_000;
const empty = () => {
  const s = E.newGame(T0);
  s.board = s.board.map(() => null);
  return s;
};
let uid = 1000;
const put = (s, i, id, extra = {}) => { s.board[i] = { id, uid: uid++, ...extra }; };

test('content: every id used anywhere exists', () => {
  const ids = [...D.TASKS.flatMap((t) => [...t.needs, ...t.gives]), ...Object.values(D.LEVEL_GIFTS), ...D.START_BOARD.flat().filter((c) => c !== '.').map((c) => c.replace(/^[~*]/, ''))];
  for (const id of ids) assert.ok(D.nameOf(id), id);
  assert.equal(D.TASKS.length, D.AREAS.length * D.TASKS_PER_AREA);
  assert.equal(D.START_BOARD.length, D.ROWS);
  for (const row of D.START_BOARD) assert.equal(row.length, D.COLS);
  for (const [line] of D.TASKS.flatMap((t) => [...t.before, ...t.after])) assert.ok(D.CAST[line], line);
});

test('content: a task only needs chains whose generator is already owned', () => {
  D.TASKS.forEach((t, i) => t.needs.forEach((id) => assert.ok(D.UNLOCK[D.split(id).chain] <= i, `task ${i}: ${id}`)));
  for (const [chain, at] of Object.entries(D.UNLOCK)) {
    const gen = `${D.CHAINS[chain].from}1`;
    const owned = D.START_BOARD.flat().includes(gen) || D.TASKS.slice(0, at).some((t) => t.gives.includes(gen));
    assert.ok(owned, gen);
  }
});

test('merge: two equal items become the next level, unequal ones swap, maximum level swaps', () => {
  const s = empty();
  put(s, 0, 'mech1'); put(s, 1, 'mech1'); put(s, 2, 'holz1');
  assert.equal(E.move(s, 0, 1)[0].t, 'merge');
  assert.equal(s.board[1].id, 'mech2');
  assert.equal(s.board[0], null);
  assert.equal(E.move(s, 1, 2)[0].t, 'swap');
  assert.equal(s.board[2].id, 'mech2');
  put(s, 10, 'mech8'); put(s, 11, 'mech8');
  assert.equal(E.move(s, 10, 11)[0].t, 'swap');
});

test('snow and ice: locked cells cannot move, ice merges, neighbours thaw step by step', () => {
  const s = empty();
  put(s, 0, 'mech1'); put(s, 1, 'mech1', { lock: 'ice' }); put(s, 2, 'holz3', { lock: 'snow' }); put(s, 8, 'muenze1', { lock: 'ice' });
  assert.equal(E.move(s, 1, 0)[0].t, 'no');
  assert.equal(E.move(s, 0, 2)[0].t, 'no');
  E.move(s, 0, 1);
  assert.equal(s.board[1].id, 'mech2');
  assert.equal(s.board[1].lock, undefined);
  assert.equal(s.board[2].lock, 'ice');
  assert.equal(s.board[8].lock, undefined, 'a find is freed by the second merge next to it');
});

test('generator: costs energy, pauses when empty, recovers; full board and no energy are refused', () => {
  const s = empty();
  put(s, 24, 'lore1', { left: 2 });
  E.use(s, 24, T0, () => 0);
  E.use(s, 24, T0, () => 0);
  assert.equal(s.energy, D.ENERGY_MAX - 2);
  assert.equal(E.use(s, 24, T0, () => 0)[0].t, 'no');
  E.tick(s, T0 + D.GEN_LEVELS[0].rest, () => 0);
  assert.equal(s.board[24].left, D.GEN_LEVELS[0].charges);
  s.energy = 0;
  assert.equal(E.use(s, 24, T0, () => 0)[0].energy, true);
  s.energy = 5;
  s.board = s.board.map((c) => c ?? { id: 'holz1', uid: uid++ });
  assert.equal(E.use(s, 24, T0, () => 0)[0].t, 'no');
  assert.equal(s.energy, 5);
});

test('energy regenerates offline up to the maximum and survives a clock set back', () => {
  const s = E.newGame(T0);
  s.energy = 10;
  E.tick(s, T0 + 5.5 * D.ENERGY_MS, () => 0);
  assert.equal(s.energy, 15);
  E.tick(s, T0 + 6 * D.ENERGY_MS, () => 0);
  assert.equal(s.energy, 16);
  E.tick(s, T0 - 9e9, () => 0);
  assert.equal(s.energy, 16);
  E.tick(s, T0 + 9e9, () => 0);
  assert.equal(s.energy, D.ENERGY_MAX);
});

test('tasks take exactly the needed items, locked ones do not count', () => {
  const s = empty();
  put(s, 0, 'holz2'); put(s, 1, 'mech2', { lock: 'ice' });
  assert.equal(E.doTask(s)[0].t, 'no');
  assert.ok(s.board[0]);
  put(s, 2, 'mech2'); put(s, 3, 'mech2');
  assert.equal(E.doTask(s)[0].t, 'task');
  assert.deepEqual([s.board[0], s.board[2], s.board[3]?.id, s.task], [null, null, 'mech2', 1]);
});

test('bag, sale with undo, kiosk', () => {
  const s = empty();
  put(s, 0, 'mech4');
  E.stash(s, 0);
  assert.equal(s.board[0], null);
  const at = E.unstash(s, 0)[0].at;
  const coins = s.coins;
  E.sell(s, at);
  E.undoSale(s);
  assert.equal(s.coins, coins);
  assert.equal(s.board[at].id, 'mech4');
  E.tick(s, T0, () => 0);
  const offer = s.shop.offers[0];
  s.coins = offer.price;
  E.buy(s, offer, () => 0.5);
  assert.notEqual(s.shop.offers[0], offer, 'sold goods are replaced at once');
  assert.equal(E.buy(s, s.shop.offers[0], () => 0)[0].t, 'no');
});

test('energy maximum: grows step by step for coins, then ends', () => {
  const s = empty();
  assert.equal(E.growEnergy(s)[0].t, 'no');
  for (const [k, price] of D.ENERGY_STEPS.entries()) {
    s.coins = price;
    assert.equal(E.growEnergy(s)[0].max, D.ENERGY_MAX + (k + 1) * D.ENERGY_STEP);
    assert.equal(s.coins, 0);
  }
  assert.equal(E.energyMaxPrice(s), null);
  s.energy = 0;
  E.tick(s, T0 + 400 * 864e5, () => 0);
  assert.equal(s.energy, E.energyMax(s));
  delete s.energyUps;
  assert.equal(E.load(s).energyUps, 0);
});

test('collection: a complete chain pays its gems once', () => {
  const s = empty();
  s.seen = ['lore1', 'lore2'];
  assert.equal(E.claimSet(s, 'lore')[0].t, 'no');
  s.seen.push('lore3');
  assert.deepEqual(E.openSets(s), ['lore']);
  const gems = s.gems;
  assert.equal(E.claimSet(s, 'lore')[0].t, 'claim');
  assert.equal(s.gems, gems + 10);
  assert.equal(E.claimSet(s, 'lore')[0].t, 'no');
  delete s.claimed;
  assert.deepEqual(E.load(s).claimed, []);
});

test('transfer file: round trip, foreign files and markup are refused', () => {
  const s = E.newGame(T0);
  E.tick(s, T0, rng(1));
  s.task = 9;
  E.tick(s, T0, rng(2));
  const back = E.importSave(E.exportSave(s, T0));
  assert.equal(back.savedAt, T0);
  assert.deepEqual(back.state, s);
  for (const bad of ['', 'null', '{}', JSON.stringify(s)]) assert.equal(E.importSave(bad), null);
  s.orders[0].who = '<img src=x onerror=alert(1)>';
  assert.equal(E.importSave(E.exportSave(s, T0)), null);
});

test('no pull to come back: absence changes nothing but refills (0021)', () => {
  const s = E.newGame(T0);
  E.tick(s, T0, rng(1));
  s.energy = 3;
  const before = structuredClone(s);
  E.tick(s, T0 + 400 * 864e5, rng(2));
  assert.equal(s.energy, D.ENERGY_MAX);
  assert.deepEqual({ ...s, energy: 0, energyAt: 0 }, { ...before, energy: 0, energyAt: 0 });
  assert.ok(E.gemOffers(s).every((o) => !o.id.startsWith('kiste')), 'random contents are not for sale');
});

test('hint: pairs are found once per item, old saves lose streak and snow globes', () => {
  const s = empty();
  for (const [i, id] of [[0, 'mech2'], [1, 'mech2'], [2, 'mech2'], [8, 'holz1'], [20, 'holz1'], [30, 'wolle1']]) put(s, i, id);
  assert.equal(E.findPairs(s).length, 2);
  s.daily = { day: 1, streak: 1 };
  s.board[30].globe = 5;
  assert.equal(E.load(s).daily, undefined);
  assert.equal(s.board[30].globe, undefined);
});

test('save: round trip works, broken saves are rejected', () => {
  const s = E.newGame(T0);
  E.tick(s, T0, rng(1));
  assert.deepEqual(E.load(JSON.parse(JSON.stringify(s))), s);
  assert.equal(E.load({ v: 0 }), null);
  assert.equal(E.load({ ...s, inbox: ['quatsch1'] }), null);
});

/** Simple player: merges everything, serves tasks and orders, taps the generator that is needed most. */
export function play(seed, limitDays = 60) {
  const rnd = rng(seed);
  let now = T0;
  const s = E.newGame(now);
  E.tick(s, now, rnd);
  let taps = 0;
  const log = [];
  while (s.task < D.TASKS.length && now < T0 + limitDays * 864e5) {
    now += 2000;
    E.tick(s, now, rnd);
    if (E.doTask(s)[0].t === 'task') { log.push({ task: s.task, taps, level: s.level }); continue; }
    if (s.orders.some((o, k) => !E.findNeeds(s, o.needs).includes(-1) && !E.findNeeds(s, [...o.needs, ...D.TASKS[s.task].needs]).slice(0, o.needs.length).includes(-1) && E.doOrder(s, k, rnd)[0].t === 'orderDone')) continue;
    const bonus = s.board.findIndex((c) => E.isFree(c) && D.chainOf(c.id).kind === 'bonus');
    if (bonus >= 0) { E.use(s, bonus, now, rnd); continue; }
    const pair = E.findPair(s);
    if (pair) { E.move(s, ...pair); continue; }
    const free = s.board.filter((c) => !c).length;
    if (s.inbox.length && free > 3) { E.takeInbox(s); continue; }
    if (free < 2) { // sell the cheapest goods that no current task needs
      const needs = new Set(D.TASKS[s.task].needs.map((id) => D.split(id).chain));
      const goods = s.board.map((c, i) => [c, i]).filter(([c]) => E.isFree(c) && D.chainOf(c.id).kind === 'goods')
        .sort(([a], [b]) => needs.has(D.split(a.id).chain) - needs.has(D.split(b.id).chain) || D.units(a.id) - D.units(b.id));
      assert.ok(goods.length, 'board is stuck');
      E.sell(s, goods[0][1]);
      continue;
    }
    const chest = s.board.findIndex((c) => E.isFree(c) && D.chainOf(c.id).kind === 'chest');
    if (chest >= 0) { E.use(s, chest, now, rnd); continue; }
    const missing = D.TASKS[s.task].needs.filter((_, k) => E.findNeeds(s, D.TASKS[s.task].needs)[k] < 0).map((id) => D.split(id).chain);
    const gens = s.board.map((c, i) => [c, i]).filter(([c]) => E.isFree(c) && !c.ready && missing.includes(D.chainOf(c.id).drops));
    if (!gens.length || s.energy < 1) { now += 60_000; continue; }
    gens.sort(([a], [b]) => D.split(b.id).level - D.split(a.id).level);
    E.use(s, gens[0][1], now, rnd);
    taps++;
  }
  return { s, taps, days: (now - T0) / 864e5, log };
}

test('the story can be finished without buying anything, for several random seeds', () => {
  for (const seed of [1, 2, 3, 4, 5]) {
    const { s, days } = play(seed);
    assert.equal(s.task, D.TASKS.length, `seed ${seed} stopped at task ${s.task}`);
    assert.ok(days < 10, `seed ${seed} took ${days} days`);
  }
});
if (process.env.BALANCE) for (const seed of [1, 2, 3]) {
  const r = play(seed);
  console.log(seed, r.taps, r.days.toFixed(2), 'locked', r.s.board.filter((c) => c?.lock).length, r.log.map((l) => `${l.taps}/L${l.level}`).join(' '));
}
