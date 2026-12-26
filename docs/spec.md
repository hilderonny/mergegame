# Spezifikation

_Entsteht im Dialog zwischen Auftraggeber und Claude (`/start-project`). Danach ändert Claude es nur auf ausdrücklichen Wunsch._

Erste Fassung aus Ronnys Auftrag („Merge-Spiel als PWA, richtig gute Grafik, spielt sich wie Merge Mansion“). Alles, was er nicht selbst gesagt hat, ist ein Vorschlag von Claude und als Annahme in `docs/decisions/` notiert.

## Ziel und Nutzer
„Gondel Sieben“ ist ein ruhiges Merge-2-Spiel für das Tablet, zuerst für Ronny selbst. Juna, eine Seilbahnmechanikerin, setzt die verlassene Silberkarbahn instand und findet heraus, warum Gondel Sieben vor vierzig Jahren nie ankam.

Vom Genre übernommen ist nur das Spielprinzip. Name, Schauplatz, Figuren, Geschichte, Item-Ketten, Brett, Aufgaben, Oberfläche, Grafik und Musik sind eigenständig.

## Funktionen
- **Krone**: Items der höchsten Stufe tragen unten links eine kleine Goldkrone, sie lassen sich nicht weiter mergen.
- **Brett** 7 × 8: gleiche Items aufeinanderziehen ergibt die nächste Stufe. Schnee verdeckt Felder, Eis hält Items fest; Merges daneben tauen beides auf.
- **Generatoren** liefern Items für Energie, haben begrenzte Ladungen und eine Pause; zwei gleiche mergen zu einem besseren.
- **Aufgaben**: 24 Renovierungen in drei Orten, jede verändert das Bild sichtbar und erzählt die Geschichte weiter.
- **Fahrgäste** geben laufend Zufallsaufträge für Münzen und Erfahrung, auch nach dem Ende der Geschichte.
- **Wirtschaft**: Energie, Münzen, Edelsteine, Erfahrung und Level, Lager, Kiosk. Neue Ware im Kiosk kommt mit jedem Level, nicht nach Uhrzeit. Das Energiemaximum lässt sich dort in fünf teuren Stufen von 100 auf 200 erhöhen.
- **Komfort**: Einstieg mit Zeigehand, Hinweis auf ein Merge-Paar nach zwei Sekunden Ruhe, Sammlung je Kette, Verkauf mit Rückholen, automatisches Speichern.
- **Sammlung**: alle Items nach Fundstücken, Quellen und Belohnungen gruppiert, Unentdecktes als graue Silhouette. Eine vollständige Reihe gibt einmalig Edelsteine, ohne Frist. Das Aussehen richtet sich nach dem Ort: Fahrkartenheft in der Talstation, Hüttenregal in der Zirbenhütte, Sternbilder in der Sternwarte.
- **Spielstand übertragen**: im Menü als Datei sichern und auf einem anderen Gerät laden, mit Rückfrage vor dem Ersetzen.
- **Klang**: eigene Musik für jeden Ort (Marsch in der Talstation, ruhiges Hüttenlied in der Zirbenhütte, schwebende Klänge in der Sternwarte) und Geräusche, beides abschaltbar.

## Grundsatz: gelegentlich spielen
Das Spiel soll keinen Suchtfaktor haben und keine Dauerbindung aufbauen. Man spielt, wenn man Lust hat, und verpasst in der Pause nichts.

## Abgrenzung (nicht bauen)
- Keine Tages-Streaks oder Tagesgeschenke, keine befristeten Angebote, keine Zufallskisten zum Kaufen, keine Erinnerungen zum Weiterspielen.
- Kein Echtgeld, keine Werbung, kein Konto, kein Server, keine Statistik über Spieler.
- Nichts aus Merge Mansion oder anderen Spielen: keine Namen, Figuren, Texte, Grafiken, Level.

## Technische Vorgaben
- Hauptformat ist das iPad hochkant (3:4). Auf Handys läuft das Spiel mit angepasster Anordnung.
- PWA im Hochformat, installierbar, offline spielbar; Spielstand nur auf dem Gerät.
- Am Rechner wird das Spiel mittig im Hochformat gezeigt.

## Ausbaustufen
Siehe Meilensteine in `docs/status.md`.
