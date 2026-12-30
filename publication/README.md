# IJSG • The Renovation Game

**Stand 30. Dezember 2026.** [Aktuelles Manuskript (PDF)](study_1/Renovation_Game_IJSG_National.pdf) · [Word](study_1/Renovation_Game_IJSG_National.docx) · [Textquelle](study_1/manuscript.md) · [Protokoll](study_1/protocol.md) · [Supplement und Reproduktion](study_1/README.md) · [Tabelle S1](study_1/Table_S1.csv) · [Hauptergebnisse](study_1/results/summary.csv) · [Gepaarte Vergleiche](study_1/results/paired.csv)

## When should a player wait for insulation? · follow-up

[Notebook 11](study_1/11_heat_pump_decisions.ipynb) · [Methods and replay](study_1/europe_v3/README.md) · [Controlled offers](study_1/europe_v3/figures/03_offers.png) · [Worked German example](study_1/europe_v3/figures/05_example.png) · [Policy results](study_1/europe_v3/results/pooled.csv)

Requiring a dedicated insulation card before a pump costs 50.06 CO₂ points on average across the 50 original settings and 48.73 on fresh deals. The rule helps in Czechia and Poland on both grid paths and in Germany on the slow path. Enforcing the prerequisite in the opening round alone costs 40.88 points on the original deals. Among affected openings, bringing another pump and insulation forward from round 3 to round 2 reduces the average disadvantage by 20.39 points. These conditional results use a different denominator from the ordinary full-game comparison.

The separate English study preserves the manuscript and all prior analyses. The controlled example exchanges a pump with a window card and is suitable for discussing future availability with players. No human learning effect was measured. From `publication/study_1`, run `python -B europe_v3/check.py` for the offline checks. The complete simulation reproduced all six output tables, matched 150 prior digests and passed 1,592 independent Python replays. The 17 baseline tests passed.

## Heating decisions across 25 EU countries · exploratory analysis

[Notebook 10](study_1/10_european_transferability.ipynb) · [Design, data and reproduction](study_1/europe_v2/README.md) · [Map](study_1/europe_v2/figures/05_map.png) · [Purchase order](study_1/europe_v2/figures/03_order.png) · [Strategies](study_1/europe_v2/figures/06_strategies.png) · [Score components](study_1/europe_v2/figures/08_components.png) · [Previous EU-27 notebook](https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/704f958be0e4f3f646cc2c3b986ff2ca14c30dd3/publication/study_1/10_european_transferability.ipynb)

The English notebook reports four-round CO₂ scores, with funding failures separate. The main heating comparison omits Malta and Cyprus using the degree-day screen. A stricter sensitivity check retains 21 countries. COP levels remain constant across countries. The grid, heat demand and PV experiments now lead into a comparison of four planning rules. The six previous policies remain diagnostic controls.

Card pairs averages 148.87 points against 154.03 for Horizon. The 5.16-point saving replicates at 5.15 points on separate deals. Insulate first improves on Horizon in five of 50 country–path settings. The controlled two-card comparison and the open-deck policies answer different questions. Cooling and player validation remain open. No manuscript changes were made.

**Verification.** From `publication/study_1`, run `python -B europe_v2/simulate.py`, `python -B europe_v2/check.py` and `python -B europe_v2/figures.py`. The two simulations reproduced all six aggregate tables byte for byte. The replay matched 1,800 earlier result digests. The notebook, eight figures and the 17 baseline tests were checked.

## Aktuelle Fassung · Deutschland und die Spielziele

[Abbildung 8](study_1/figures/fig8.pdf) · [Notebook 09](study_1/09_grid_sensitivity.ipynb) · [Supplement S1–S10](study_1/Renovation_Game_National_Supplement.pdf) · [Versuchsplan](study_1/grid_v2/design.md) · [Reproduktion](study_1/README.md#national-grids-and-targets) · [Spielziele](study_1/grid_v2/results/targets.csv) · [Alle Vergleiche](study_1/grid_v2/results/performance.csv)

Das englische Manuskript *What Does The Renovation Game Reward? A Computational Playtest* bleibt bei 16 Seiten. Der zusätzliche deutsche Startwert von 373,68 g CO₂e/kWh liegt zwischen Österreich und Polen. Grundlage sind die mittleren Emissionen für Stromerzeugung und Nettoimporte von 2023 aus Tabelle 5 der EU-Kommission. Alle weiteren Runden sind angenommene Verläufe. Die Faktoren enthalten Vorketten, die direkten Heizfaktoren im Spiel haben eine andere Bilanzgrenze.

Die neue Abbildung 8 zeigt für dieselbe dezentrale Luftwärmepumpe und die konventionelle Passivhaussanierung (+5) einen Wechsel bei Käufen in Runde 2 und 3. Bei schnellem Rückgang ab dem deutschen Startwert gewinnt die frühere Pumpe um 15 Punkte, bei langsamem die frühere Dämmung um 34. Das Ergebnis gilt für diese Karten. Über alle 85 bezahlbaren Paare liegt die Pumpe in 66 bzw. 48 Fällen vorne. Mit der einheitlichen Wärmebedarfsformel sind es 60 bzw. 38.

Die optionalen [A4-Streifen mit Anleitung](../print/Stromnetz/Stromnetz_A4.pdf) und [A3-Streifen](../print/Stromnetz/Stromnetz_A3.pdf) ersetzen nur die Stromemissionspunkte des A3-Wertungsbogens. Die Wahlziele nähern die Erfolgsquote der Zufallsstrategie an. S10 zeigt die Grenzen anhand von 10.000 neuen Austeilungen. Gruppenvergleiche sollten innerhalb desselben Strompfads bleiben. Für die Hauptauswertung zählt weiter die ursprüngliche Grenze von unter 300.

**Prüfung und Übergabe.** grid_v2 ergänzt 200.000 Starts, insgesamt 816.000 einschließlich mehrfach genutzter Austeilungen. Frühere Simulationsergebnisse und Modell 1.1.0 bleiben unverändert. Alle 17 Modelltests, Pilot, Quellenabgleich, die erneute Simulation, 2.310 beidseitig mögliche Reihenfolgevergleiche, 168 Auswertungen und alle acht Codezellen in Notebook 09 bestanden die Prüfungen. Die PDF-Seiten wurden visuell geprüft. Pro Druckformat wurden 864 Tabellenwerte und sechs Ziele aus dem PDF zurückgelesen. Ein tatsächlicher Testdruck steht aus.

**Offen.** Die Validierung mit Spielenden bleibt zurückgestellt. Vor einer Übernahme ins Grundspiel sind die Bilanzgrenzen und die Wahlziele zu prüfen. Autorenangaben, Abbildungsrechte und formale Einreichung bleiben offen. Die Sichtbarkeit des Repositorys und die Website wurden nicht geändert.

## Vorige Fassung · Stromnetz und Kaufreihenfolge

[Vorige PDF](study_1/Renovation_Game_IJSG_Grid.pdf) · [Vorige Word-Datei](study_1/Renovation_Game_IJSG_Grid.docx)

*What Does The Renovation Game Reward? A Computational Playtest* liegt zur Autorenprüfung vor. Die 16 Seiten verknüpfen die Literatur zu Lernzielen, automatisierten Spieltests und Lernerfolg mit drei konkreten Entscheidungen. Abbildung 6 erklärt die beabsichtigte Kostenfalle von grünem Gas. Tabelle 4 leitet aus den Tests mögliche Änderungen ab. Kartenhäufigkeiten, Spielmodi und Aufpreise stehen im [Supplement S1–S9](study_1/Renovation_Game_Supplement.pdf). Abbildung 1 enthält den kommentierten Wertungsbogen.

[Früheres Notebook 09](https://github.com/simonschaluppe/KlimSta-Brettspiel/blob/0581664/publication/study_1/09_grid_sensitivity.ipynb) · [Frühere Abbildung 8](study_1/Renovation_Game_IJSG_Grid.pdf#page=12) · [A4-Beiblatt](study_1/grid_v1/Grid_Scenarios.pdf) · [Annahmen und Datenquelle](study_1/grid_v1/design.md) · [Vergleiche bei festen Karten](study_1/grid_v1/results/orders.csv) · [Alle Karten](study_1/grid_v1/results/full_summary.csv) · [Reproduktion](study_1/README.md#electricity-system)

Die vier Strompfade kombinieren die EU-Werte für Österreich und Polen aus 2023 mit zwei angenommenen Abnahmen. Die Emissionspunkte ändern sich, der Strompreis bleibt gleich. Das gedruckte Spiel mit 100, 50, 30 und 15 g CO₂e/kWh bleibt als eigene Referenz erhalten. Die Werte für Folgeperioden sind Szenarien. Die Länderwerte enthalten auch Vorketten, die vereinfachten direkten Heizfaktoren haben eine andere Bilanzgrenze.

Abbildung 8 hält Wärmepumpe und Dämmung (+5) konstant. Bei Wärmeschutz null gewinnt die frühere Pumpe auf dem Originalbrett in allen 85 finanzierbaren Paaren. Bei hohem Startwert und langsamer Abnahme gewinnt sie in sechs. Die volle Strategie mit Budgetprüfung unterschreitet dort 300 Punkte in 6,10 % der Starts bei 91,69 % zahlungsfähigen Abschlüssen. Bei wechselnden Angeboten beruhen die 19,89 Prozentpunkte Differenz auf dem Originalbrett ausschließlich auf Partien mit unterschiedlichen gekauften Karten.

Der eigenständige Versuch grid_v1 ergänzt 80.000 Starts auf denselben 10.000 Austeilungen. Insgesamt sind es 616.000 Starts. Die 30.000 Neubewertungen, 20.000 Kontrollwiederholungen und konstruierten Kartenvergleiche zählen nicht zusätzlich. Die ursprüngliche Studie und das eingefrorene Modell 1.1.0 bleiben unverändert.

**Prüfung und Übergabe.** Alle 17 Modelltests, der Pilot mit 3.700 Starts, die Quellenprüfung und die Wärmepumpenchecks bestanden. Der neue Versuch reproduzierte alle sieben Ergebnisdateien bytegleich. Die sieben Codezellen von Notebook 08 und sechs von Notebook 09 liefen in IPython. Word, Manuskript-PDF, Supplement und Beiblatt wurden erzeugt und die PDF-Seiten visuell geprüft. Die Befehle stehen im [Reproduktionsabschnitt](study_1/README.md#electricity-system).

**Offen.** Die Validierung mit Spielenden ist zurückgestellt. Vor einer Übernahme der neuen Tabellen ins Spiel sollte das Team das Ziel je Netzpfad und die Bilanzgrenzen prüfen. Autorenangaben, Abbildungsrechte, Veröffentlichungsform und die formalen Einreichungsschritte bleiben ungeklärt. Keine Änderung der Sichtbarkeit des Repositorys und keine Journaleinreichung.

## Frühere Fassung · Wärmepumpe oder Dämmung zuerst?

[Vorige PDF](study_1/Renovation_Game_IJSG_Heat_Pump.pdf) · [Vorige Word-Datei](study_1/Renovation_Game_IJSG_Heat_Pump.docx)

[Abb. 1 mit Wertungsbogen](study_1/figures/fig1.pdf) zeigt den Gebäudeplan, die Standardsanierung und vier Ablesestellen auf dem Wertungsbogen. Das Beispiel mit Gasheizung ergibt in Runde eins 180 Punkte und fünf verbleibende Budgeteinheiten. Die gekürzten Erläuterungen in Abschnitt 2.1 und 2.2 halten den Umfang bei 18 Seiten. Die Regeln und Simulationen blieben unverändert.

Der neue Druckauszug liegt in study_1/print_assets/scoring.png. Aus study_1 erzeugen `sh print_assets.sh` und `python -B -c "from figures import first; first()"` die Druckauszüge und Abbildung 1. Anschließend die [Manuskriptfassung erzeugen](study_1/README.md#heat-pump-timing). Die drei Druckauszüge ließen sich bytegleich reproduzieren. Modelltests, Pilot, Quellenabgleich und die Wärmepumpenprüfung bestanden. Alle umbrochenen Seiten wurden nach dem PDF-Export geprüft. Die noch offene Abbildungsfreigabe muss auch den Wertungsbogen einschließen.

[Notebook 08](study_1/08_heat_pump_timing.ipynb) · [damalige Abb. 8](study_1/Renovation_Game_IJSG_Heat_Pump.pdf) · [Versuchsplan](study_1/heat_pump_v1/design.md) · [Kontrollierte Vergleiche](study_1/heat_pump_v1/results/order_summary.csv) · [Strategien](study_1/heat_pump_v1/results/summary.csv) · [Reproduktion](study_1/README.md#heat-pump-timing)

Der neue Abschnitt 2.6 beschreibt den Versuch, Abschnitt 3.7 die Ergebnisse. Im Ausgangsgebäude erzielt der frühere Wärmepumpeneinbau in allen 85 beidseitig finanzierbaren Vergleichen 55–130 Punkte weniger, trotz höheren Strombezugs. Bei anfänglichem Wärmeschutz 4 und einer Dämmung um fünf Stufen kann sich die Reihenfolge umkehren. Die Abbildung zeigt, bei welcher Netzintensität beide Reihenfolgen gleichauf liegen. Die Frage zur Wärmepumpe in Tabelle 4 soll zeigen, ob die Spielenden diesen Zusammenhang erklären können.

Der gesonderte Versuch heat_pump_v1 ergänzt 30.000 Spiele mit drei Kaufregeln sowie 20.000 Spiele mit hypothetischem Aufpreis vor Dämmung. Die 536.000 Starts insgesamt nutzen zum Teil dieselben Kartenstapel. Die zusätzlich konstruierten Reihenfolgen sind darin nicht enthalten. Die Preissensitivität ist keine Änderung des gedruckten Spiels. Der ursprüngliche Versuchsplan, die bisherigen Ergebnisse und die Modellversion 1.1.0 bleiben unverändert.

Für die Übergabe aus study_1 die [Befehle zur Reproduktion](study_1/README.md#heat-pump-timing) verwenden. Die neue Fassung entsteht aus manuscript.md, build.py, figures.py und den Ergebnissen in heat_pump_v1/results. Offene Punkte bleiben die fachliche Bewertung von Vorlauftemperatur, Dimensionierung und Kosten sowie die Frage, wie Spielende die Reihenfolge begründen. Veröffentlichungsfragen bleiben zurückgestellt.

**Prüfung.** Alle 17 Modelltests, der Pilotlauf mit 3.700 Spielen und der Quellenvergleich bestanden. Eine saubere Kopie der vorgemerkten Dateien reproduzierte alle neun Ergebnisdateien des neuen Versuchs nach Dekompression bytegleich, ebenso die PNG-Datei von Abbildung 8. Alle sieben Codezellen des Notebooks liefen in IPython. Für die direkte Ansicht sind die Tabellen und Grafiken eingebettet. Alle 18 Seiten der neuen Fassung wurden nach dem PDF-Export visuell geprüft.

## Frühere Fassung · Lernziele und Kontextvergleich

[Vorige PDF](study_1/Renovation_Game_IJSG_Context.pdf) · [Vorige Word-Datei](study_1/Renovation_Game_IJSG_Context.docx)

[Abb. 2](study_1/figures/fig2.pdf) · [Abb. 7](study_1/figures/fig7.pdf) · [Kontext-Notebook](study_1/07_context_sensitivity.ipynb) · [Versuchsplan](study_1/context_v1/design.md) · [Ergebnisse](study_1/context_v1/results/summary.csv) · [Aufgaben und Lösungsschlüssel](study_1/context_v1/Renovation_Game_Player_Exercise.pdf)

Das teure grüne Gas ist eine bewusste didaktische Entscheidung. Kaufpreis, laufende Belastung und direkte Emissionspunkte sollen getrennt beurteilt werden. Die Karte und alle zugehörigen Tabellen bleiben unverändert. Lernziele und mögliche Beobachtungen stehen in Tabelle 4. Für den Lernerfolg liegen keine Daten vor.

Die 246.000 bisherigen Spiele bleiben unverändert. Der separate Versuch context_v1 ergänzt 240.000 Starts auf denselben 10.000 kooperativen Stapeln bei p = 0,05. Die 60.000 Referenzspiele werden nur einmal gezählt. Variiert werden jeweils einzeln der anfängliche Wärmeschutz, die Netzintensität, die laufenden Kosten des fossilen Ausgangskessels und das Startbudget. Die Werte sind explorative Annahmen.

Aus study_1 die [Reproduktionsschritte](study_1/README.md#context-experiment) verwenden. Der zweite Lauf reproduzierte Panel und Manifest bytegleich. Die vier Codezellen des Kontext-Notebooks wurden in IPython ausgeführt. Alle 16 Manuskriptseiten und beide Übungsseiten wurden visuell geprüft. Technische Freigabe und Angaben vor Einreichung bleiben offen.

## Grafische Überarbeitung · vorige Fassung

[Vorige PDF](study_1/Renovation_Game_IJSG_Visual.pdf) · [Vorige Word-Datei](study_1/Renovation_Game_IJSG_Visual.docx)

[Redaktionelle Prüfung](study_1/review.md) · [Analyse-Notebook](study_1/06_visual_analysis.ipynb) · [Zusatzabbildungen S1–S6](study_1/Renovation_Game_Visual_Supplement.pdf) · [Vorige Fassung](study_1/Renovation_Game_IJSG.docx)

Sechs Abbildungen im Artikel verbinden Spielmaterial, physikalische Grenzen, Reihenfolge, Punktestreuung, Zahlungsfähigkeit und Kartenwahl. Das Supplement zeigt zusätzlich alle 56 Karten und die Abhängigkeit der Rangfolge vom Grenzwert. Dafür wurden die 60.000 kooperativen Hauptspiele mit unveränderten Entscheidungen erneut protokolliert. Die nachträgliche Auswertung verwendet keine historischen Notebook-Ergebnisse. Vor der Weitergabe insbesondere die Abbildungsrechte für Plan und Karte in Abb. 1 klären.

## Ergebnisse und Modellentscheidungen

- Kooperative Hauptstudie mit 10.000 gemeinsamen Kartenauslagen je Bedingung, insgesamt 246.000 Starts einschließlich Sensitivitäten und Nebenmodi. Modellstand 1.1.0 aus e4aece7. Die zusätzliche Kaufgrenze ist eine Versuchsbedingung in study_1/run.py.
- Bei p = 0,05 erreichen mit Budgetprüfung 9.761 statt 3.328 von 10.000 Spielen solvent weniger als 300 Punkte. Auf 3.345 von 3.366 gemeinsam abgeschlossenen Stapeln sind die Punkte gleich. Die [zwei verlorenen Fälle](study_1/results/exceptions.csv) zeigen die Grenze der Einzelprüfung bei Kartenkombinationen.
- WP-Tabelle mit 180 statt 200 kWh/m²a Ausgangsbedarf. PV- und Speichergutschrift kann die Erzeugung überschreiten. Die [Diagnose](study_1/results/diagnostic.csv) ändert nur die Wertung bei unverändertem Spielverlauf. Eine geänderte Edition benötigt eine eigene Version und erneute Simulation. Keine Aussage über Lernerfolg oder reale CO₂-Entnahme.

## Vor einer Einreichung

1. Autorenschaft und Reihenfolge bestätigen. Im Entwurf stehen Simon Schneider und Thomas Verweyen sowie ein ungültiger Platzhalter. Die Revision nennt die beiden belegten Namen. Affiliationen, Kontakt der korrespondierenden Person und individuelle Beiträge sind noch zu bestätigen. Das Impressum belegt die Rollen beim Spiel, nicht automatisch beim Artikel.
2. Förderung von KlimSta durch Stadt Wien, MA 23, gegen die vorgeschriebene Formulierung prüfen. Angaben zu Interessenkonflikten, Rechten an Vorlage, Karten und Daten sowie Umfang der KI-Offenlegung von allen Beteiligten bestätigen lassen. Die Revision enthält die dokumentierte Projektförderung und eine Angabe zur KI-Nutzung. Es wurde keine Erklärung über fehlende Interessenkonflikte vorweggenommen.
3. [Aktuelle Einreichungsseite](https://journal.seriousgamessociety.org/index.php/IJSG/about/submissions) auf Anonymisierung, Dateiformate und aktuelle Vorgaben prüfen. Sie war nicht vollständig abrufbar. Grundlage waren die [publizierten Hinweise](https://journal.seriousgamessociety.org/index.php/IJSG/announcement/view/4) und die hinterlegte Vorlage. Das Dokument mit Namen und öffentlichen Quelllinks ist nicht anonymisiert. Die technische Zuordnung von Netto- und Bruttofläche sowie die Interpretation der Gutschriften fachlich freigeben.
4. Archivierung des Supplements und Freigabe zur Einreichung gesondert entscheiden. Originaldateien und historische Daten nicht mit den Hauptläufen mischen.

## Prüfung und Übergabe

Der vollständige Pilotabgleich mit CPython 3.13.6 und den Abhängigkeiten aus requirements-audit.txt lief erfolgreich. 17 Tests, 3.700 reproduzierte Pilotspiele und der Quellenvergleich mit acht historischen Hashes und November-Anleitung bestanden. Ein sauberer Checkout reproduzierte die 246.000 Hauptspiele und alle zugehörigen Tabellen bytegleich. Die nachträglichen Einzelprotokolle wurden separat erneut erzeugt und mit compare.py geprüft. Alle 14 Manuskriptseiten und sechs Seiten der Zusatzabbildungen wurden visuell geprüft. Die acht Dateien in visual_data ließen sich bytegleich reproduzieren. Alle sieben Codezellen des Notebooks wurden der Reihe nach in IPython ausgeführt. Der lokale Jupyter-Kernel konnte hier keine Socket-Verbindung herstellen.

Im Repo-Stamm zuerst `python publication/verify.py --replay --audit` ausführen. Für Hauptlauf, Diagnosen, Auswertung und Dateivergleich die [Befehle im Supplement](study_1/README.md) verwenden. In study_1 erzeugen `python -B trace_play.py` und `python -B visual_analysis.py` die zusätzlichen Tabellen. Anschließend erzeugen `python figures.py`, `python visual_supplement.py` und `python build.py` die Abbildungen, das Supplement und die DOCX. Die Zwischenausgaben von LibreOffice und erneute Laufverzeichnisse gehören nicht in Git.

---

## Archivierter Übergabestand vom 23. Dezember 2026

Die folgende Checkliste dokumentiert den damaligen Stand. Für die aktuelle Fassung gilt der Abschnitt darüber.

**Stand nach dem Piloten, 23. Dezember 2026.** Das Manuskript beschreibt ältere Simulationen. Modell 1.1.0 und Pilot sind reproduziert. Hauptstudie, neue Tabellen und finale Manuskriptfassung sind offen. Die **kooperative Variante ist die Hauptanalyse**. Kreativ- und Expertenmodus dienen dem Vergleich.

> **Auftrag für die Übernahme**
> Reproduziere den Pilotstand, prüfe die technische Modellreduktion und lege das Studiendesign vor dem Hauptlauf fest. Erstelle dann eine separate englische IJSG-Fassung mit nachrechenbaren Tabellen, Abbildungen und Supplement. Halte die Pilot- und Hauptdaten getrennt. Dokumentiere Entscheidungen, offene Autorenfragen und den Stand der Einreichung hier.

## In fünf Minuten starten

1. [Agentenhinweise](../AGENTS.md) und [IJSG-Entwurf](IJSG_draft.docx) lesen. Arbeitstitel *From Building-Energy Models to Game Mechanics: The Renovation Game*. [Journalvorlage](IJSGtemplate.docx) als Ausgangspunkt verwenden und die aktuellen Vorgaben vor Abgabe prüfen.
2. [November-Anleitung](../print/261121-FHTW-Brettspiel-Anleitung.pdf) und [Modellannahmen](klimsta_v1_1_0/README.md) abgleichen. Für das Spiel gelten die gedruckten Seiten 6–21, für die Modi Kapitel 9 auf Seite 20. Die Website enthält eine andere Anleitung.
3. [Pilotbericht](klimsta_v1_1_0/PILOT.md), [Kennzahlen](klimsta_v1_1_0/results/summary.csv) und [Einzelspiele](klimsta_v1_1_0/results/games.csv) lesen. Mit Python 3.13.6 im Repo-Stamm prüfen.

```bash
python publication/verify.py
python publication/verify.py --replay
```

Der erste Aufruf prüft DOCX-Struktur, Regelquelle, Modell- und Ergebnishashes, Fallzahlen, gepaarte Spiele und 17 Tests. Der zweite simuliert zusätzlich alle 3.700 Spiele neu. Für den Excel-Abgleich in einer virtuellen Umgebung mit vollständiger Git-Historie ergänzen:

```bash
python -m pip install -r publication/requirements-audit.txt
python publication/verify.py --replay --audit
```

Der Audit benötigt den Basiskommit `22c02ca`. Bei einem flachen Clone zuerst `git fetch --unshallow` ausführen. Für diese Prüfungen sind die historischen Parquet-Dateien entbehrlich. Falls die alten Zahlen nachvollzogen werden sollen, die entsprechenden Daten mit Git LFS laden. [CI](../.github/workflows/publication.yml) führt dieselbe vollständige Prüfung aus.

## Welche Ergebnisse gehören wohin?

| Stand | Verwendungszweck |
|---|---|
| [Historische Paper-Experimente](../Versionen/paper_draft_v1/) und [altes Modell](../model/) | Designgeschichte. Regelvergleich mit 200.000, Strategievergleich mit 50.000 und separater Kontextvergleich mit 150.000 Spielen. Abweichende Zugregeln und teils geänderte Strategien. |
| [1.0.0](klimsta_v1_0_0/README.md), `276b6f0` | Abgleich mit Druckkarten und September-Excel. Preisänderungen bei ambitionierter Sanierung und Lift sowie erweiterte Voraussetzung für bidirektionales Laden. Kooperatives Modell. |
| [1.1.0](klimsta_v1_1_0/README.md), `ca00c4e` | Aktuelle Referenz für alle drei Modi, [Eingabequellen](klimsta_v1_1_0/sources.json), [Strategien](klimsta_v1_1_0/strategies.py) und [Laufmanifest](klimsta_v1_1_0/results/manifest.json). Nur Pilotdaten. |
| Hauptstudie | Noch kein eingefrorenes Protokoll und keine Hauptläufe. Bei Änderungen eine neue Modellversion mit eigenen Tests, Skripten und Ergebnissen anlegen. |

**Im Entwurf zu korrigieren.** Das Abstract nennt 10.000 Spiele. Die Methoden nennen vier Strategien und listen fünf auf. Im alten Regelvergleich stimmen die 178.702 Abschlüsse mit den Daten überein. Im alten Strategievergleich stehen 45.905 Abschlüsse im Text und 46.168 im gespeicherten Datensatz. Dort liegt der mittlere Netzbezugswert des Electrician bei 1,71 gegenüber 1,56 beim Decarbonizer. Die Aussage zum niedrigsten Netzbezug des Electrician ist somit nicht belegt. Die Bewertungsfunktion wurde zwischen `1da2340` und `12e1418` verändert. Die Draft-Zahlen lassen sich damit nur teilweise erklären. Abstract, Methoden, Results, Diskussion, Fazit und Supplement konsistent aus dem neuen Lauf aktualisieren. Frühere Drafts und die leere Datei `draft 3.docx` sind keine Arbeitsgrundlage.

## Was der Pilot zeigt

Die 3.700 Spiele verwenden die Seeds 1100000–1100199, für die Nebenmodi nur die ersten 50. Der kooperative Kern umfasst fünf Strategien auf 200 gemeinsamen Kartenfolgen mit drei Passwahrscheinlichkeiten (0, 0,05 und 0,25). Hinzu kommen 500 Spiele der Nebenmodi sowie 200 nachträgliche kooperative Tests mit Budgetprüfung bei 0,05.

- **Finanzielle Selektion.** Bei 0,05 schließen 69 von 200 CO₂-Spielen ab. In 128 von 131 Insolvenzen ist zuletzt grünes Gas installiert. Die zusätzlich geprüfte Regel verwirft Käufe, wenn die sofortige Rundenwertung das Budget negativ machen würde. Sie erreicht 198 Abschlüsse. Auf den 69 gemeinsam abgeschlossenen Stapeln stimmen alle Endwerte überein. Der niedrigere Mittelwert der zweiten Gruppe allein belegt keine Emissionsverbesserung.
- **Negative Punkte.** 22 von 69 bzw. 56 von 198 abgeschlossenen Spielen liegen unter null. Betriebs- und Einbaugutschriften, Skalen und Systemgrenze prüfen. Negative Spielpunkte sind kein Nachweis realer CO₂-Entnahme. Die Grenze unter 300 ist eine Spielorientierung.
- **Strategien.** Die gerichteten Heuristiken hören bei fehlendem positivem Zielbeitrag auf. Unterschiede können auch aus unterschiedlich vielen Käufen entstehen. Der reine CO₂-Ansatz erreicht im Kreativmodus 0 von 50 und im Expertenmodus 12 von 50 Abschlüssen. Bei null Abschlüssen bleibt der Mittelwert undefiniert.
- **Regelprüfung.** In allen Modi reproduzieren die Tests die Beispiele auf S. 15–19 mit 177 und 19 Punkten, kumuliert 196, sowie Budgets 4 und 6. Offene Expertenregeln wie Reststapel und weitere Züge sind in der Modell-README als Annahmen dokumentiert. Die fehlerhaften Illustrationen auf S. 11 und 18 sind dort aufgelöst.

## Arbeitsplan bis zur Abgabe

Die folgenden Schritte sind Vorschläge für die Hauptstudie. Die Entscheidung für den kooperativen Schwerpunkt und die November-Anleitung steht fest.

- [ ] **Beitrag und Forschungsfragen festlegen.** Schwerpunkt ist die Reduktion technischer Zusammenhänge auf spielbare Regeln. RQ1 behandelt die erhaltenen Beziehungen, RQ2 Strategie, Reihenfolge und Insolvenz. Ein Modusvergleich ist optional. Lernwirkung und menschliches Verhalten benötigen eigene empirische Daten.
- [ ] **Technische Evidenz ergänzen.** Für Wärmeschutz × Heizung, PV × Speicher und WP × Effizienz Ausgangsgröße, Umrechnung, Quelle, Spielwert und Grenzfälle dokumentieren. Mit unabhängigen Referenzrechnungen Richtung, Größenordnung, Rangwechsel und Rundungsverluste prüfen. Wenn eine Referenz fehlt, Aussagen auf interne Konsistenz beschränken.
- [ ] **Hauptlauf vorab spezifizieren.** Hypothesen, gemeinsame Angebote, eigenständige Seeds außerhalb des Piloten, Abbruchregeln, Entscheidung bei Gleichstand und Behandlung der Budgetprüfung festhalten. Vergleichbare Stoppregeln testen. Das Modell kennt keine künftigen Angebote bei der Auswahl. Pilotbeobachtungen ausdrücklich als explorativ kennzeichnen.
- [ ] **Umfang begründen.** Ausgangsvorschlag sind 10.000 gemeinsame Stapel × fünf Strategien bei 0,05 und zwei weitere Passwerte. Anhand der gewünschten Präzision und gepaarten Streuung entscheiden. Läufe für Kreativ und Experte separat planen. Im Kreativmodus zählen nur tatsächliche Zufallsentscheidungen als Variationsquelle.
- [ ] **Timing direkt testen.** Dämmung und Heizungswechsel, PV und Speicher sowie Wärmepumpe und Wärmeabgabe bei sonst identischen Bedingungen in beiden Reihenfolgen prüfen. Beidseitige Zulässigkeit, gleiche Endzustände und zwischenzeitliche Zahlungsfähigkeit dokumentieren. Für Wechselwirkungen zusätzlich ohne Maßnahme, A, B und A+B vergleichen. Deskriptiver VP-Lift allein beantwortet diese Frage nicht.
- [ ] **Ergebnisse aus Laufdaten erzeugen.** Abschlussquote und Anteil erfolgreicher Spiele unter 300 jeweils über alle Starts, Punkteverteilung über erfolgreiche Spiele, gepaarte Differenzen über gemeinsame Abschlüsse samt Fallzahlen. Unsicherheit über ganze Kartenfolgen schätzen. Abbruchwerte nicht als vollständige Endwerte auswerten. Zu jeder Abbildung und Tabelle Lauf, Filter, Quellskript und Ausgabepfad festhalten.
- [ ] **Manuskript abschließen.** Original bewahren, separate Revision erstellen. Modellübersetzung, Spielablauf, Strategieergebnisse und Timing-Beispiel visualisieren. Literatur, technische Annahmen, Seitenverweise, Zahlen und Supplement abgleichen. Platzhalter für Autoren, Kontakte und Institutionen klären. Förderung, Interessenkonflikte, Beiträge, Datenverfügbarkeit, Nutzungsrechte und ggf. KI-Offenlegung mit den Autoren prüfen. Keine fehlenden Angaben erfinden.
- [ ] **Abnahme.** Neue Ergebnisse aus sauberem Checkout reproduzieren, DOCX rendern und visuell prüfen. Abgabefassung, Versionskennung und offene Entscheidungen oben verlinken. Eine Einreichung selbst erfordert einen gesonderten Auftrag.
