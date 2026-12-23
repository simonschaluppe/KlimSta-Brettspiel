# KlimSta 1.1.0 · Kooperatives Hauptspiel und zwei Vergleichsmodi

**Regelquelle** ist die [November-Anleitung](../../print/261121-FHTW-Brettspiel-Anleitung.pdf), besonders Kapitel 9 auf Druckseite 20. Das Impressum bezeichnet das Heft weiterhin als Regelheft 1.0. Die Modellnummer gilt für die Simulation. Der Dateihash in [sources.json](sources.json) identifiziert die verbindliche Ausgabe. Website, ZIP und frühere Anleitung sind historische Quellen für Material und Versionsvergleich.

[56 Karten](cards.csv) und [Wertungstabellen](board.json) sind aus [v1.0.0](../klimsta_v1_0_0/README.md) übernommen. Dort sind Excel-Zuordnung und Druckabweichungen dokumentiert. Bei den widersprüchlichen Illustrationen in der neuen Anleitung gelten die Kartenwerte und Beispielrechnungen. Auf S. 11 gilt +30 für die konventionelle ambitionierte Sanierung und −10 für die abgebildete ökologische Variante. Auf S. 18 gibt die dezentrale Luft-WP Effizienz +1. Wärmeschutz 3 stammt aus der Dämmung.

## Reproduktion

Im Ordner `publication/klimsta_v1_1_0` ausführen. Für die exakte Reproduktion einschließlich Manifest Python 3.13.6 verwenden. Spiel und Pilot verwenden nur die Standardbibliothek. Der optionale Audit braucht das Git-Repo mit Basiskommit sowie pandas 2.3.2 und openpyxl 3.1.5 für den historischen Lader.

```powershell
python -B -m unittest -v
python -B audit.py
python -B pilot.py
python -B pilot.py --out mein_neuer_lauf
```

Der dritte Befehl simuliert alles neu und vergleicht die Dateien mit dem gespeicherten Stand. Der vierte schreibt in einen neuen Ordner. Der Audit prüft die November-PDF lokal und acht historische Quelldateien aus Git einschließlich Druckmaterial, Excel und Python. Die alte Website-Anleitung ist keine normative Quelle. Manifest-Prüfsummen für Textdateien beruhen auf UTF-8 und LF.

## Spielablauf und Annahmen

[game.py](game.py) implementiert Kauf, Tausch, Marker und Wertung für alle Modi. Ein Kauf muss finanzierbar sein. Nullkostenkarten sind bei Budget null erlaubt. Bei einem Tausch wirkt die Differenz der laufenden Effekte innerhalb der Skalen. Einbauemissionen fallen jedes Mal an. Bedingungen gelten beim Einbau. Wir erlauben auch einen Tausch mit schwächerem Einzelwert, da es keine vollständige Rangordnung gibt. Nach jeder Wertung beendet negatives Budget das Spiel, auch nach Runde vier.

[modes.py](modes.py) trennt die Kartenangebote von der Wertung.

- **Kooperativ (primär)**. Ein gemischter Stapel, je zwölf neue Karten für vier Runden. Keine Nachziehung. Die acht übrigen Karten bleiben ungesehen. Gleicher Seed ergibt für alle Strategien dieselben vier Auslagen, auch bei vorzeitigem Ende.
- **Kreativ**. Alle Karten sind sichtbar. Nicht gewählte Karten bleiben verfügbar. Jede physische Karte kann nur einmal installiert werden, auch nach Ersatz.
- **Experte**. Pro Zug Stapel wählen, bis zu drei Karten aufdecken, höchstens eine installieren, alle anderen entfernen. Als ergänzende Annahmen gelten wiederholte Stapelwahl auch innerhalb einer Runde, Reststapel mit ein oder zwei Karten, kein Zurückmischen und freiwilliger Verzicht auf alle angebotenen Karten. Ein leerer oder abgelehnter Zug beendet die Runde nicht automatisch. Der Vorrat begrenzt die Zugzahl. Die Modellspieler kennen das ursprüngliche Inventar und alle aufgedeckten Karten, aber keine verdeckte Reihenfolge.

Ein Pass beendet die Renovierungsphase vor der nächsten Auswahl, im Expertenmodus vor der Stapelwahl. Die Passwahrscheinlichkeit ist eine Simulationsannahme. Zufallsströme für Auslage, Stapelwahl, Kartenwahl und Pass sind getrennt. Die Passfolge läuft über das ganze Spiel. Verschiedene Anzahlen an Zügen können deshalb zu unterschiedlichen Passzeitpunkten führen.

## Pilotstrategien

[strategies.py](strategies.py) definiert fünf einfache Entscheidungsregeln. Es sind neue Vergleichsregeln, keine Replikation der alten Notebook-Heuristiken. Das Modell bildet eine Gruppenentscheidung ab. Es simuliert keine Verhandlungen.

| Kürzel | Entscheidung |
|---|---|
| random | Gleichverteilt unter legalen Karten |
| decarbonizer | Größte Differenz der CO₂-Punkte bis Spielende bei ansonsten unverändertem Zustand, einschließlich einmaliger Installation und rundenabhängiger Stromwertung |
| insulator | Größter Zuwachs an Wärmeschutz |
| electrician | Größte aktuelle Reduktion des Netzbezugs |
| people_pleaser | Größter Zuwachs an Zufriedenheit |
| budget_check | Ergänzender Test nach Sichtung des Piloten. Wie decarbonizer, aber nur Käufe zulassen, nach denen sofortiges Werten finanzierbar wäre |

Gerichtete Strategien kaufen nur bei positivem Zielbeitrag. Bei Gleichstand wählen sie zuerst geringere Kosten, danach zufällig. Damit können sich Kaufzahlen systematisch unterscheiden. Im Expertenmodus zählt der mittlere positive Zielbeitrag je verbliebener Stapelkarte, inklusive null für unspielbare Karten und negative Beiträge. Random wählt gleichverteilt unter Stapeln mit mindestens einer legalen Karte im Restbestand. Ohne geeigneten Stapel endet die Phase.

## Ein Spiel nachvollziehen

```python
from game import simulate
game = simulate(1100000, strategy="decarbonizer", pass_probability=0.05, mode="cooperative")
for r in game.rounds:
    print(r["played"], r["emissions"], r["budget"], r["vp"])
```

[Auswertung des Piloten](PILOT.md) · [Aggregierte Kennzahlen](results/summary.csv) · [Einzelspiele](results/games.csv) · [Laufmanifest](results/manifest.json)
