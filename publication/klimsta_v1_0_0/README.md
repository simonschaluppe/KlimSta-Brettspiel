# The Renovation Game · KlimSta 1.0.0

Referenzmodell für den IJSG-Beitrag, kooperative Standardvariante. Stand 23.12.2026. Diese Version bezeichnet die Spielregeln und Eingabedaten. Die Ergebnisse von `paper_draft_v1` gehören zu einer früheren Modellversion.

## Ausführen

Aus dem Repo-Stamm mit Python ab 3.10, getestet mit 3.13.6. Spiel und Tests benötigen nur die Standardbibliothek.

```powershell
python publication/klimsta_v1_0_0/test_game.py -v
python publication/klimsta_v1_0_0/game.py
python publication/klimsta_v1_0_0/audit.py
```

Der zweite Befehl erzeugt ein JSON-Protokoll eines Zufallsspiels mit Seed 42. Der optionale Audit benötigt Git mit dem unten genannten Commit und das historische Excel-Lesemodell (getestet mit pandas 2.3.2 und openpyxl 3.1.5). Er lädt die Quelldateien aus Git, prüft ihre SHA-256-Werte und führt den eingefrorenen Python-Lader in einem temporären Verzeichnis aus. Er vergleicht alle verwendeten Karteneffekte, Bedingungen, Kategorien, Heizsysteme und Wertungstabellen mit der Publikationsfassung. Die Drucksymbole wurden visuell erfasst, der Audit wiederholt keine Bilderkennung.

## Quellen und Versionsentscheidung

Ausgangspunkt ist der lokale Git-Commit `22c02ca3f53b8a4e1beac78d12b115dadcbc57e8`. [sources.json](sources.json) enthält die Prüfsummen der Git-Blobs. Die Referenz ist das im Repo verfügbare [Druckpaket](../../website/assets/downloads/druckpaket-komplett.zip) mit [Regelheft 1.0](../../website/assets/downloads/regelheft.pdf), [Karten](../../website/assets/downloads/karten-a4-duplex-1mm.pdf) und [Wertungsbogen](../../website/assets/downloads/wertungsbogen-a3.pdf). Eine tatsächlich ausgelieferte Druckauflage wurde nicht unabhängig bestätigt.

- Die Karten-PDFs im ZIP, im Einzel-Download und in der lokalen Datei `Versionen/10-26/KlimSta_Karten_A4_Duplex_Lange_Kante_1mm.pdf` sind als Dateien nicht durchweg bytegleich. Die Bilddaten der Vorderseiten stimmen überein (SHA-256 über die aneinandergehängten pypdf-Bilddaten der ungeraden Seiten in Objektfolge `7c297be276f3ed83cd2d80fcecdccbceb12a257d82ef02dc71aac595d898d862`). Die Einzel-PDF erzeugte beim Lesen eine PDF-Strukturwarnung. Alle sieben Vorderseiten ließen sich rendern.
- Basis für IDs und Werte ist die versionierte `Versionen/brettspiel-sept-final/game_data.xlsx`. Für die aktiven Karten stimmten die geprüften Spielfelder und die fünf Board-Blätter der lokal geänderten Arbeitsmappe mit dem Git-Stand überein. Die separat verschickte Tabelle enthält keine vollständigen Board-Blätter. In der früheren Paper-Version verweisen die Ausschlüsse der Ladeinfrastruktur auf veraltete Namen.
- Bei Abweichungen gelten gedruckte Symbole und Bedingungen vor Excel-Feldern und Freitext. Die alten Dateien bleiben unverändert. Spätere Änderungen an Regeln, Karten oder Tabellen erfordern eine neue Versionsnummer. Bei Auswertungen zusätzlich Git-Commit, Python-Version, Strategie, Seeds und Passwahrscheinlichkeit festhalten.

## Abgleich

| Stelle | Historische Eingabe oder Modell | Publikationsfassung |
|---|---|---|
| Ambitionierte Sanierung, Karte S. 1 Feld 1 | Kosten 2 | 3, auch im Tauschbeispiel S. 9 |
| Lift-Einbau, S. 5 Feld 9 | Kosten 2 | 1 |
| Bidirektionales Laden, S. 7 Feld 9 | Maschinenlesbar nur E-Car-Port | E-Car-Port oder private Ladestationen |
| Flexibles Speichermanagement, S. 9 Feld 3 | Zusatztext in Excel erwähnt Batterie | Keine gedruckte Einbauvoraussetzung. Speicherwirkung unabhängig von PV gemäß Regelheft S. 12 |
| Startbudget | Python 4 | 3 |
| Angebot | Neue Stichprobe je Entscheidung | 4 × 12 aus einem gemischten Stapel ohne Zurücklegen. Acht Karten bleiben ungenutzt |
| Einzelplätze | Belegt sperrt weitere Maßnahmen | Voller Kaufpreis, nur Differenz der laufenden Effekte, alte Sofortemissionen bleiben erhalten |
| Marker | Manche Überschreitungen verhindern Einbau | Auf Skalenende begrenzen, auch beim Tausch |
| Netzbezug | Negativer Rohwert im Ergebnis möglich | Bezug mindestens 0, Rohbilanz und Überschuss separat |
| Betriebsleiste | BauEmissionen bzw. embodied_vp | Wiederkehrende betriebliche Emissionen. SofortCO2 zählt einmal in der Einbaurunde |

Die Tabellenwerte des Wertungsbogens wurden mit den vom Python-Lader gerundeten Excel-Werten abgeglichen. Leere Wertungsfelder zählen als null. Die Speicherbegrenzung verwendet die kleinere **Markerstufe** von PV und Speicher vor dem Tabellenzugriff. Voraussetzungen werden beim Einbau geprüft (S. 8). Spätere Wechsel entfernen keine anderen Karten automatisch. Eine Ersatzkarte darf auch schwächer sein, da keine allgemeine Rangordnung gegeben ist.

## Daten und Simulation

[cards.csv](cards.csv) enthält 56 Einzelkarten in Druckreihenfolge. Seite und Position sind einsbasiert, von links oben zeilenweise gelesen. Die Excel-Zeile bezieht sich auf „Massnahmenkarten Spielwerte“. Namen und IDs folgen der Arbeitsmappe, die Schreibweise auf Karten kann abweichen. Ein Stern markiert Mehrfachplätze. `requires_any` enthält alternative IDs, `excludes` unverträgliche IDs. `ws` und `min_ws` beschreiben Wärmeschutz und Mindeststufe. `instant` sind CO₂-Punkte, `operating` sind Markerschritte. Die Betriebsleiste startet bei Index 9 mit 0 Punkten. [board.json](board.json) enthält alle Skalen. Reihenfolge der Heizsysteme ist Gas, Biomasse, Fernwärme, grünes Gas, Wärmepumpe. Effizienzstufen 1 bis 5 entsprechen Tabellenzeilen 0 bis 4.

`Game(deal(seed))` erzeugt vier feste Auslagen. `choices()`, `play(id)` und `end_round()` erlauben kontrollierte Experimente. `simulate(seed, choose, pass_probability)` trennt Stapel, Passen und Auswahl durch eigene Zufallsgeneratoren. Die Standardwahrscheinlichkeit 0,05 ist eine Modellannahme. Ein Pass beendet die Runde. Die Callback-Funktion erhält legale IDs, Spiel und Auswahlgenerator und liefert eine ID oder None. Für Strategieexperimente darf sie nur den aktuellen und bisherigen Spielstand nutzen. Die historischen Heuristiken wurden nicht übernommen oder neu kalibriert.

Das Protokoll erfasst Angebot, Einbaureihenfolge und Bilanz pro Runde. `completed` verlangt vier Wertungen und ein nichtnegatives Endbudget. Nur abgeschlossene Spiele mit anderen abgeschlossenen Spielen hinsichtlich Gesamt-CO₂ vergleichen und Abschlussquoten immer mitberichten.

## Prüfpunkte

Das Regelheft (S. 13–17) liefert in Runde 1 einen Netzbezug von 9, 177 Punkte und Budget 4. In Runde 2 ergeben sich WP-Strom 10, Netzbezug 19, 19 zusätzliche Punkte und Budget 6. Die Tests verlangen insgesamt 196 Punkte. Weitere Tests decken Tausch, Voraussetzungen, Abschneiden an Skalenenden, Speicher, Überschuss, Stapel, Passen, Insolvenz und Reproduzierbarkeit ab. Diese Prüfung belegt die Umsetzung der Spielregeln. Physikalische Validierung und Lernerfolg sind separate Forschungsfragen.
