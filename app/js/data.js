// All game content and balancing. Every fact lives here once; engine and UI only read it.
// Item id = chain id + level, e.g. "mech3". Sprites have the same name (img/items/<id>.webp).

export const COLS = 7;
export const ROWS = 8;

export const ENERGY_MAX = 100; // at the start; the kiosk raises it
export const ENERGY_STEP = 20;
export const ENERGY_STEPS = [500, 1000, 2000, 4000, 8000]; // coins per step, expensive on purpose (0023)
export const ENERGY_MS = 90_000; // one point every 90 seconds
export const HINT_MS = 2000; // rest before a mergeable pair moves
export const BAG_START = 4;
export const BAG_MAX = 12;

/** kind: goods (deliver, sell) · gen (generator) · chest (finite generator) · bonus (tap to collect) */
export const CHAINS = {
  mech: { kind: 'goods', name: 'Mechanik', from: 'lore', items: ['Schraube', 'Mutter', 'Druckfeder', 'Kugellager', 'Zahnrad', 'Getriebe', 'Seilrolle', 'Seilbahnmotor'] },
  holz: { kind: 'goods', name: 'Bergholz', from: 'stumpf', items: ['Tannenzapfen', 'Tannenzweig', 'Holzscheite', 'Bretter', 'Transportkiste', 'Sitzbank', 'Hüttentür'] },
  kakao: { kind: 'goods', name: 'Hüttenkakao', from: 'ofen', items: ['Kakaobohnen', 'Schokoladentafel', 'Heißer Kakao', 'Sahnekakao', 'Kakaokanne', 'Schokotorte', 'Schokobrunnen'] },
  wolle: { kind: 'goods', name: 'Bergwolle', from: 'schaf', items: ['Wollflocke', 'Wollknäuel', 'Hüttensocken', 'Bommelmütze', 'Ringelschal', 'Schneekissen', 'Deckenstapel'] },
  licht: { kind: 'goods', name: 'Kristalllicht', from: 'geode', items: ['Kristallsplitter', 'Bergkristall', 'Kristallstufe', 'Leuchtkugel', 'Kristalllaterne', 'Signallicht', 'Kristalllüster'] },
  optik: { kind: 'goods', name: 'Sternenoptik', from: 'koffer', items: ['Linse', 'Lupe', 'Eddas Brille', 'Fernglas', 'Handfernrohr', 'Sternenteleskop'] },

  lore: { kind: 'gen', name: 'Schrottlore', drops: 'mech', items: ['Rostige Lore', 'Werkslore', 'Prunklore'] },
  stumpf: { kind: 'gen', name: 'Hackstock', drops: 'holz', items: ['Hackstock', 'Holzplatz', 'Försterplatz'] },
  ofen: { kind: 'gen', name: 'Kakaoherd', drops: 'kakao', items: ['Gusseiserner Herd', 'Roter Herd', 'Kachelherd'] },
  schaf: { kind: 'gen', name: 'Bergschaf', drops: 'wolle', items: ['Bergschaf', 'Glockenschaf', 'Mützenschaf'] },
  geode: { kind: 'gen', name: 'Geode', drops: 'licht', items: ['Kleine Geode', 'Tiefe Geode', 'Regenbogengeode'] },
  koffer: { kind: 'gen', name: 'Optikkoffer', drops: 'optik', items: ['Alter Optikkoffer', 'Eddas Koffer', 'Sternenkoffer'] },

  kiste: { kind: 'chest', name: 'Fundkiste', items: ['Verschneite Kiste', 'Kapitänstruhe'] },

  muenze: { kind: 'bonus', name: 'Münzen', gives: 'coins', values: [6, 16, 42], items: ['Münze', 'Münzstapel', 'Münzberg'] },
  juwel: { kind: 'bonus', name: 'Edelsteine', gives: 'gems', values: [1, 3, 8], items: ['Smaragd', 'Smaragdpaar', 'Smaragdschatz'] },
  energie: { kind: 'bonus', name: 'Energie', gives: 'energy', values: [12, 30, 70], items: ['Funke', 'Akku', 'Akkupack'] },
  stern: { kind: 'bonus', name: 'Erfahrung', gives: 'xp', values: [4, 11, 28], items: ['Stern', 'Doppelstern', 'Sternbild'] },
};

/** Per generator level: charges before the pause, pause length, weights for item level 1, 2, 3 … */
export const GEN_LEVELS = [
  { charges: 14, rest: 180_000, weights: [78, 19, 3] },
  { charges: 22, rest: 150_000, weights: [66, 26, 8] },
  { charges: 34, rest: 120_000, weights: [48, 32, 15, 5] },
];
export const CHEST_LEVELS = [{ charges: 5 }, { charges: 8 }];

export const split = (id) => {
  const m = /^([a-z]+)(\d)$/.exec(id);
  return { chain: m[1], level: Number(m[2]) };
};
export const chainOf = (id) => CHAINS[split(id).chain];
export const nameOf = (id) => chainOf(id).items[split(id).level - 1];
export const maxLevel = (chain) => CHAINS[chain].items.length;
export const units = (id) => 2 ** (split(id).level - 1);
export const sellPrice = (id) => (chainOf(id).kind === 'goods' && split(id).level > 1 ? Math.round(units(id) * 0.75) + 1 : 0);

export const CAST = {
  juna: { name: 'Juna', role: 'Seilbahnmechanikerin' },
  korbi: { name: 'Korbinian', role: 'Schaffner a. D.' },
  edda: { name: 'Edda', role: 'Astronomin' },
  fips: { name: 'Fips', role: 'Murmeltier vom Dienst' },
};

/** Who stands on the right looks left: a picture of its own, so that writing stays readable. */
export const portrait = (who, side) => (side === 'r' ? `${who}-r` : who);
export const PORTRAITS = ['juna', 'korbi-r', 'edda-r', 'fips', 'fips-r'];

/** Collection: groups of chain kinds and the gems for a complete chain, once each (0024). */
export const ALBUM = [
  { name: 'Fundstücke', kinds: ['goods'], gems: 15 },
  { name: 'Quellen', kinds: ['gen'], gems: 10 },
  { name: 'Belohnungen', kinds: ['bonus', 'chest'], gems: 5 },
];
/** Look of the collection per area id. */
export const ALBUM_LOOK = { 1: 'tickets', 2: 'shelf', 3: 'tickets' };

export const AREAS = [
  { id: 1, name: 'Talstation Silberkar', open: 'Die Seilbahn steht seit vierzig Jahren still.' },
  { id: 2, name: 'Zirbenhütte', open: 'Mittelstation. Hier soll es einmal nach Kakao geduftet haben.' },
  { id: 3, name: 'Sternwarte am Gipfel', open: 'Oben brennt kein Licht. Oder doch?' },
];

/** Story tasks in order, eight per area. `before` is shown when the task opens, `after` when it is done. */
export const TASKS = [
  { title: 'Schnee räumen', needs: ['holz2', 'mech2'], gives: ['energie1'],
    before: [['juna', 'Talstation Silberkar. Auf der Karte sah das … aufrechter aus.'], ['korbi', 'Halt! Hier fährt nichts mehr, Fräulein. Seit Gondel Sieben nicht mehr.'], ['juna', 'Dann passt es ja: In meiner Post lag eine Fahrkarte. Für Gondel Sieben.']],
    after: [['korbi', 'Bahnsteig frei! Das habe ich seit vierzig Jahren nicht gerufen.'], ['fips', 'Pfiiiet!']] },
  { title: 'Bahnsteig erneuern', needs: ['holz3', 'mech3'], gives: ['muenze2'],
    before: [['juna', 'Auf diesen Brettern breche ich mir das Bein, bevor ich eine Schraube gedreht habe.']],
    after: [['juna', 'Trägt. Korbinian, was ist damals eigentlich passiert?'], ['korbi', 'Sie fuhr los. Und kam nie an. Mehr gibt es nicht zu sagen.']] },
  { title: 'Bank aufstellen', needs: ['holz4', 'mech2'], gives: ['ofen1'],
    before: [['korbi', 'Mein Rücken wartet länger auf eine Bank als du auf eine Antwort.']],
    after: [['korbi', 'Ah. Dafür verrate ich dir was: In der Hütte steht noch mein alter Herd. Nimm ihn mit.'], ['juna', 'Kakao am Arbeitsplatz. Ich bleibe.']] },
  { title: 'Türen und Fenster richten', needs: ['holz4', 'mech4'], gives: ['energie1', 'juwel1'],
    before: [['juna', 'Hinter den Brettern ist noch Glas. Das Stationshaus will gar nicht aufgeben.']],
    after: [['juna', 'Hier hängt der letzte Fahrplan. Gondel Sieben, Abfahrt 21:40, Vollmond.'], ['korbi', 'Sternschnuppennacht. Der ganze Ort hat hochgeschaut.']] },
  { title: 'Dach decken', needs: ['holz5', 'kakao4'], gives: ['kiste1'],
    before: [['juna', 'Ich decke das Dach, du kochst Kakao. Arbeitsteilung.'], ['korbi', 'Ich koche. Du fällst bitte nicht runter.']],
    after: [['fips', 'Pfiet, pfiet!'], ['juna', 'Fips hat unter den Schindeln einen Funkspruch gefunden: „Sieben … Licht … oben …“ Der Rest fehlt.']] },
  { title: 'Fahrkartenschalter öffnen', needs: ['holz5', 'kakao4', 'mech5'], gives: ['lore1'],
    before: [['korbi', 'Ohne Schalter keine Fahrkarten, ohne Fahrkarten keine Ordnung.']],
    after: [['korbi', 'Zeig deine Karte noch mal her. Diese Lochung … das ist meine Zange. Aber die liegt oben am Gipfel.']] },
  { title: 'Antriebsrad reparieren', needs: ['mech6', 'holz5'], gives: ['energie2'],
    before: [['juna', 'Das große Rad. Wenn das läuft, läuft alles.']],
    after: [['juna', 'Hörst du das? Es summt!'], ['korbi', 'Das Seil singt. Ich hatte vergessen, wie das klingt.']] },
  { title: 'Gondel Eins flottmachen', needs: ['mech6', 'kakao5', 'holz6'], gives: ['schaf1', 'kiste1'],
    before: [['juna', 'Gondel Eins kriegt neuen Lack, neue Lager und eine Kanne Kakao für unterwegs.']],
    after: [['korbi', 'Einsteigen, bitte! Nächster Halt: Zirbenhütte.'], ['juna', 'Du kommst mit?'], ['korbi', 'Irgendwer muss ja die Türen schließen.']] },

  { title: 'Fenster freilegen', needs: ['wolle4', 'holz6'], gives: ['energie1'],
    before: [['juna', 'Dunkel, kalt, zugenagelt. Und ein Schaf.'], ['korbi', 'Das gehört zur Hütte. Das Schaf hat Vorfahrt.']],
    after: [['juna', 'Von hier sieht man bis zum Gipfel. Da oben hat gerade etwas geblinkt!']] },
  { title: 'Kachelofen setzen', needs: ['mech7', 'wolle4'], gives: ['geode1'],
    before: [['korbi', 'Früher war der Ofen das Herz der Hütte. Jetzt ist er ein Haufen.']],
    after: [['juna', 'Hinter den Kacheln lag eine Geode. Sie leuchtet, sobald der Ofen warm wird.']] },
  { title: 'Boden und Teppich legen', needs: ['holz6', 'wolle5', 'kakao4'], gives: ['muenze2', 'stern1'],
    before: [['juna', 'Drei Löcher im Boden. Fips wohnt in mindestens zweien.']],
    after: [['fips', 'Pfiet …'], ['juna', 'Er legt mir einen Brief hin. Adresse: „An Edda, Sternwarte“. Absender: K.']] },
  { title: 'Theke einbauen', needs: ['kakao6', 'holz6', 'licht4'], gives: ['ofen1', 'stumpf1'],
    before: [['juna', 'K wie Korbinian?'], ['korbi', 'K wie … Kakao. Bau lieber die Theke.']],
    after: [['korbi', 'Na gut. Edda hat oben die Sterne gezählt. Ich habe ihr jeden Freitag Torte hochgeschickt.']] },
  { title: 'Sofa beziehen', needs: ['wolle6', 'holz6'], gives: ['energie2'],
    before: [['juna', 'Das Sofa hat mehr Federn draußen als drinnen.']],
    after: [['korbi', 'In jener Nacht lag in Gondel Sieben nur Fracht. Eine Torte. Und eine Frage.'], ['juna', 'Eine Frage?'], ['korbi', 'Ob sie mit mir tanzen will.']] },
  { title: 'Regal einräumen', needs: ['holz7', 'licht5', 'kakao6'], gives: ['schaf1', 'juwel2'],
    before: [['juna', 'Tassen, Bücher, Laterne. Dann ist es eine Hütte und kein Lagerraum.']],
    after: [['juna', 'Im Hüttenbuch steht ein Eintrag von letzter Woche! „Licht geprüft. E.“'], ['korbi', 'E.?']] },
  { title: 'Kristalllüster aufhängen', needs: ['licht7', 'mech6'], gives: ['geode1', 'energie2'],
    before: [['juna', 'Wenn oben jemand schaut, soll man uns sehen. Wir brauchen das hellste Licht am Berg.']],
    after: [['juna', 'Lang, lang, kurz. Da oben antwortet jemand!'], ['korbi', 'Das ist ihr Zeichen. Sie ist noch da.']] },
  { title: 'Tisch decken', needs: ['kakao6', 'wolle6', 'holz6'], gives: ['koffer1', 'kiste2'],
    before: [['korbi', 'Man fährt nicht mit leeren Händen zu Edda. Es braucht eine Torte. Wie damals.']],
    after: [['edda', 'Hier Sternwarte. Wer immer den Lüster angemacht hat: Bringt Werkzeug. Und den Mann mit der Torte.'], ['korbi', 'Mütze sitzt?'], ['juna', 'Mütze sitzt.']] },

  { title: 'Weg zur Sternwarte räumen', needs: ['licht6', 'mech7'], gives: ['energie2'],
    before: [['edda', 'Ihr seid spät. Vierzig Jahre, um genau zu sein.'], ['korbi', 'Das Seil war gerissen.'], ['edda', 'Der Weg ist auch zu. Schaufeln stehen da drüben.']],
    after: [['edda', 'Gute Arbeit. Die Fahrkarte kam übrigens von mir. Ich dachte, eine Mechanikerin ist hartnäckiger als ein Schaffner.']] },
  { title: 'Treppe und Geländer bauen', needs: ['holz7', 'mech7'], gives: ['lore1', 'muenze3'],
    before: [['edda', 'Die Stufen sind eine Frechheit. Ich nehme seit Jahren das Fenster.']],
    after: [['juna', 'Warum hast du dich nie gemeldet?'], ['edda', 'Habe ich. Jede Nacht, mit Licht. Unten hat niemand mehr hochgeschaut.']] },
  { title: 'Kuppel schließen', needs: ['mech8', 'optik4'], gives: ['koffer1', 'energie2'],
    before: [['edda', 'Es schneit mir ins Teleskop. Wissenschaftlich ist das nicht haltbar.']],
    after: [['fips', 'Pfiiiet!'], ['edda', 'Das Murmeltier hat recht. Die Kuppel ist schöner als vorher.']] },
  { title: 'Teleskop aufbauen', needs: ['optik6', 'mech7'], gives: ['kiste2'],
    before: [['juna', 'Linse für Linse. Das wird das größte Teil, das ich je gebaut habe.']],
    after: [['edda', 'Schau durch. Siehst du den Stern neben dem Deichselende?'], ['juna', 'Der steht in keinem Katalog.'], ['edda', 'Doch. In meinem. Er heißt Sieben.']] },
  { title: 'Laternen entzünden', needs: ['licht7', 'licht6'], gives: ['geode1', 'juwel2'],
    before: [['edda', 'Vier Laternen, damit unten jeder weiß: Wir sind wieder da.']],
    after: [['korbi', 'Im Tal gehen die Lichter an. Eins nach dem anderen.']] },
  { title: 'Himmelsmodell reparieren', needs: ['optik6', 'mech8'], gives: ['energie3'],
    before: [['edda', 'Das Modell zeigt die Sternschnuppennacht an. Wenn es denn liefe.']],
    after: [['edda', 'Es dreht sich. Und es zeigt auf … heute.']] },
  { title: 'Schuppen öffnen', needs: ['holz7', 'mech7', 'wolle6'], gives: ['stumpf1', 'kiste2'],
    before: [['juna', 'Was ist eigentlich in dem Schuppen?'], ['edda', 'Etwas, das ich allein nie reparieren konnte.']],
    after: [['korbi', 'Unter dem Tuch … das ist doch …'], ['edda', 'Sie kam an, Korbinian. In jener Nacht. Danach riss das Seil.']] },
  { title: 'Gondel Sieben vergolden', needs: ['mech8', 'wolle7', 'kakao7'], gives: ['kiste2', 'juwel3', 'energie3'],
    before: [['juna', 'Motor, Decken, Schokobrunnen. Gondel Sieben fährt heute noch.']],
    after: [['edda', 'Deine Karte lag noch auf dem Sitz. „Möchtest du tanzen?“'], ['korbi', 'Und?'], ['edda', 'Ja. Aber erst Torte.'], ['juna', 'Gondel Sieben, Abfahrt 21:40. Diesmal kommt sie an.'], ['fips', 'Pfiiiiiiet!']] },
];
export const TASKS_PER_AREA = 8;

export const PASSENGERS = ['Frau Lerch', 'Skiclub Untertal', 'Herr Pfannstiel', 'Die Zwillinge', 'Bäckerei Krume', 'Tante Rosalie', 'Bergwacht', 'Wandergruppe Nord', 'Herr Okafor', 'Schulklasse 4b', 'Postbote Emil', 'Chor Silberklang', 'Frau Yıldız', 'Imker Watzke'];

/** Generators become part of random orders once their story task is done. */
export const UNLOCK = { mech: 0, holz: 0, kakao: 3, wolle: 8, licht: 10, optik: 16 };

/** Extra generator copies as level rewards, so that everything can be upgraded by merging. */
export const LEVEL_GIFTS = { 3: 'stumpf1', 5: 'lore1', 7: 'ofen1', 9: 'schaf1', 11: 'stumpf1', 12: 'lore1', 13: 'geode1', 14: 'koffer1' };
export const xpNeeded = (level) => 14 + level * 12;

/**
 * Start board, bottom rows open, snow towards the summit.
 * ". " free · "~id" snow (hidden) · "*id" ice (visible, thaws when merged onto) · "id" free item
 */
export const START_BOARD = `
~juwel1  ~wolle3 ~licht3 ~kiste2 ~licht3 ~wolle3 ~juwel1
~licht2  ~kakao4 ~wolle2 ~holz5  ~wolle2 ~mech5  ~licht2
~kakao3  ~mech4  ~energie2 ~kakao3 ~stern2 ~holz4 ~kakao3
~holz4   ~kakao2 ~holz3  ~mech4  ~mech3  ~kakao2 ~mech4
~mech3   ~holz3  *mech2  ~kiste1 *holz2  ~mech3  ~holz3
~muenze1 *holz2  .       lore1   .       *mech2  ~muenze1
*mech1   .       mech1   .       holz1   .       *holz1
.        holz1   .       stumpf1 .       mech1   .
`.trim().split('\n').map((r) => r.trim().split(/\s+/));
