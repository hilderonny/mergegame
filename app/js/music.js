// The music as data: one original piece per area. Pure, audio.js turns the notes into sound.
const STEP = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const midi = (n) => STEP[n[0]] + (n[1] === '#' ? 1 : n[1] === 'b' ? -1 : 0) + 12 * (Number(n.at(-1)) + 1);
const notes = (s) => s.split(' ').map(midi);

/** One bar of melody in eighths ('-' holds the note, '.' is a rest) as [beat, note, beats]. */
function melody(s) {
  const out = [];
  s.split(' ').forEach((k, i) => {
    if (k === '-') out.at(-1)[2] += 0.5;
    else if (k !== '.') out.push([i / 2, midi(k), 0.5]);
  });
  return out;
}
const bars = (rows) => rows.map(([bass, chord, mel]) => ({ bass: notes(bass), chord: notes(chord), mel: melody(mel) }));

// A bar has a bass (root, second note), a chord and a melody. `lead` names the melody instrument
// of each round, null leaves the accompaniment alone. `back` yields [instrument, beat, note, beats, volume].
export const TUNES = {
  // Valley station: a brisk march in G, the old machinery ticks along.
  1: {
    bpm: 116, beats: 4, lead: ['zither', 'bell', 'zither', null], vol: { zither: 0.2, bell: 0.12 },
    bars: bars([
      ['G2 D2', 'G3 B3 D4', 'D5 - G5 B5 A5 G5 E5 -'], ['G2 D2', 'G3 B3 D4', 'D5 - B4 D5 G5 - - .'],
      ['C3 G2', 'G3 C4 E4', 'E5 - G5 E5 C5 - E5 -'], ['D3 A2', 'F#3 A3 D4', 'F#5 - E5 F#5 A5 - - .'],
      ['G2 D2', 'G3 B3 D4', 'B5 - G5 B5 A5 G5 D5 -'], ['E2 B2', 'G3 B3 E4', 'E5 - G5 - B5 - G5 -'],
      ['D3 A2', 'F#3 C4 D4', 'C6 B5 A5 - F#5 - A5 -'], ['G2 D2', 'G3 B3 D4', 'G5 - D5 - G5 - - .'],
      ['E2 B2', 'G3 B3 E4', 'E5 - - F#5 E5 - B4 -'], ['B2 F#2', 'F#3 B3 D4', 'D5 - F#5 - B5 - - .'],
      ['C3 G2', 'G3 C4 E4', 'E5 - - G5 E5 - C5 -'], ['G2 D2', 'G3 B3 D4', 'D5 - G5 - B5 - - .'],
      ['A2 E2', 'A3 C4 E4', 'C6 - - B5 A5 - E5 -'], ['C3 G2', 'G3 C4 E4', 'G5 - E5 - C5 - E5 -'],
      ['D3 A2', 'F#3 C4 D4', 'F#5 - A5 - C6 - A5 F#5'], ['D3 A2', 'F#3 A3 D4', 'D5 - E5 - F#5 - - .'],
    ]),
    back: ({ bass, chord }) => [
      ['bass', 0, bass[0], 0.9, 0.32], ['bass', 2, bass[1], 0.9, 0.26],
      ...[1, 3].flatMap((b) => chord.map((m, i) => ['zither', b + i * 0.02, m, 0.7, 0.07])),
      ...[0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5].map((b) => ['tick', b, 0, 0.1, b % 1 ? 0.05 : 0.1]),
    ],
  },
  // Stone pine hut: a slow song in F for accordion and dulcimer, the stove crackles.
  2: {
    bpm: 84, beats: 3, lead: ['reed', 'reed', 'zither', null], vol: { reed: 0.075, zither: 0.17 },
    bars: bars([
      ['F2 C3', 'A3 C4 F4', 'A4 - - - C5 -'], ['F2 C3', 'A3 C4 F4', 'F5 - - E5 D5 C5'],
      ['Bb2 F2', 'Bb3 D4 F4', 'D5 - - - F5 -'], ['F2 C3', 'A3 C4 F4', 'C5 - - - - .'],
      ['D3 A2', 'A3 D4 F4', 'A4 - D5 - F5 -'], ['Bb2 F2', 'Bb3 D4 F4', 'F5 - - D5 Bb4 -'],
      ['C3 G2', 'G3 C4 E4', 'G4 - C5 - E5 -'], ['F2 C3', 'A3 C4 F4', 'F5 - - - - .'],
      ['Bb2 F2', 'Bb3 D4 F4', 'D5 - - F5 Bb5 -'], ['F2 C3', 'A3 C4 F4', 'A5 - - - F5 -'],
      ['G2 D3', 'G3 Bb3 D4', 'G5 - - F5 D5 -'], ['C3 G2', 'G3 C4 E4', 'E5 - - - G5 -'],
      ['D3 A2', 'A3 D4 F4', 'F5 - - E5 D5 -'], ['Bb2 F2', 'Bb3 D4 F4', 'D5 - F5 - D5 -'],
      ['C3 G2', 'G3 Bb3 E4', 'C5 - Bb4 - G4 -'], ['F2 C3', 'A3 C4 F4', 'A4 - - - - .'],
    ]),
    back: ({ bass, chord: [a, b, c] }, i) => [
      ['bass', 0, bass[0], 2.6, 0.3], ['bass', 2, bass[1], 0.9, 0.14],
      ...[a, b, c, b].map((m, k) => ['dulcimer', 1 + k / 2, m, 1.6, 0.1]),
      ...[[0.35, 0.05], [1.8, 0.03], [1.95, 0.06], [2.6, 0.04]].filter((_, k) => (i * 5 + k * 3) % 4 < 2).map(([t, v]) => ['crackle', t, 0, 0.1, v]),
    ],
  },
  // Observatory: a wide, floating night sky in E for glass sounds over soft chords.
  3: {
    bpm: 66, beats: 4, lead: ['bell', null, 'glass', null], vol: { bell: 0.12, glass: 0.1 },
    bars: bars([
      ['A2 E3', 'E4 G#4 C#5', 'B5 - - - G#5 - - -'], ['A2 E3', 'D#4 F#4 B4', 'F#5 - - - D#5 - - -'],
      ['G#2 D#3', 'D#4 G#4 B4', 'D#5 - - - - - B5 -'], ['C#3 G#2', 'E4 G#4 C#5', 'G#5 - - - - - . .'],
      ['A2 E3', 'E4 A4 C#5', 'C#6 - - - B5 - - -'], ['G#2 E3', 'E4 G#4 B4', 'G#5 - - - E5 - - -'],
      ['F#2 C#3', 'E4 A4 C#5', 'A5 - - - C#6 - E6 -'], ['B2 F#2', 'D#4 F#4 B4', 'D#6 - - - - - . .'],
      ['C#3 G#2', 'E4 G#4 C#5', 'E6 - - - D#6 - B5 -'], ['A2 E3', 'E4 A4 C#5', 'C#6 - - - - - - .'],
      ['E2 B2', 'E4 G#4 B4', 'B5 - - - G#5 - E5 -'], ['B2 F#2', 'D#4 F#4 B4', 'F#5 - - - - - - .'],
      ['F#2 C#3', 'E4 A4 C#5', 'A5 - - - G#5 - F#5 -'], ['C#3 G#2', 'E4 G#4 C#5', 'E5 - - - G#5 - - -'],
      ['A2 E3', 'E4 A4 C#5', 'C#6 - B5 - A5 - - -'], ['B2 F#2', 'E4 F#4 B4', 'B5 - - - - - . .'],
    ]),
    back: ({ bass, chord }, i) => [
      ['bass', 0, bass[0], 3.8, 0.2],
      ...[bass[1], ...chord].map((m) => ['pad', 0, m, 4.3, 0.035]),
      ...[0, 1, 2, 1, 2, 0].map((c, k) => ['glass', 0.5 + k / 2, chord[c] + (i % 2 && k > 2 ? 24 : 12), 1.8, 0.04]),
    ],
  },
};

/** All notes of a bar, counted endlessly from 0: [instrument, beat, note, beats, volume]. */
export function barNotes(tune, n) {
  const i = n % tune.bars.length;
  const lead = tune.lead[Math.floor(n / tune.bars.length) % tune.lead.length];
  const mel = lead ? tune.bars[i].mel.map(([b, m, len]) => [lead, b, m, len, tune.vol[lead]]) : [];
  return [...tune.back(tune.bars[i], i), ...mel];
}
