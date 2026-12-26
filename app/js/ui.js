// The whole interface: renders the state, turns touches into engine actions and plays events back as effects.
import * as D from './data.js';
import * as E from './engine.js';
import { setArea, setAudio, sfx } from './audio.js';
import { confetti, setSnow, sparks } from './fx.js';
import { drawArea, focusPin, panBy, pinAt, reveal } from './scene.js';

const $ = (s) => document.querySelector(s);
const sprite = (id) => `img/items/${id}.webp`;
const pic = (id, alt = '') => `<img src="${sprite(id)}" alt="${alt}">`;
const mmss = (ms) => { const s = Math.max(0, Math.ceil(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const CUR = { coins: 'muenze1', gems: 'juwel1', energy: 'energie1', xp: 'stern1' };

let s; // game state
let save;
let settings;
let sel = -1;
let shownArea = 1;
let cell = 50;
let busy = false; // a scene sequence is running
let idleSince = Date.now();
let hinted = null; // uids of the pair that is moving
let hintTurn = 0;
const els = new Map(); // uid -> element
const now = () => Date.now();
const rem = () => parseFloat(getComputedStyle(document.documentElement).fontSize);
const rnd = Math.random;

export function start(state, saveFn, prefs) {
  [s, save, settings] = [state, saveFn, prefs];
  shownArea = E.areaOf(Math.min(s.task, D.TASKS.length - 1));
  buildGrid();
  bind();
  layout();
  addEventListener('resize', layout);
  showArea(shownArea, 0);
  render();
  setInterval(second, 1000);
  setInterval(hint, 200);
}

export async function enter() {
  await tellBefore();
}

// ------------------------------------------------------------------ actions and events
function act(events) {
  idleSince = now();
  const first = events[0];
  if (first?.t === 'no') {
    if (first.energy) energyCard();
    else if (first.why) toast(first.why);
    if (first.why) sfx('no');
    render();
    return false;
  }
  commit(events);
  return true;
}

let openCount = null; // complete chains whose gems are waiting
function commit(events) {
  render(events);
  for (const e of events) play(e);
  const open = E.openSets(s);
  if (openCount !== null && open.length > openCount) toast(`Reihe komplett: ${D.CHAINS[open.at(-1)].name}. In der Sammlung warten Edelsteine.`);
  openCount = open.length;
  save(s);
}

function play(e) {
  const at = e.at >= 0 ? centre(e.at) : null;
  switch (e.t) {
    case 'merge': {
      const { level, chain } = D.split(e.id);
      sfx('merge', level);
      sparks(...at, 10 + level * 3);
      navigator.vibrate?.(12);
      if (e.fresh && level >= 4) toast(`Neu entdeckt: ${D.nameOf(e.id)}`);
      if (e.thawed) sparks(...at, 16, 'ice');
      sel = e.at;
      if (D.CHAINS[chain].kind === 'gen') toast(`${D.nameOf(e.id)}: mehr Ladungen, bessere Items`);
      break;
    }
    case 'spawn': sfx('spawn'); break;
    case 'thaw': case 'free': sfx('thaw'); sparks(...at, 12, 'ice'); break;
    case 'collect': sfx('coin'); flyTo(at, e.gives, e.n); break;
    case 'sell': sfx('coin'); if (e.price) flyTo(at, 'coins', e.price); break;
    case 'move': case 'swap': case 'stash': case 'unstash': case 'unsell': sfx('drop'); break;
    case 'gift': sfx('spawn'); sparks(...at, 8); break;
    case 'ready': sfx('tap'); break;
    case 'rest': toast('Leer! Nach einer kurzen Pause geht es weiter.'); break;
    case 'buy': sfx('coin'); if (e.offer.id !== 'energie') toast('Liegt in der Post.'); break;
    case 'bag': sfx('coin'); break;
    case 'claim': sfx('level'); toast(`${e.gems} Edelsteine erhalten`); break;
    case 'energyMax': sfx('level'); toast(`Bis zu ${e.max} Energie`); break;
    case 'orderDone':
      sfx('done');
      e.at.forEach((i) => sparks(...centre(i), 14));
      flyTo(centre(e.at[0]), 'coins', e.order.coins);
      if (e.order.gem) setTimeout(() => flyTo(centre(e.at[0]), 'gems', e.order.gem), 250);
      break;
    case 'level': queueLevel(e); break;
  }
}

const levelQueue = [];
function queueLevel(e) {
  levelQueue.push(e);
  if (!busy) setTimeout(showLevels, 500);
}
async function showLevels() {
  while (levelQueue.length) {
    const e = levelQueue.shift();
    sfx('level');
    confetti(80);
    await modal(`<h2>Level ${e.level}</h2><p>Dein Lohn liegt in der Post.</p>${gifts([...e.gifts, 'juwel1'], { juwel1: `${e.gems} Edelsteine` })}<button class="big" data-close>Weiter</button>`);
  }
}
const gifts = (ids, names = {}) => `<div class="gifts">${ids.map((id) => `<div>${pic(id)}${names[id] ?? D.nameOf(id)}</div>`).join('')}</div>`;

// ------------------------------------------------------------------ layout and rendering
function buildGrid() {
  const grid = $('#grid');
  for (let i = 0; i < D.COLS * D.ROWS; i++) {
    const c = document.createElement('div');
    c.className = `cell${(i % D.COLS + Math.floor(i / D.COLS)) % 2 ? ' odd' : ''}`;
    grid.append(c);
  }
}

function layout() {
  const play = $('#play');
  const cs = getComputedStyle(play);
  const [info, tools] = [$('#info'), $('#tools')]; // below each other on phones, side by side on tablets
  const below = Math.max(info.offsetTop + info.offsetHeight, tools.offsetTop + tools.offsetHeight) - Math.min(info.offsetTop, tools.offsetTop);
  const used = $('#tickets').offsetHeight + below;
  const h = play.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - used - 2 * parseFloat(cs.rowGap) - rem();
  const size = Math.max(30, Math.floor(Math.min((play.clientWidth - 1.875 * rem()) / D.COLS, h / D.ROWS)));
  if (size !== cell || !$('#grid').style.width) {
    cell = size;
    const grid = $('#grid');
    grid.style.width = `${cell * D.COLS}px`;
    grid.style.height = `${cell * D.ROWS}px`;
    grid.querySelectorAll('.cell').forEach((c, i) => {
      c.style.cssText = `width:${cell - 2}px;height:${cell - 2}px;left:${(i % D.COLS) * cell + 1}px;top:${Math.floor(i / D.COLS) * cell + 1}px`;
    });
    if (s) renderBoard();
  }
  if (s && !busy) placePin();
}
const xy = (i) => [(i % D.COLS) * cell, Math.floor(i / D.COLS) * cell];
function centre(i) {
  const g = $('#grid').getBoundingClientRect();
  const o = $('#game').getBoundingClientRect();
  const [x, y] = xy(i);
  return [g.left - o.left + x + cell / 2, g.top - o.top + y + cell / 2];
}

function render(events = []) {
  if (sel >= 0 && !s.board[sel]) sel = -1;
  renderHud();
  renderTickets();
  renderBoard(events);
  renderInfo();
  $('#inboxN').hidden = !s.inbox.length;
  $('#inboxN').textContent = s.inbox.length;
  $('#bagN').hidden = !s.bag.length;
  $('#bagN').textContent = s.bag.length;
  document.querySelector('[data-go=inbox]').classList.toggle('call', s.inbox.length > 0);
}

function renderHud() {
  $('#lvl b').textContent = s.level;
  $('#ring').style.strokeDasharray = `${(s.xp / D.xpNeeded(s.level)) * 100} 100`;
  $('#hEnergy b').textContent = s.energy;
  $('#hEnergy small').textContent = s.energy < E.energyMax(s) ? mmss(s.energyAt + D.ENERGY_MS - now()) : 'voll';
  $('#hCoins b').textContent = s.coins;
  $('#hGems b').textContent = s.gems;
}

function wanted() {
  const ids = new Set(s.orders.flatMap((o) => o.needs));
  D.TASKS[s.task]?.needs.forEach((id) => ids.add(id));
  return ids;
}

function renderBoard(events = []) {
  const grid = $('#grid');
  const alive = new Set();
  const want = wanted();
  const from = new Map(events.filter((e) => e.t === 'spawn').map((e) => [e.at, e.from]));
  s.board.forEach((c, i) => {
    if (!c) return;
    alive.add(c.uid);
    let el = els.get(c.uid);
    const fresh = !el;
    if (fresh) {
      el = document.createElement('div');
      el.className = 'it';
      els.set(c.uid, el);
      grid.append(el);
    }
    const { chain, level } = D.split(c.id);
    const kind = D.CHAINS[chain].kind;
    const looks = `${c.id}|${c.lock ?? ''}|${c.ready ? 1 : 0}`;
    if (el.dataset.looks !== looks) {
      el.dataset.looks = looks;
      const active = !c.lock && (kind === 'gen' || kind === 'chest');
      el.className = `it${active ? ' gen' : ''}${c.lock ? ` ${c.lock}` : ''}${c.ready ? ' rest' : ''}`;
      el.innerHTML = `<img class="main" src="${sprite(c.lock === 'snow' ? 'schnee' : c.id)}" alt="">${active && kind === 'gen' && !c.ready ? `<span class="badge">${pic('energie1')}</span>` : ''}${!c.lock && level === D.maxLevel(chain) ? `<span class="badge crown">${pic('krone')}</span>` : ''}${c.ready ? '<span class="time"></span>' : ''}`;
    }
    el.classList.toggle('wanted', !c.lock && want.has(c.id));
    el.style.width = el.style.height = `${cell}px`;
    const to = `translate(${xy(i)[0]}px,${xy(i)[1]}px)`;
    if (fresh && from.has(i)) {
      const [x, y] = xy(from.get(i));
      el.style.transition = 'none';
      el.style.transform = `translate(${x}px,${y}px)`;
      el.getBoundingClientRect();
      el.style.transition = '';
    }
    if (fresh && events.length) {
      el.classList.add('new');
      el.addEventListener('animationend', () => el.classList.remove('new'), { once: true });
    }
    el.style.transform = to;
  });
  for (const [uid, el] of els) if (!alive.has(uid)) { el.remove(); els.delete(uid); }
  grid.querySelectorAll('.cell').forEach((c, i) => c.classList.toggle('sel', i === sel));
  times();
}

function times() {
  for (const c of s.board) {
    const until = c?.ready;
    if (until) { const t = els.get(c.uid)?.querySelector('.time'); if (t) t.textContent = mmss(until - now()); }
  }
}

function needsHtml(needs) {
  const at = E.findNeeds(s, needs);
  return { html: needs.map((id, i) => `<button class="need${at[i] >= 0 ? ' ok' : ''}" data-chain="${id}" aria-label="${D.nameOf(id)}">${pic(id)}</button>`).join(''), ready: !at.includes(-1) };
}
function storyTicket(big) {
  const t = D.TASKS[s.task];
  if (!t) return big ? '<div class="ticket story"><h3>Alle Stationen leuchten wieder</h3><div class="needs">Die Fahrgäste warten auf dem Brett. Gute Fahrt!</div></div>' : '';
  const n = needsHtml(t.needs);
  return `<div class="ticket story"><h3>${t.title}</h3><div class="needs">${n.html}${big ? `<span class="pay">${n.ready ? '' : 'Items auf dem Brett mergen'}</span>` : ''}</div>${n.ready ? '<button class="big go" data-task>Bauen!</button>' : ''}</div>`;
}
let ticketHtml = '';
function renderTickets() {
  const html = storyTicket(false) + s.orders.map((o, k) => {
    const n = needsHtml(o.needs);
    return `<div class="ticket order"><h3>${o.who}</h3><button class="swap" data-skip="${k}" aria-label="Auftrag tauschen">↻</button><div class="needs">${n.html}<span class="pay"><span>${pic('muenze1')}${o.coins}</span>${o.gem ? `<span>${pic('juwel1')}${o.gem}</span>` : `<span>${pic('stern1')}${o.xp}</span>`}</span></div>${n.ready ? `<button class="big go" data-order="${k}">Abgeben</button>` : ''}</div>`;
  }).join('');
  if (html !== ticketHtml) { ticketHtml = html; $('#tickets').innerHTML = html; }
  const st = storyTicket(true);
  if ($('#sceneTask').dataset.h !== st) { $('#sceneTask').dataset.h = st; $('#sceneTask').innerHTML = st; }
}

function renderInfo() {
  const box = $('#info');
  const c = s.board[sel];
  let html;
  if (!c) {
    const coach = coachText();
    const [title, text] = coach ?? (s.lastSale ? ['Verkauft', D.nameOf(s.lastSale.item.id)] : ['Zwei gleiche ergeben eins', 'Zieh Gleiches aufeinander. Antippen zeigt mehr.']);
    html = `${pic(coach ? 'stern1' : s.lastSale ? s.lastSale.item.id : 'mech5')}<div><b>${title}</b><span>${text}</span></div>${s.lastSale ? '<button class="small" data-do="undo">Zurückholen</button>' : ''}`;
  } else if (c.lock === 'snow') html = `${pic('schnee')}<div><b>Unter Schnee</b><span>Merge direkt daneben, dann taut es.</span></div>`;
  else {
    const { chain, level } = D.split(c.id);
    const ch = D.CHAINS[chain];
    const text = c.lock ? 'Eingefroren. Zieh das gleiche Item darauf.'
      : { gen: c.ready ? 'Macht Pause.' : `Liefert ${D.CHAINS[ch.drops]?.name} für 1 Energie. Noch ${c.left}-mal.`, chest: `Tippen zum Auspacken. Noch ${c.left} Funde.`, bonus: `Tippen: +${ch.values?.[level - 1]}. Gemergt gibt es mehr.`, goods: level < D.maxLevel(chain) ? `Stufe ${level} · ${ch.name}` : `Höchste Stufe · ${ch.name}` }[ch.kind];
    const price = D.sellPrice(c.id);
    const btn = c.lock ? '' : c.ready ? `<button class="small" data-do="rest">${pic('juwel1')}3</button>`
        : ch.kind === 'bonus' ? '<button class="small" data-do="use">Nehmen</button>'
          : ch.kind === 'goods' ? `<button class="small" data-do="sell">${price ? `${pic('muenze1')}${price}` : 'Weg'}</button>` : '';
    html = `<button class="about" data-chain="${c.id}" aria-label="Alle Stufen zeigen">${pic(c.id)}<i>i</i></button><div><b>${D.nameOf(c.id)}</b><span>${text}</span></div>${btn}`;
  }
  if (box.dataset.h !== html) { box.dataset.h = html; box.innerHTML = html; }
}

// ------------------------------------------------------------------ first steps
function coachStep() {
  if (s.task > 0) return null;
  if (E.findNeeds(s, D.TASKS[0].needs).every((i) => i >= 0)) return 'task';
  if (s.stats.merges < 2) return 'merge';
  if (s.stats.taps < 2) return 'tap';
  return E.findPair(s) ? 'merge' : 'tap';
}
const coachText = () => ({
  merge: ['Zieh Gleiches auf Gleiches', 'Aus zwei wird ein besseres. Das taut auch Schnee daneben.'],
  tap: ['Tippe die Lore an', 'Sie liefert neue Items und kostet je 1 Energie.'],
  task: ['Alles beisammen!', 'Tippe oben auf „Bauen!“ und räum den Bahnsteig frei.'],
}[coachStep()]);

let handAnim;
function hand() {
  const h = $('#hand');
  const step = $('#game').dataset.view === 'board' && $('#modal').hidden && $('#talk').hidden && !dragging() ? coachStep() : null;
  const pair = step === 'merge' ? E.findPair(s) : null;
  const gen = step === 'tap' ? s.board.findIndex((c) => c && D.chainOf(c.id).kind === 'gen' && !c.ready) : -1;
  const key = pair ? pair.join() : gen >= 0 ? `g${gen}` : '';
  if (h.dataset.key === key) return;
  h.dataset.key = key;
  handAnim?.cancel();
  h.hidden = !key;
  if (!key) return;
  const p = (i) => { const [x, y] = xy(i); return `translate(${x + cell / 2 - 1.375 * rem()}px,${y + cell / 2 - 1.375 * rem()}px)`; };
  handAnim = pair
    ? h.animate([{ transform: `${p(pair[0])} scale(1.3)`, opacity: 0 }, { transform: p(pair[0]), opacity: 1, offset: 0.2 }, { transform: p(pair[1]), opacity: 1, offset: 0.75 }, { transform: `${p(pair[1])} scale(1.3)`, opacity: 0 }], { duration: 1700, iterations: Infinity })
    : h.animate([{ transform: `${p(gen)} scale(1.4)`, opacity: 0.3 }, { transform: `${p(gen)} scale(.85)`, opacity: 1 }, { transform: `${p(gen)} scale(1.4)`, opacity: 0.3 }], { duration: 1000, iterations: Infinity });
}

function second() {
  const ev = E.tick(s, now(), rnd);
  if (ev.length) commit(ev);
  else { renderHud(); times(); }
  hand();
}

/** After a short rest a pair that can be merged leans towards each other, until the next touch. */
function hint() {
  const p = $('#game').dataset.view === 'board' && !coachStep() && !drag && now() - idleSince >= D.HINT_MS
    ? hinted?.map((uid) => s.board.findIndex((c) => c?.uid === uid)) ?? nextPair() : null;
  const uids = p && !p.includes(-1) ? p.map((i) => s.board[i].uid) : null;
  if (!uids && hinted) hintTurn++;
  hinted = uids;
  for (const [uid, el] of els) el.classList.toggle('hint', !!uids?.includes(uid));
  uids?.forEach((uid, k) => {
    const [a, b] = [xy(p[k]), xy(p[1 - k])];
    const far = Math.hypot(b[0] - a[0], b[1] - a[1]);
    els.get(uid).style.setProperty('--dx', `${((b[0] - a[0]) / far) * 16}%`);
    els.get(uid).style.setProperty('--dy', `${((b[1] - a[1]) / far) * 16}%`);
  });
}
const nextPair = () => { const all = E.findPairs(s); return all[hintTurn % all.length] ?? null; };

// ------------------------------------------------------------------ input
let drag = null;
const dragging = () => !!drag?.moved;

function bind() {
  addEventListener('pointerdown', () => { idleSince = now(); }, true);
  const grid = $('#grid');
  const at = (e) => {
    const r = grid.getBoundingClientRect();
    const x = Math.floor((e.clientX - r.left) / cell);
    const y = Math.floor((e.clientY - r.top) / cell);
    return x >= 0 && y >= 0 && x < D.COLS && y < D.ROWS ? y * D.COLS + x : -1;
  };
  grid.addEventListener('pointerdown', (e) => {
    const i = at(e);
    if (i < 0 || drag || busy) return;
    grid.setPointerCapture(e.pointerId);
    idleSince = now();
    drag = { i, id: e.pointerId, x: e.clientX, y: e.clientY, uid: s.board[i]?.uid, can: E.isFree(s.board[i]), moved: false };
  });
  grid.addEventListener('pointermove', (e) => {
    if (!drag || drag.id !== e.pointerId || !drag.can) return;
    const dx = e.clientX - drag.x;
    const dy = e.clientY - drag.y;
    if (!drag.moved && Math.hypot(dx, dy) < 7) return;
    const el = els.get(drag.uid);
    if (!el || s.board[drag.i]?.uid !== drag.uid) { drag = null; return; }
    if (!drag.moved) { drag.moved = true; el.classList.add('drag'); sfx('pick'); sel = drag.i; hand(); }
    const [x, y] = xy(drag.i);
    el.style.transform = `translate(${x + dx}px,${y + dy}px)`;
  });
  const end = (e) => {
    if (!drag || drag.id !== e.pointerId) return;
    const d = drag;
    drag = null;
    els.get(d.uid)?.classList.remove('drag');
    if (d.moved) {
      if (e.type === 'pointerup' && document.elementFromPoint(e.clientX, e.clientY)?.closest('[data-go=bag]')) { sel = -1; act(E.stash(s, d.i)); return; }
      const to = e.type === 'pointerup' ? at(e) : -1;
      if (to < 0 || to === d.i || s.board[d.i]?.uid !== d.uid) { renderBoard(); return; }
      sel = to;
      if (!act(E.move(s, d.i, to))) { sel = d.i; render(); }
      return;
    }
    if (e.type === 'pointerup') tap(d.i);
  };
  grid.addEventListener('pointerup', end);
  grid.addEventListener('pointercancel', end);

  $('#game').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    const d = b.dataset;
    if (d.chain) return chainCard(d.chain);
    if ('task' in d) return finishTask();
    if (d.order) return act(E.doOrder(s, Number(d.order), rnd));
    if (d.skip) return act(E.skipOrder(s, Number(d.skip), rnd));
    if (d.go === 'scene') return view('scene');
    if (d.go === 'inbox') return s.inbox.length ? act(E.takeInbox(s)) : toast('Keine Post. Belohnungen landen hier.');
    if (d.go === 'bag') return bagCard();
    if (d.go === 'album') return albumCard();
    if (d.go === 'shop') return shopCard();
    if (d.do === 'sell') { const i = sel; sel = -1; return act(E.sell(s, i)); }
    if (d.do === 'undo') return act(E.undoSale(s));
    if (d.do === 'use') return act(E.use(s, sel, now(), rnd));
    if (d.do === 'rest') return act(E.skipRest(s, sel));
  });
  const stage = $('#stage');
  let panX = null;
  stage.onpointerdown = (e) => { panX = e.clientX; stage.setPointerCapture(e.pointerId); };
  stage.onpointermove = (e) => { if (panX !== null) { panBy(stage, e.clientX - panX); panX = e.clientX; placePin(); } };
  stage.onpointerup = stage.onpointercancel = () => { panX = null; };
  $('#toBoard').onclick = () => { sfx('tap'); view('board'); };
  $('#pin').onclick = () => { sfx('tap'); view('board'); };
  $('#prev').onclick = () => showArea(shownArea - 1);
  $('#next').onclick = () => showArea(shownArea + 1);
  $('#hEnergy').onclick = energyCard;
  $('#hGems').onclick = shopCard;
  $('#lvl').onclick = () => modal(`<h2>Level ${s.level}</h2><p>${s.xp} von ${D.xpNeeded(s.level)} Erfahrung. Aufgaben und Fahrgäste bringen dich weiter.</p><button class="big" data-close>Weiter</button>`);
  $('#menu').onclick = settingsCard;
  document.addEventListener('contextmenu', (e) => e.preventDefault());
}

function tap(i) {
  const c = s.board[i];
  if (!c) { sel = -1; render(); return; }
  const kind = D.chainOf(c.id).kind;
  const again = sel === i;
  sel = i;
  if (!c.lock && (kind === 'gen' || kind === 'chest')) {
    const el = els.get(c.uid);
    el.classList.remove('tapped');
    el.getBoundingClientRect();
    el.classList.add('tapped');
    if (act(E.use(s, i, now(), rnd)) && !s.board[i]) sel = -1;
    return;
  }
  if (again && kind === 'bonus' && !c.lock) { act(E.use(s, i, now(), rnd)); return; }
  sfx('tap');
  render();
}

// ------------------------------------------------------------------ views, tasks and story
export function view(v) {
  if (busy && v === 'board') return;
  $('#game').dataset.view = v;
  setSnow(v === 'scene' && shownArea !== 2);
  if (v === 'board') {
    if (shownArea !== currentArea()) showArea(currentArea());
    layout();
    render();
  } else placePin();
  hand();
}
const currentArea = () => E.areaOf(Math.min(s.task, D.TASKS.length - 1));
const doneIn = (a) => Math.max(0, Math.min(D.TASKS_PER_AREA, s.task - (a - 1) * D.TASKS_PER_AREA));

function showArea(a, ms = 400) {
  shownArea = Math.max(1, Math.min(currentArea(), a));
  $('#backdrop').style.backgroundImage = `url(img/areas/${shownArea}-0.webp)`;
  drawArea($('#stage'), shownArea, doneIn(shownArea)).catch(() => toast('Ein Bild fehlt noch. Bitte einmal online öffnen.'));
  sceneSigns();
  focusTask(ms);
  setArea(shownArea);
  setSnow($('#game').dataset.view === 'scene' && shownArea !== 2);
}
function sceneSigns() {
  $('#place').textContent = D.AREAS[shownArea - 1].name;
  $('#prev').disabled = shownArea === 1;
  $('#next').disabled = shownArea >= currentArea();
  $('#bar').innerHTML = Array.from({ length: D.TASKS_PER_AREA }, (_, i) => `<i class="${i < doneIn(shownArea) ? 'on' : ''}"></i>`).join('');
  placePin();
}
async function focusTask(ms) {
  if (busy) return;
  $('#pin').hidden = true;
  await focusPin($('#stage'), shownArea, Math.min(D.TASKS_PER_AREA, doneIn(shownArea) + 1), ms);
  placePin();
}
function placePin() {
  const n = doneIn(shownArea) + 1;
  const show = !busy && shownArea === currentArea() && s.task < D.TASKS.length;
  $('#pin').hidden = !show;
  if (!show) return;
  const [x, y] = pinAt($('#stage'), shownArea, n);
  $('#pin').style.left = `${x}px`;
  const floor = $('#sceneFoot').offsetTop - 10; // keep clear of the ticket below
  $('#pin').style.top = `${floor > 0 ? Math.min(y, floor) : y}px`;
  $('#pin img').src = sprite(D.TASKS[s.task].needs[0]);
}

async function finishTask() {
  if (busy) return;
  const ev = E.doTask(s);
  if (ev[0].t !== 'task') { act(ev); return; }
  const e = ev[0];
  busy = true;
  sel = -1;
  commit(ev);
  const a = Math.floor(e.index / D.TASKS_PER_AREA) + 1;
  const n = (e.index % D.TASKS_PER_AREA) + 1;
  $('#pin').hidden = true;
  $('#sceneFoot').hidden = true;
  if (shownArea !== a) { shownArea = a; await drawArea($('#stage'), a, n - 1).catch(() => {}); }
  view('scene');
  await Promise.all([wait(450), focusPin($('#stage'), a, n)]);
  sfx('build');
  const [x, y] = pinAt($('#stage'), a, n);
  sparks(x, y, 40, 'gold', 13);
  await reveal($('#stage'), a, n).catch(() => {});
  sfx('done');
  sparks(x, y, 26, 'gold', 11);
  flyTo([x, y], 'coins', e.coins);
  setTimeout(() => flyTo([x, y], 'xp', e.xp), 200);
  await wait(900);
  await talk(D.TASKS[e.index].after);
  if (e.newArea || e.end) confetti();
  await modal(`<h2>${e.end ? 'Gondel Sieben ist angekommen' : e.newArea ? 'Station fertig!' : D.TASKS[e.index].title}</h2><p>${e.end ? 'Du hast die Silberkarbahn gerettet. Die Fahrgäste fahren weiter mit dir, so lange du magst.' : 'Die Belohnung liegt in der Post.'}</p>${gifts(e.gives)}<button class="big" data-close>Weiter</button>`);
  busy = false;
  $('#sceneFoot').hidden = false;
  await showLevels();
  if (e.newArea) {
    showArea(currentArea());
    const next = D.AREAS[currentArea() - 1];
    await modal(`<h2>${next.name}</h2><p>${next.open}</p><button class="big" data-close>Aussteigen</button>`);
  }
  sceneSigns();
  focusTask(400);
  render();
  await tellBefore();
}

async function tellBefore() {
  if (s.told >= s.task || !D.TASKS[s.task]) return;
  await talk(D.TASKS[s.task].before);
  s.told = s.task;
  save(s);
}

function talk(lines) {
  return new Promise((done) => {
    const box = $('#talk');
    let i = -1;
    const next = () => {
      if (++i >= lines.length) { box.hidden = true; box.onclick = null; hand(); done(); return; }
      const [who, text] = lines[i];
      const side = who === 'juna' || (who === 'fips' && !lines.some(([w]) => w === 'juna')) ? 'l' : 'r';
      const c = D.CAST[who];
      box.innerHTML = `<img class="who ${side}" src="img/chars/${D.portrait(who, side)}.webp" alt=""><div class="say"><div class="tag">${c.name}<small>${c.role}</small></div>${text}<button class="skip">${i < lines.length - 1 ? 'Weiter ›' : 'Los ›'}</button></div>`;
      sfx(who === 'fips' ? 'whistle' : 'tap');
    };
    box.hidden = false;
    box.onclick = next;
    next();
  });
}

// ------------------------------------------------------------------ cards
let closeCard = null;
/** Shows a card; resolves when it is closed. `onClick` gets every button click inside. */
function modal(html, onClick, look = '') {
  closeCard?.();
  return new Promise((done) => {
    const m = $('#modal');
    m.innerHTML = `<div class="card" role="dialog">${html}${html.includes('data-close') ? '' : '<button class="x" data-close aria-label="Schließen">✕</button>'}</div>`;
    m.className = look;
    m.hidden = false;
    closeCard = () => { closeCard = null; m.hidden = true; m.onclick = null; hand(); done(); };
    m.onclick = (e) => {
      if (e.target === m || e.target.closest('[data-close]')) { e.stopPropagation(); sfx('tap'); closeCard?.(); return; }
      const b = e.target.closest('button');
      if (b && onClick) { e.stopPropagation(); onClick(b); }
    };
  });
}

function chainCard(id) {
  const { chain, level } = D.split(id);
  const ch = D.CHAINS[chain];
  const from = ch.from && D.nameOf(`${ch.from}1`);
  modal(`<h2>${ch.name}</h2><p>${from ? `Quelle: ${from}` : ch.kind === 'gen' ? `Liefert ${D.CHAINS[ch.drops].name}. Zwei gleiche mergen für mehr Ladungen.` : 'Je höher die Stufe, desto mehr steckt drin.'}</p>
    <div class="goods">${ch.items.map((n, i) => { const known = s.seen.includes(chain + (i + 1)); return `<div class="slot${known ? '' : ' unknown'}${i + 1 === level ? ' now' : ''}">${pic(chain + (i + 1))}${known || i + 1 === level ? n : '???'}</div>`; }).join('')}</div>`);
}

/** Heights of the stars in per cent; neighbouring chains get different constellations. */
const SKY = [[41, 69, 33, 64, 28, 59, 33, 67], [67, 36, 62, 28, 56, 69, 36, 59], [33, 64, 72, 38, 31, 59, 72, 41]];
/** Position of every star of a chain and the lines between them; found stars are joined by solid lines. */
function constellation(id, known) {
  const sky = SKY[Object.keys(D.CHAINS).indexOf(id) % SKY.length];
  const [from, to] = known.length < 4 ? [20, 80] : [7.5, 92.5];
  const at = known.map((_, i) => [from + ((to - from) * i) / (known.length - 1), sky[i]]);
  const lines = at.slice(1).map(([x, y], i) => `<line${known[i] && known[i + 1] ? ' class="on"' : ''} x1="${at[i][0]}" y1="${at[i][1]}" x2="${x}" y2="${y}"/>`).join('');
  return { at, svg: `<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${lines}</svg>` };
}

/** Collection of all items; its look follows the place the player is at. */
function albumCard() {
  const look = D.ALBUM_LOOK[shownArea];
  const set = (id) => {
    const { name, items } = D.CHAINS[id];
    const known = items.map((_, i) => s.seen.includes(id + (i + 1)));
    const count = known.filter(Boolean).length;
    const taken = s.claimed.includes(id);
    const gems = E.setGems(id);
    const sky = look === 'stars' ? constellation(id, known) : null;
    const pay = taken ? '<span class="pay">Vollständig ✓</span>'
      : count === items.length ? `<button class="take" data-take="${id}">${pic('juwel1')}${gems} abholen</button>`
        : `<span class="pay" aria-label="Belohnung: ${gems} Edelsteine">${pic('juwel1')}${gems}</span>`;
    return `<div class="set${items.length < 4 ? ' short' : ''}${taken ? ' done' : ''}" data-set="${id}"><h4>${name}</h4>
      <div class="items">${sky?.svg ?? ''}${items.map((n, i) => `<button class="one${known[i] ? '' : ' unknown'}"${sky ? ` style="left:${sky.at[i][0]}%;top:${sky.at[i][1]}%"` : ''} data-name="${known[i] ? `${n}, Stufe ${i + 1}` : 'Noch nicht entdeckt'}" aria-label="${known[i] ? n : 'Noch nicht entdeckt'}">${pic(id + (i + 1))}</button>`).join('')}</div>
      <div class="stub"><span class="count">${count} von ${items.length}</span>${pay}</div>${count === items.length ? '<span class="stamp">Komplett</span>' : ''}</div>`;
  };
  modal(`<header><h2>Sammlung</h2><span class="purse">${pic('juwel1')}<b>${s.gems}</b></span><button class="x" data-close aria-label="Schließen">✕</button></header>
    <div class="sets">${D.ALBUM.map((g) => `<h3>${g.name}</h3><div class="group">${Object.keys(D.CHAINS).filter((c) => g.kinds.includes(D.CHAINS[c].kind)).map(set).join('')}</div>`).join('')}</div>`, (b) => {
    if (b.dataset.name) { sfx('tap'); toast(b.dataset.name); return; }
    if (b.dataset.take && act(E.claimSet(s, b.dataset.take))) {
      $(`[data-set=${b.dataset.take}]`).outerHTML = set(b.dataset.take);
      $('#modal .purse b').textContent = s.gems;
    }
  }, `album ${look}`);
}

function bagCard() {
  const c = s.board[sel];
  const can = E.isFree(c) && !c.ready;
  const p = E.bagPrice(s);
  const slots = Array.from({ length: s.bagSize }, (_, i) => (s.bag[i] ? `<button class="slot" data-out="${i}">${pic(s.bag[i].id)}${D.nameOf(s.bag[i].id)}</button>` : '<div class="slot"></div>')).join('');
  modal(`<h2>Lager</h2><p>Tippe ein Item an, um es zurückzuholen.</p><div class="goods">${slots}${p === null ? '' : `<button class="slot lockd" data-grow>Neuer Platz<span class="price">${pic('muenze1')}${p}</span></button>`}</div>
    <h3></h3>${can ? `<button class="big alt" data-in>${pic(c.id)}Einlagern</button>` : '<p>Zum Einlagern ein Item auf „Lager“ ziehen.</p>'}`, (b) => {
    const ok = 'in' in b.dataset ? act(E.stash(s, sel)) : 'grow' in b.dataset ? act(E.growBag(s)) : act(E.unstash(s, Number(b.dataset.out)));
    if (ok) bagCard();
  });
}

function shopCard() {
  const gem = E.gemOffers(s);
  const slot = (o, k, list) => `<button class="slot" data-${list}="${k}">${pic(o.id === 'energie' ? 'energie2' : o.id)}${o.id === 'energie' ? `${o.n} Energie` : D.nameOf(o.id)}<span class="price">${pic(CUR[o.cur ?? 'gems'])}${o.price}</span></button>`;
  const up = E.energyMaxPrice(s);
  modal(`<h2>Kiosk</h2><p>Alles nur mit Spielgeld, nie mit echtem.</p><h3>Frisch eingetroffen · neu mit jedem Level</h3><div class="goods">${s.shop.offers.map((o, k) => slot(o, k, 'coin')).join('')}</div>
    <h3>Für Edelsteine</h3><div class="goods">${gem.map((o, k) => slot(o, k, 'gem')).join('')}</div>
    <h3>Dauerhaft</h3><div class="row deal">${pic('energie3')}<span><b>Größerer Energiespeicher</b>${up === null ? `Voll ausgebaut: ${E.energyMax(s)}` : `Maximum von ${E.energyMax(s)} auf ${E.energyMax(s) + D.ENERGY_STEP}`}</span>${up === null ? '' : `<button class="small" data-up>${pic('muenze1')}${up}</button>`}</div>`, (b) => {
    if (b.dataset.up !== undefined) { if (act(E.growEnergy(s))) shopCard(); return; }
    const o = b.dataset.coin !== undefined ? s.shop.offers[b.dataset.coin] : gem[b.dataset.gem];
    if (o && act(E.buy(s, o, rnd))) shopCard();
  });
}

function energyCard() {
  const o = E.gemOffers(s)[0];
  const full = s.energyAt + (E.energyMax(s) - s.energy) * D.ENERGY_MS - now();
  modal(`<h2>Energie</h2><p>${s.energy} von ${E.energyMax(s)}. ${s.energy < E.energyMax(s) ? `Füllt sich von selbst auf, auch wenn das Spiel zu ist. Voll in etwa ${Math.floor(full / 3600_000)} Std. ${Math.floor((full % 3600_000) / 60_000)} Min.` : 'Voll aufgeladen.'}</p><div class="gifts"><div>${pic('energie3')}</div></div><button class="big" data-buy>${o.n} Energie für ${o.price} ${pic('juwel1')}</button>`, () => {
    if (act(E.buy(s, o, rnd))) { closeCard?.(); }
  });
}

let installEvent = null;
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); installEvent = e; });

function settingsCard() {
  const sw = (k, label) => `<div class="row"><span>${label}</span><button class="switch" role="switch" aria-checked="${settings[k]}" data-sw="${k}" aria-label="${label}"></button></div>`;
  let sure = false;
  modal(`<h2>Einstellungen</h2>${sw('music', 'Musik')}${sw('sfx', 'Geräusche')}
    <div class="row"><span>Spielstand als Datei sichern</span><button class="small" data-export>Sichern</button></div>
    <div class="row"><span>Spielstand aus Datei laden</span><button class="small" data-import>Laden</button></div>
    <div class="row"><span>Als App installieren</span><button class="small" data-install>Installieren</button></div>
    <div class="row"><span>Neues Spiel (löscht den Stand)</span><button class="small" data-reset>Löschen</button></div>`, async (b) => {
    if (b.dataset.sw) {
      const k = b.dataset.sw;
      settings[k] = !settings[k];
      b.setAttribute('aria-checked', settings[k]);
      setAudio(k, settings[k]);
      sfx('tap');
      save(s);
    } else if ('export' in b.dataset) exportGame();
    else if ('import' in b.dataset) importGame();
    else if ('install' in b.dataset) {
      if (installEvent) { installEvent.prompt(); installEvent = null; } else toast('Im Browsermenü „Zum Startbildschirm hinzufügen“ wählen.');
    } else if ('reset' in b.dataset) {
      if (!sure) { sure = true; b.textContent = 'Wirklich?'; return; }
      restart(null);
    }
  });
}

/** Replace the saved game and start again; the running one must not be saved any more. */
function restart(state) {
  save(state);
  save = () => {};
  location.reload();
}

/** The share sheet reaches the other device directly (AirDrop, Files); elsewhere the file is downloaded. */
async function exportGame() {
  const file = new File([E.exportSave(s, now())], `gondel-sieben-level-${s.level}.txt`, { type: 'text/plain' });
  if (matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [file] })) {
    try { await navigator.share({ files: [file] }); return; } catch (e) { if (e.name === 'AbortError') return; }
  }
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(file), download: file.name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
  toast('Datei gesichert. Öffne sie auf dem anderen Gerät im Spiel unter „Laden“.');
}

function importGame() {
  const input = Object.assign(document.createElement('input'), { type: 'file' }); // no filter: iPadOS greys out too much
  input.onchange = async () => {
    const found = E.importSave(await input.files[0].text().catch(() => ''));
    if (!found) { toast('Das ist kein Spielstand von Gondel Sieben.'); return; }
    const row = (label, g) => `<div class="row"><span>${label}</span><b>Level ${g.level}, ${Math.min(g.task, D.TASKS.length)} von ${D.TASKS.length} Aufgaben</b></div>`;
    modal(`<h2>Spielstand laden?</h2><p>Der Stand auf diesem Gerät wird ersetzt.</p>${row(`Datei vom ${new Date(found.savedAt).toLocaleDateString('de-DE')}`, found.state)}${row('Dieses Gerät', s)}
      <div class="choice"><button class="big alt" data-close>Abbrechen</button><button class="big" data-load>Laden</button></div>`, (b) => { if ('load' in b.dataset) restart(found.state); });
  };
  input.click();
}

// ------------------------------------------------------------------ small effects
let toastTimer;
function toast(text) {
  const t = $('#toast');
  t.textContent = text;
  t.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('on'), 2200);
}

function flyTo([x, y], kind, n) {
  const target = { coins: '#hCoins', gems: '#hGems', energy: '#hEnergy', xp: '#lvl' }[kind];
  const o = $('#game').getBoundingClientRect();
  const r = $(target).getBoundingClientRect();
  const [tx, ty] = [r.left - o.left + 18, r.top - o.top + 18];
  const label = document.createElement('span');
  label.textContent = `+${n}`;
  $('#fly').append(label);
  label.animate([{ transform: `translate(${x - 14}px,${y - 20}px)`, opacity: 1 }, { transform: `translate(${x - 14}px,${y - 64}px)`, opacity: 0 }], { duration: 1100, easing: 'ease-out' }).onfinish = () => label.remove();
  const count = Math.min(8, 2 + Math.floor(n / 4));
  for (let i = 0; i < count; i++) {
    const el = new Image();
    el.src = sprite(CUR[kind]);
    $('#fly').append(el);
    const [mx, my] = [x + (Math.random() - 0.5) * 110, y + (Math.random() - 0.2) * 70];
    el.animate([{ transform: `translate(${x}px,${y}px) scale(.4)` }, { transform: `translate(${mx}px,${my}px) scale(1)`, offset: 0.35, easing: 'ease-in' }, { transform: `translate(${tx}px,${ty}px) scale(.6)` }], { duration: 650 + i * 60, easing: 'ease-out' }).onfinish = () => {
      el.remove();
      const t = $(target);
      t.classList.remove('bump');
      t.getBoundingClientRect();
      t.classList.add('bump');
    };
  }
}
