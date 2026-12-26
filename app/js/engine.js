// Game rules. Pure: no DOM, no clock, no Math.random. Every action gets the state (which it changes),
// `now` in ms and `rnd` () => [0,1), and returns a list of events for the UI. A refused action returns
// a single { t: 'no', why } event and leaves the state untouched.
import {
  ALBUM, AREAS, BAG_MAX, BAG_START, CHAINS, CHEST_LEVELS, COLS, ENERGY_MAX, ENERGY_MS, ENERGY_STEP, ENERGY_STEPS, GEN_LEVELS, LEVEL_GIFTS, PASSENGERS,
  ROWS, START_BOARD, TASKS, TASKS_PER_AREA, UNLOCK, chainOf, maxLevel, sellPrice, split, units, xpNeeded,
} from './data.js';

export const VERSION = 1;
const no = (why) => [{ t: 'no', why }];
const pick = (list, rnd) => list[Math.floor(rnd() * list.length)];

export function weighted(weights, rnd) {
  let r = rnd() * weights.reduce((a, b) => a + b, 0);
  for (let i = 0; i < weights.length; i++) if ((r -= weights[i]) < 0) return i;
  return weights.length - 1;
}

// ------------------------------------------------------------------ items and board
function make(s, id) {
  const { level } = split(id);
  const kind = chainOf(id).kind;
  const item = { id, uid: s.uid++ };
  if (kind === 'gen') item.left = GEN_LEVELS[level - 1].charges;
  if (kind === 'chest') item.left = CHEST_LEVELS[level - 1].charges;
  if (!s.seen.includes(id)) s.seen.push(id);
  return item;
}

export const isFree = (c) => !!c && !c.lock;
export const neighbours = (i) => {
  const x = i % COLS;
  const out = [];
  if (x > 0) out.push(i - 1);
  if (x < COLS - 1) out.push(i + 1);
  if (i >= COLS) out.push(i - COLS);
  if (i < COLS * (ROWS - 1)) out.push(i + COLS);
  return out;
};

export function nearestEmpty(s, from) {
  let best = -1;
  let bd = Infinity;
  s.board.forEach((c, i) => {
    if (c) return;
    const d = Math.hypot((i % COLS) - (from % COLS), Math.floor(i / COLS) - Math.floor(from / COLS));
    if (d < bd) [best, bd] = [i, d];
  });
  return best;
}

export function newGame(now) {
  const s = {
    v: VERSION, uid: 1, board: [], bag: [], bagSize: BAG_START, inbox: [],
    energy: ENERGY_MAX, energyUps: 0, energyAt: now, coins: 40, gems: 12, xp: 0, level: 1,
    task: 0, told: -1, orders: [], orderNo: 0, seen: [], claimed: [], shop: { level: 0, offers: [] },
    stats: { taps: 0, merges: 0, orders: 0 }, lastSale: null,
  };
  for (const cell of START_BOARD.flat()) {
    if (cell === '.') s.board.push(null);
    else {
      const lock = { '~': 'snow', '*': 'ice' }[cell[0]];
      const item = make(s, lock ? cell.slice(1) : cell);
      if (lock) item.lock = lock;
      s.board.push(item);
    }
  }
  s.seen = [...new Set(s.board.filter((c) => c && c.lock !== 'snow').map((c) => c.id))];
  return s;
}

// ------------------------------------------------------------------ time
export function tick(s, now, rnd) {
  const ev = [];
  if (now < s.energyAt) s.energyAt = now; // device clock was set back
  if (s.energy >= energyMax(s)) s.energyAt = now;
  else {
    const n = Math.floor((now - s.energyAt) / ENERGY_MS);
    if (n > 0) {
      s.energy = Math.min(energyMax(s), s.energy + n);
      s.energyAt = s.energy >= energyMax(s) ? now : s.energyAt + n * ENERGY_MS;
      ev.push({ t: 'energy' });
    }
  }
  s.board.forEach((c, i) => {
    if (!c) return;
    if (c.ready && now >= c.ready) {
      delete c.ready;
      c.left = GEN_LEVELS[split(c.id).level - 1].charges;
      ev.push({ t: 'ready', at: i });
    }
  });
  if (s.shop.level !== s.level) { // new goods come with progress, never with the clock (0021)
    s.shop = { level: s.level, offers: Array.from({ length: 4 }, () => makeOffer(s, rnd)) };
    ev.push({ t: 'shop' });
  }
  while (s.orders.length < orderSlots(s)) {
    s.orders.push(makeOrder(s, rnd));
    ev.push({ t: 'order' });
  }
  return ev;
}

// ------------------------------------------------------------------ progress
export const areaOf = (task) => Math.min(AREAS.length, Math.floor(task / TASKS_PER_AREA) + 1);
export const unlockedChains = (s) => Object.keys(UNLOCK).filter((c) => s.task >= UNLOCK[c]);
export const orderSlots = (s) => (s.task < 2 ? 0 : s.task < 8 ? 1 : 2);

function addXp(s, n, ev) {
  s.xp += n;
  while (s.xp >= xpNeeded(s.level)) {
    s.xp -= xpNeeded(s.level);
    s.level++;
    const gifts = ['energie1', s.level % 3 === 0 ? 'kiste1' : 'muenze2'];
    if (LEVEL_GIFTS[s.level]) gifts.push(LEVEL_GIFTS[s.level]);
    s.gems += 4;
    s.inbox.push(...gifts);
    ev.push({ t: 'level', level: s.level, gems: 4, gifts });
  }
}

export function makeOrder(s, rnd) {
  const chains = unlockedChains(s);
  const top = Math.min(6, 3 + Math.floor(s.task / 5));
  const n = rnd() < 0.55 ? 1 : 2;
  const needs = [];
  while (needs.length < n) {
    const chain = pick(chains, rnd);
    const fresh = s.task - UNLOCK[chain] < 3 && UNLOCK[chain] > 0;
    const level = 2 + Math.floor(rnd() * ((fresh ? Math.min(top, 3) : top) - 1));
    if (!needs.some((x) => split(x).chain === chain)) needs.push(chain + Math.min(level, maxLevel(chain)));
  }
  const u = needs.reduce((a, id) => a + units(id), 0);
  return { no: ++s.orderNo, who: pick(PASSENGERS, rnd), needs, coins: 6 + Math.round(u * 1.6), xp: 2 + Math.round(u * 0.4), gem: u >= 20 ? 1 : 0 };
}

/** For each needed id the board index that would be used, or -1. */
export function findNeeds(s, needs) {
  const used = new Set();
  return needs.map((id) => {
    const i = s.board.findIndex((c, k) => isFree(c) && c.id === id && !used.has(k));
    if (i >= 0) used.add(i);
    return i;
  });
}

function takeNeeds(s, needs) {
  const at = findNeeds(s, needs);
  if (at.includes(-1)) return null;
  at.forEach((i) => { s.board[i] = null; });
  return at;
}

export function doTask(s) {
  const task = TASKS[s.task];
  if (!task) return no('Alles renoviert.');
  const at = takeNeeds(s, task.needs);
  if (!at) return no('Es fehlt noch etwas.');
  const index = s.task;
  const coins = 15 + index * 4;
  const xp = 8 + index * 2;
  s.task++;
  s.coins += coins;
  s.inbox.push(...task.gives);
  const ev = [{ t: 'task', index, at, coins, xp, gives: task.gives, newArea: s.task % TASKS_PER_AREA === 0 && s.task < TASKS.length, end: s.task === TASKS.length }];
  addXp(s, xp, ev);
  return ev;
}

export function doOrder(s, k, rnd) {
  const o = s.orders[k];
  const at = o && takeNeeds(s, o.needs);
  if (!at) return no('Es fehlt noch etwas.');
  s.coins += o.coins;
  s.gems += o.gem;
  s.stats.orders++;
  s.orders[k] = makeOrder(s, rnd);
  const ev = [{ t: 'orderDone', at, order: o }];
  addXp(s, o.xp, ev);
  return ev;
}

export function skipOrder(s, k, rnd) {
  if (!s.orders[k]) return no('');
  if (s.coins < 10) return no('Umtauschen kostet 10 Münzen.');
  s.coins -= 10;
  s.orders[k] = makeOrder(s, rnd);
  return [{ t: 'order' }];
}

// ------------------------------------------------------------------ board actions
function collect(s, i, ev) {
  const c = s.board[i];
  const { chain, level } = split(c.id);
  const { gives, values } = CHAINS[chain];
  const n = values[level - 1];
  s.board[i] = null;
  ev.push({ t: 'collect', at: i, id: c.id, gives, n });
  if (gives === 'xp') addXp(s, n, ev);
  else s[gives] += n; // energy may exceed the maximum on purpose
}

function chestDrop(s, level, rnd) {
  const r = rnd();
  if (r < 0.3) return rnd() < 0.25 * level ? 'muenze2' : 'muenze1';
  if (r < 0.48) return 'energie1';
  if (r < 0.62) return level === 2 && rnd() < 0.4 ? 'juwel2' : 'juwel1';
  if (r < 0.72) return 'stern1';
  return pick(unlockedChains(s), rnd) + (level + 1 + Math.floor(rnd() * 2));
}

/** Use an item: generators and chests produce, bonus items are collected. */
export function use(s, i, now, rnd) {
  const c = s.board[i];
  if (!c) return no('');
  if (c.lock === 'snow') return no('Merge direkt daneben, dann taut der Schnee.');
  if (c.lock === 'ice') return no('Zieh das gleiche Item auf das Eis, um es zu lösen.');
  const { chain, level } = split(c.id);
  const { kind, drops } = CHAINS[chain];
  if (kind === 'bonus') {
    const ev = [];
    collect(s, i, ev);
    return ev;
  }
  if (kind === 'goods') return no('');
  if (c.ready) return no('Macht gerade Pause.');
  const to = nearestEmpty(s, i);
  if (to < 0) return no('Kein Platz auf dem Brett.');
  if (kind === 'gen') {
    if (s.energy < 1) return [{ t: 'no', why: 'Keine Energie mehr.', energy: true }];
    if (s.energy === energyMax(s)) s.energyAt = now;
    s.energy--;
  }
  s.stats.taps++;
  const id = kind === 'gen' ? drops + (weighted(GEN_LEVELS[level - 1].weights, rnd) + 1) : chestDrop(s, level, rnd);
  s.board[to] = make(s, id);
  const ev = [{ t: 'spawn', from: i, at: to, id }];
  if (--c.left <= 0) {
    if (kind === 'chest') {
      s.board[i] = null;
      ev.push({ t: 'empty', at: i });
    } else {
      c.ready = now + GEN_LEVELS[level - 1].rest;
      ev.push({ t: 'rest', at: i });
    }
  }
  return ev;
}

export const canMerge = (a, b) => isFree(a) && !!b && a !== b && b.lock !== 'snow' && a.id === b.id && split(a.id).level < maxLevel(split(a.id).chain);

/** Drag from one cell to another: merge, move or swap. */
export function move(s, from, to) {
  const a = s.board[from];
  const b = s.board[to];
  if (from === to || !isFree(a)) return no('');
  if (!b) {
    s.board[to] = a;
    s.board[from] = null;
    return [{ t: 'move', from, at: to }];
  }
  if (!canMerge(a, b)) {
    if (!isFree(b)) return no(b.lock === 'ice' && a.id !== b.id ? 'Auf das Eis passt nur das gleiche Item.' : '');
    [s.board[from], s.board[to]] = [b, a];
    return [{ t: 'swap', from, at: to }];
  }
  const { chain, level } = split(a.id);
  const id = chain + (level + 1);
  const fresh = !s.seen.includes(id);
  const item = make(s, id);
  if (CHAINS[chain].kind === 'chest') item.left = a.left + b.left;
  s.board[from] = null;
  s.board[to] = item;
  s.stats.merges++;
  const ev = [{ t: 'merge', from, at: to, id, fresh, thawed: !!b.lock }];
  for (const n of neighbours(to)) {
    const c = s.board[n];
    if (!c?.lock) continue;
    if (c.lock === 'snow') {
      c.lock = 'ice';
      if (!s.seen.includes(c.id)) s.seen.push(c.id);
      ev.push({ t: 'thaw', at: n });
    } else if (['bonus', 'chest'].includes(chainOf(c.id).kind)) {
      delete c.lock; // finds cannot be produced to match, so a second merge next to them is enough
      ev.push({ t: 'free', at: n });
    }
  }
  return ev;
}


// ------------------------------------------------------------------ bag, inbox, selling, shop
export function sell(s, i) {
  const c = s.board[i];
  if (!isFree(c) || chainOf(c.id).kind !== 'goods') return no('Das kannst du nicht verkaufen.');
  const price = sellPrice(c.id);
  s.board[i] = null;
  s.coins += price;
  s.lastSale = { item: c, at: i, price };
  return [{ t: 'sell', at: i, price }];
}

export function undoSale(s) {
  const l = s.lastSale;
  if (!l || s.coins < l.price) return no('');
  const at = s.board[l.at] ? nearestEmpty(s, l.at) : l.at;
  if (at < 0) return no('Kein Platz auf dem Brett.');
  s.board[at] = l.item;
  s.coins -= l.price;
  s.lastSale = null;
  return [{ t: 'unsell', at }];
}

export function stash(s, i) {
  const c = s.board[i];
  if (!isFree(c)) return no('');
  if (c.ready) return no('Erst nach der Pause.');
  if (s.bag.length >= s.bagSize) return no('Das Lager ist voll.');
  s.board[i] = null;
  s.bag.push(c);
  return [{ t: 'stash', at: i }];
}

export function unstash(s, k) {
  const at = nearestEmpty(s, COLS * (ROWS - 1) + 3);
  if (!s.bag[k]) return no('');
  if (at < 0) return no('Kein Platz auf dem Brett.');
  s.board[at] = s.bag.splice(k, 1)[0];
  return [{ t: 'unstash', at }];
}

/** Collection: a chain is complete once every level has been seen. */
export const isComplete = (s, chain) => CHAINS[chain].items.every((_, i) => s.seen.includes(chain + (i + 1)));
export const setGems = (chain) => ALBUM.find((g) => g.kinds.includes(CHAINS[chain].kind)).gems;
export const openSets = (s) => Object.keys(CHAINS).filter((c) => !s.claimed.includes(c) && isComplete(s, c));

export function claimSet(s, chain) {
  if (!openSets(s).includes(chain)) return no('');
  s.claimed.push(chain);
  s.gems += setGems(chain);
  return [{ t: 'claim', chain, gems: setGems(chain) }];
}

export const energyMax = (s) => ENERGY_MAX + s.energyUps * ENERGY_STEP;
export const energyMaxPrice = (s) => ENERGY_STEPS[s.energyUps] ?? null;

export function growEnergy(s) {
  const p = energyMaxPrice(s);
  if (p === null || s.coins < p) return no('Dafür reichen die Münzen nicht.');
  s.coins -= p;
  s.energyUps++;
  return [{ t: 'energyMax', max: energyMax(s) }];
}

export const bagPrice = (s) => (s.bagSize >= BAG_MAX ? null : 40 * 2 ** (s.bagSize - BAG_START));

export function growBag(s) {
  const p = bagPrice(s);
  if (p === null || s.coins < p) return no('Dafür reichen die Münzen nicht.');
  s.coins -= p;
  s.bagSize++;
  return [{ t: 'bag' }];
}

export function takeInbox(s) {
  if (!s.inbox.length) return no('');
  const at = nearestEmpty(s, COLS * (ROWS - 1) + 1);
  if (at < 0) return no('Kein Platz auf dem Brett.');
  s.board[at] = make(s, s.inbox.shift());
  return [{ t: 'gift', at, id: s.board[at].id }];
}

function makeOffer(s, rnd) {
  const id = pick(unlockedChains(s), rnd) + (2 + Math.floor(rnd() * 3));
  return { id, price: units(id) * 7, cur: 'coins' };
}

/** Fixed gem offers of the kiosk. No chests: random contents are not for sale (0021). */
export function gemOffers(s) {
  const gens = unlockedChains(s).map((c) => `${CHAINS[c].from}1`);
  return [{ id: 'energie', n: 100, price: 10 }, ...gens.map((id) => ({ id, price: 30 }))];
}

export function buy(s, offer, rnd) {
  const cur = offer.cur ?? 'gems';
  if (s[cur] < offer.price) return no(cur === 'gems' ? 'Dafür reichen die Edelsteine nicht.' : 'Dafür reichen die Münzen nicht.');
  s[cur] -= offer.price;
  if (offer.id === 'energie') s.energy += offer.n;
  else s.inbox.push(offer.id);
  const k = s.shop.offers.indexOf(offer);
  if (k >= 0) s.shop.offers[k] = makeOffer(s, rnd);
  return [{ t: 'buy', offer }];
}

export function skipRest(s, i) {
  const c = s.board[i];
  if (!c?.ready) return no('');
  if (s.gems < 3) return no('Dafür brauchst du 3 Edelsteine.');
  s.gems -= 3;
  delete c.ready;
  c.left = GEN_LEVELS[split(c.id).level - 1].charges;
  return [{ t: 'ready', at: i }];
}

// ------------------------------------------------------------------ hints and saving
export const findPair = (s) => findPairs(s)[0] ?? null;

/** One pair per item id, dragged item first. */
export function findPairs(s) {
  const seen = new Map();
  const pairs = new Map();
  for (let i = 0; i < s.board.length; i++) {
    const c = s.board[i];
    if (!c || c.lock === 'snow') continue;
    const j = seen.get(c.id);
    if (j !== undefined) {
      if (pairs.has(c.id)) continue;
      if (canMerge(c, s.board[j])) pairs.set(c.id, [i, j]);
      else if (canMerge(s.board[j], c)) pairs.set(c.id, [j, i]);
    } else seen.set(c.id, i);
    if (!c.lock) seen.set(c.id, i);
  }
  return [...pairs.values()];
}

/** Validates a parsed save; anything unusable yields null so that the caller starts a new game. */
export function load(data) {
  if (!data || data.v !== VERSION || !Array.isArray(data.board) || data.board.length !== COLS * ROWS) return null;
  const known = (id) => {
    const m = /^([a-z]+)(\d)$/.exec(id ?? '');
    return !!m && !!CHAINS[m[1]] && m[2] >= 1 && m[2] <= maxLevel(m[1]);
  };
  const ok = [...data.board.filter(Boolean), ...data.bag].every((c) => known(c.id)) && data.inbox.every(known);
  if (!ok) return null;
  data.claimed ??= []; // saves from before 0024
  data.energyUps ??= 0; // saves from before 0023
  delete data.daily; // saves from before 0021
  for (const c of data.board) if (c) delete c.globe;
  return data;
}

const GAME = 'gondel-sieben';
/** Text of a transfer file for another device. */
export const exportSave = (s, now) => JSON.stringify({ game: GAME, savedAt: now, state: s });

/** Reads a transfer file: { savedAt, state }, or null if it is not one. Its texts reach the page, so markup is refused. */
export function importSave(text) {
  try {
    const { game, savedAt, state } = JSON.parse(text);
    const clean = (v) => (v && typeof v === 'object' ? Object.entries(v).every(([k, w]) => clean(k) && clean(w)) : !/[<>&"'`]/.test(String(v)));
    const numbers = ['uid', 'energy', 'energyAt', 'coins', 'gems', 'xp', 'level', 'task', 'told', 'bagSize'];
    if (game !== GAME || !Number.isFinite(savedAt) || !clean(state) || !numbers.every((k) => Number.isFinite(state[k]))) return null;
    if (!['orders', 'seen', 'bag', 'inbox'].every((k) => Array.isArray(state[k])) || !Array.isArray(state.shop?.offers)) return null;
    const loaded = load(state);
    return loaded && { savedAt, state: loaded };
  } catch {
    return null;
  }
}
