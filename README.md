# Gondel Sieben

**Eine stillgelegte Seilbahn, eine Fahrkarte ohne Absender und eine Gondel, die nie ankam.**

![Juna, das Murmeltier Fips und Korbinian vor der verfallenen Talstation](docs/img/titelbild.webp)

Seit vierzig Jahren steht die Silberkarbahn still. Dann findet die Mechanikerin Juna eine Fahrkarte in ihrer Post, ausgestellt für Gondel Sieben. Ausgerechnet für die Gondel, die damals losfuhr und nie ankam. Also packt sie ihr Werkzeug ein und fährt ins Silberkar.

„Gondel Sieben“ ist ein ruhiges Merge-Spiel: Du ziehst gleiche Dinge aufeinander, machst Besseres daraus und bringst damit Station für Station die Bahn wieder in Gang.

### [▶ Jetzt im Browser spielen](https://hilderonny.github.io/mergegame/)

Kostenlos, ohne Anmeldung, auf Deutsch. Gemacht für das iPad im Hochformat, läuft auch auf Handy und Rechner.

## Aus Ruinen wird ein Reiseziel

Jede der 24 Renovierungen verändert das Bild: Der Schnee verschwindet, das Dach wird rot, im Fenster geht Licht an.

| Vorher | Nachher |
|:---:|:---:|
| ![Verfallene Talstation im Schnee](docs/img/talstation-vorher.webp) | ![Renovierte Talstation mit Fahrkartenschalter, Bank und roter Gondel](docs/img/talstation-nachher.webp) |

## Aus zwei mach eins

Aus Zapfen werden Zweige, aus Zweigen Holzscheite und irgendwann eine Sitzbank. Sechs solcher Reihen gibt es, von der Schraube bis zum Seilbahnmotor und von der Kakaobohne bis zum Schokobrunnen.

| Am Anfang liegt fast alles unter Schnee | Mit jedem Merge taut das Brett weiter auf |
|:---:|:---:|
| ![Spielbrett zu Beginn, die oberen Reihen sind verschneit](docs/img/brett-anfang.webp) | ![Spielbrett später im Spiel mit Aufgabe und Fahrgast-Auftrag](docs/img/brett-talstation.webp) |

- **Mergen:** Zieh zwei gleiche Items aufeinander. Schnee und Eis daneben tauen dabei auf.
- **Nachschub holen:** Tippe Lore, Hackstock, Herd oder Bergschaf an. Das kostet Energie, die sich von selbst wieder auffüllt.
- **Bauen:** Hast du alles für eine Aufgabe beisammen, wird renoviert und die Geschichte geht weiter.
- **Fahrgäste bedienen:** Postbote Emil, die Bäckerei Krume und viele andere haben Wünsche und zahlen mit Münzen.

## Wer dir unterwegs begegnet

| | |
|:---:|:---:|
| ![Juna im Gespräch vor der verfallenen Talstation](docs/img/dialog-juna.webp) | ![Korbinian mit Schaffnermütze im Gespräch](docs/img/dialog-korbinian.webp) |

- **Juna** repariert Seilbahnen und gibt nicht so schnell auf.
- **Korbinian**, Schaffner außer Dienst, weiß mehr über jene Nacht, als er zugibt.
- **Edda** ist Astronomin und lebt oben am Gipfel, wo angeblich kein Licht mehr brennt.
- **Fips**, das Murmeltier vom Dienst, sagt nur „Pfiet“, findet aber die besten Hinweise.

## Drei Orte bis zum Gipfel

Von der Talstation geht es hinauf zur Zirbenhütte und weiter zur Sternwarte unter dem Polarlicht. Jeder Ort hat seine eigene Musik.

| Zirbenhütte | Sternwarte am Gipfel |
|:---:|:---:|
| ![Zirbenhütte mit Kachelofen, Sofa und Theke, halb renoviert](docs/img/zirbenhuette.webp) | ![Sternwarte bei Nacht unter dem Polarlicht, halb renoviert](docs/img/sternwarte.webp) |

## Eine Sammlung, die mitreist

Alles, was du entdeckst, landet in deiner Sammlung. Sie sieht an jedem Ort anders aus, und vollständige Reihen bringen Edelsteine.

| Fahrkartenheft | Hüttenregal | Sternbilder |
|:---:|:---:|:---:|
| ![Sammlung als Fahrkartenheft](docs/img/sammlung-talstation.webp) | ![Sammlung als Holzregal](docs/img/sammlung-zirbenhuette.webp) | ![Sammlung als Sternbilder am Nachthimmel](docs/img/sammlung-sternwarte.webp) |

## Spiel, wann du magst

- Keine Werbung, kein Echtgeld, kein Konto.
- Keine Tagesaufgaben und keine Erinnerungen. In einer Pause verpasst du nichts.
- Läuft nach dem ersten Laden auch offline.
- Dein Spielstand bleibt auf deinem Gerät. Als Datei nimmst du ihn auf ein anderes mit.

**Als App ablegen:** Öffne [das Spiel](https://hilderonny.github.io/mergegame/) auf dem Tablet oder Handy und wähle im Browsermenü „Zum Startbildschirm hinzufügen“.

---

## Für Neugierige und Entwickler

Alle Bilder sind in Python modelliert und mit Blender gerendert (`art/`), Musik und Geräusche entstehen direkt im Browser. Lokal startest du das Spiel mit `npm start` (Node.js ab Version 22) und öffnest dann http://localhost:8080. Für die Entwicklung mit Claude: `CLAUDE.md`.

Lizenz: [0BSD](LICENSE). Schriften: Bree Serif und Nunito Sans (SIL Open Font License, `app/fonts/OFL.txt`).
