# Spezifikation

_Entsteht im Dialog zwischen Auftraggeber und Claude (`/start-project`). Danach ändert Claude es nur auf ausdrücklichen Wunsch._

Erste Fassung aus Ronnys Auftrag („Merge-Spiel als PWA, richtig gute Grafik, spielt sich wie Merge Mansion“). Alles, was er nicht selbst gesagt hat, ist ein Vorschlag von Claude und als Annahme in `docs/decisions/` notiert.

## Ziel und Nutzer
„Gondel Sieben“ ist ein ruhiges Merge-2-Spiel für das Handy, zuerst für Ronny selbst. Juna, eine Seilbahnmechanikerin, setzt die verlassene Silberkarbahn instand und findet heraus, warum Gondel Sieben vor vierzig Jahren nie ankam.

Vom Genre übernommen ist nur das Spielprinzip. Name, Schauplatz, Figuren, Geschichte, Item-Ketten, Brett, Aufgaben, Oberfläche, Grafik und Musik sind eigenständig.

## Funktionen
- **Brett** 7 × 8: gleiche Items aufeinanderziehen ergibt die nächste Stufe. Schnee verdeckt Felder, Eis hält Items fest; Merges daneben tauen beides auf.
- **Generatoren** liefern Items für Energie, haben begrenzte Ladungen und eine Pause; zwei gleiche mergen zu einem besseren.
- **Aufgaben**: 24 Renovierungen in drei Orten, jede verändert das Bild sichtbar und erzählt die Geschichte weiter.
- **Fahrgäste** geben laufend Zufallsaufträge für Münzen und Erfahrung, auch nach dem Ende der Geschichte.
- **Wirtschaft**: Energie, Münzen, Edelsteine, Erfahrung und Level, Lager, Kiosk, Schneekugeln, Tagespost.
- **Komfort**: Einstieg mit Zeigehand, Hinweise, Sammlung je Kette, Verkauf mit Rückholen, automatisches Speichern.
- **Klang**: eigene Musik und Geräusche, beides abschaltbar.

## Abgrenzung (nicht bauen)
- Kein Echtgeld, keine Werbung, kein Konto, kein Server, keine Statistik über Spieler.
- Nichts aus Merge Mansion oder anderen Spielen: keine Namen, Figuren, Texte, Grafiken, Level.

## Technische Vorgaben
- PWA im Hochformat, installierbar, offline spielbar; Spielstand nur auf dem Gerät.
- Am Rechner wird das Spiel mittig im Hochformat gezeigt.

## Ausbaustufen
Siehe Meilensteine in `docs/status.md`.
