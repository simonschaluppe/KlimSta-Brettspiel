# EU-27 · Sensitivitätsanalyse für The Renovation Game

[Notebook 10](../10_european_transferability.ipynb) · [Länderwerte](results/countries.csv) · [Pfade](results/paths.csv) · [Zielquoten](results/runs.csv) · [Grenzen](results/thresholds.csv) · [Prüfsummen](results/manifest.json)

Eigenständige explorative Erweiterung des [Stromnetzvergleichs](../grid_v2/design.md). Dasselbe Spielgebäude, dieselben Kaufmöglichkeiten und dieselben Entscheidungsregeln treffen auf 27 Kombinationen nationaler Eingangsgrößen. Alle Ergebnisse beziehen sich auf das kooperative Spiel. Länderwerte sind Szenarioanker. Weder der Gebäudebestand noch das Lernen von Personen werden simuliert. Mit der Aufnahme ins Manuskript wird bis zur inhaltlichen Bewertung gewartet.

## Versuchsplan

| Versuch | Variante in den Tabellen | Änderung gegenüber der vorigen Zeile |
|---|---|---|
| 1 | `grid` | Nur die vier Stromfaktoren ändern sich gegenüber dem gedruckten Spiel 1.1.0. |
| Kontrolle | `common` | Wärmepumpe und andere Heizsysteme beruhen auf derselben Wärmemenge bei k = 1. |
| 2 | `climate` | Wärmebedarf für jede Wärmeschutzstufe mit dem Heizgradtagverhältnis zum österreichischen Mittel skalieren. |
| 3 | `pv` | PV-Produktion mit dem spezifischen Ertragsverhältnis zu Österreich skalieren. |
| 4 | `original` und `check` in [goals.csv](results/goals.csv) | Die Endstände aus Versuch 3 an sechs Zielen messen. Die vorher festgelegten Ziele zusätzlich auf separaten Angeboten prüfen. |
| Kostenprüfung | `capped` | Wie Versuch 3 mit ursprünglichen Angeboten, Stromkosten oberhalb von 35 Einheiten auf den letzten gedruckten Wert begrenzen. |

Je Tabellenvariante in [runs.csv](results/runs.csv) entstehen 27 × 2 × 6 × 10.000 = 3.240.000 Starts. Die sechs Läufe einschließlich der beiden Kontrollen und der separaten Stichprobe ergeben 19.440.000 Starts. Dabei kommen insgesamt **20.000 unterschiedliche Seeds** zum Einsatz. Weitere Ziele und kontrollierte Kartenvergleiche zählen nicht als zusätzliche Monte-Carlo-Starts.

- Pro Pfad und Regel dieselben 10.000 Seeds aus 2.100.000–2.109.999 wie in der Hauptstudie. Zweite Serie 5.100.000–5.109.999 wie in `grid_v2`, disjunkt von der Kalibrierung.
- Die sechs Regeln `random`, `decarbonizer`, `insulator`, `electrician`, `people_pleaser` und `budget_check` entscheiden aus der sichtbaren Auslage neu. Passwahrscheinlichkeit 0,05 pro möglicher Entscheidung. Preise, Zufriedenheit, Einkommenstabellen der Heizung, Kartenersatz und Sofortpunkte bleiben unverändert. Grünes Gas behält die hohen laufenden Kosten.
- Primärziel wie im Spiel sind vier zahlungsfähige Runden mit **weniger als 300** Punkten. Alle Starts zählen. Die Strategien haben keinen Zugriff auf die Zielgrenze. Mittelwert und Median der Punkte sowie mittlerer Netzbezug beziehen sich auf abgeschlossene Partien. Käufe, erster WP-Einsatz bei Rundenabschluss und Überschreitungen der Spielskala beziehen sich auf alle Starts.
- [paired.csv](results/paired.csv) misst die Differenz in der angegebenen Reihenfolge, etwa `climate-common` oder `pv_slow-fast`. Pro Seed entsteht eine Differenz der Erfolgsindikatoren in Prozentpunkten. Angegeben sind gewonnene und verlorene Erfolge sowie Mittelwert ± 1,96 Standardfehler über Seeds. Das sind punktweise Monte-Carlo-Intervalle ohne Korrektur für Mehrfachvergleiche. Sie erfassen keine Unsicherheit über Wetter, Preise oder Modellstruktur.

## Eingangsgrößen und Grenzen

**Netz.** [EU-Kommission, C(2025) 4674, Anhang Teil C, Tabelle 5](https://eur-lex.europa.eu/resource.html?format=PDF&uri=cellar%3Ab79d1008-5c2e-11f0-a9d0-01aa75ed71a1.0001.02%2FDOC_2#page=19). [grid.csv](inputs/grid.csv) ist die manuell übernommene Spalte 2023 in g CO₂e/MJ für Erzeugung und Nettoimporte. Mit 3,6 multiplizieren und vor der Rundung mit den Anteilen 100/50/30/15 % oder 100/80/60/40 % skalieren. Die folgenden Runden sind Szenarien. Für die Netzpunkte je Runde gilt `round(Bezug × Rundenfaktor / 40)`. Der Druckbogen bleibt im Referenzlauf exakt erhalten, auch bei Runde 3 und Bezug 18 mit 13 statt rechnerisch 14 Punkten. Die Stromwerte enthalten Vorketten, die Heizwerte sind direkte Faktoren.

**Wärme.** [Eurostat nrg_chdd_a, HDD, 2014–2023](https://ec.europa.eu/eurostat/databrowser/view/nrg_chdd_a/default/table). Jahresmittel je Land über zehn Jahre, EL wird als GR geführt. Das Verhältnis k zum österreichischen Mittel (3.374,47) skaliert den Nutzwärmebedarf Q = k × (200 − 20w) für Wärmeschutz w von 0 bis 9. Direkte Heizpunkte je fünf Jahre sind gerundet 5 × Q × Heizfaktor. Die Faktoren bleiben 0,20 für Gas, 0,05 für Biomasse und Fernwärme sowie 0 für WP und grünes Gas. Experiment 1 behält die gedruckte WP-Tabelle mit dem geringeren Ausgangsbedarf. Ab der Kontrolle gilt für die WP der gerundete Quotient Q / (5 × COP). Die fünf COP-Stufen 2, 2,5, 3,333, 4,54545 und 6,66 bleiben in allen Ländern gleich. Für jede Rundung der Punkte und Bedarfe gilt der nächste ganzzahlige Wert mit Bindung zur geraden Zahl.

**Stromkosten.** Bis einschließlich 35 Einheiten entspricht die Kostenfunktion exakt der gedruckten Tabelle. Darüber wird dieselbe Folge mit `−floor((3g+10)/20)` fortgesetzt, also 0,15 Geldeinheiten je Netzbezugseinheit g, bei halben Beträgen vom Nullpunkt weg gerundet. Das Modell deckt 0 bis 63 Einheiten ab und prüft die theoretisch mögliche Obergrenze vor jedem Lauf. In Versuch 3 überschreiten 21.066 Starts mindestens einmal 35, maximal werden 45 erreicht. Die zusätzliche Rechnung mit auf −5 begrenzten Kosten prüft die Auswirkung auf die Zielquote. Sie ändert keine Netzpunkte. Im kontrollierten Kaufvergleich gilt die Fortschreibung.

**PV.** [Renewables.ninja](https://www.renewables.ninja/) über [Open Power System Data, 16.09.2020](https://data.open-power-system-data.org/ninja_pv_wind_profiles/2020-09-16), Zeitreihe `XX_pv_national_current`, MERRA-2. Die daraus abgeleiteten PV-Jahressummen und -mittel stehen unter [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Bearbeitung durch Auswahl von 27 Ländern, Summierung der stündlichen Kapazitätsfaktoren 2010–2019 pro UTC-Jahr und Mittelung der zehn Erträge in kWh/kWp pro Jahr. Der Zeitraum nutzt die letzten zehn vollständigen Jahre dieser Ausgabe. Das sind modellierte nationale Erträge einschließlich der zugrunde gelegten Anlagenverteilung. Zitierhinweise des Datenanbieters sind [Pfenninger und Staffell (2016)](https://doi.org/10.1016/j.energy.2016.08.060) und [Staffell und Pfenninger (2016)](https://doi.org/10.1016/j.energy.2016.08.068).

Für die effektive Produktion gilt `v = round(PV-Marker × Landesertrag / 1221,5204)` mit dem österreichischen Ertrag in kWh/kWp pro Jahr. Ein höherer Ertrag kann über den Markerbereich hinausreichen. Direktnutzung ist der abgerundete halbe Wert von v. Hinzu kommt der kleinere Wert aus Speicher und v, mit flexiblem Speichermanagement die volle Speicherstufe. Nettoimporte sind mindestens null. Die vereinfachte Gutschrift der Druckfassung kann die Produktion übersteigen. Unterschiedliche Bezugsjahre, nationale Mittel, die fehlende Kühllast, die lineare Skalierung ohne Sockelbedarf und die unveränderten wirtschaftlichen Rahmenbedingungen begrenzen die Übertragung.

**Karte.** [Natural Earth, Admin 0 Countries 1:50m](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-countries-2/), gemeinfrei. Europäischer Ausschnitt mit vereinfachten Außenringen in ETRS89-LAEA (EPSG:3035) und Koordinaten in Kilometern. Åland ist Finnland und der Norden Zyperns dem Inselszenario zugeordnet. Kleine Inseln und Überseegebiete sind teilweise ausgeblendet. Die Darstellung ändert die nationalen Eingangswerte nicht.

## Kaufreihenfolge und Ziele

[orders.csv.gz](results/orders.csv.gz) enthält für `grid`, `common` und `climate` je 54 Pfade × 5 WP × 6 Dämmungen × 6 Rundenpaare. Für jeden Fall spielt das Python-Modell beide Reihenfolgen mit sonst leeren Kaufplänen. Eine unfinanzierbare Reihenfolge erhält einen fehlenden Punktestand. `saved` ist Dämmung zuerst minus WP zuerst. `raw_saved` lässt die Wärme-, WP- und Netzpunkterundung weg und behält die ganzzahligen Rundenfaktoren bei. Die PV-Variante ist hier identisch mit `climate`, da beide Pläne keine PV einsetzen.

In [thresholds.csv](results/thresholds.csv) bezeichnet `untouched` die vier Gaswertungen plus vier Netzwerte für jeweils acht Einheiten. Das relative Ziel entspricht rund 300/839 dieses Ausgangswerts, auf Zehner gerundet. Für `matched` wird ausschließlich die Zufallsregel auf den ursprünglichen Angeboten kalibriert. Unter allen positiven Zehnerschritten bis zum Ausgangswert wird die geringste Abweichung von 3.242 Erfolgen gesucht. Bei Gleichstand entscheiden der Abstand zu 300 und dann die niedrigere Grenze. Die Kontrollstichprobe beeinflusst diese Wahl nicht. Die zusätzlichen Schwellen 72, 196 und 320 greifen die [PED-Studie](https://doi.org/10.3390/designs9060123) auf. Sie sind Sensitivitäten in Spielpunkten. Bilanzgrenzen, Flächenbezug und Zeithorizont unterscheiden sich von einer vollständigen Lebenszyklusanalyse.

## Reproduktion

Vom Repository-Stamm mit CPython 3.13.6 unter Linux. Für das Lesen und Zeichnen aus den archivierten Daten reichen NumPy, pandas, Matplotlib und Jupyter. Nur der volle Neulauf benötigt g++ mit C++17 und OpenMP. Die Kompilierung erfolgt in einem temporären Verzeichnis. Die folgende Reihenfolge prüft zuerst die gespeicherten Daten.

```bash
cd publication/study_1
python -m pip install numpy==2.3.5 pandas==2.2.3 matplotlib==3.10.8 jupyterlab
python -B europe_v1/check.py
python -B europe_v1/simulate.py
python -B europe_v1/check.py
MPLBACKEND=Agg python -B europe_v1/figures.py
jupyter lab 10_european_transferability.ipynb
```

[replay.py](replay.py) lädt Karten und Tabellen aus dem eingefrorenen Modell, erzeugt Angebote sowie Zufallsströme und übersetzt die Länderparameter in Nachschlagetabellen. [replay.cpp](replay.cpp) wertet die sechs Regeln aus. Der Zufallsstrom für die Auswahl verwendet die obersten Bits aufeinanderfolgender CPython-Zufallswörter mit Zurückweisung einschließlich der Auswahl unter nur einer Option. [validate.py](validate.py) prüft 60.000 Referenzpartien, 240.000 Fälle aus dem bisherigen Ländervergleich sowie drei Seeds je Ergebniszeile gegen Python (5.832 Gegenrechnungen). [check.py](check.py) gleicht zusätzlich 2.160 kontrollierte Reihenfolgen mit dem letzten Experiment ab.

Die SHA-256-Werte je Zeile in `runs.csv` beziehen sich auf die neun Felder aus dem Manifest als zusammenhängende vorzeichenbehaftete Little-Endian-32-Bit-Zahlen in aufsteigender Seedfolge. Für Einzelpartien lassen sich mit `compile_replay()(tables(row, pace, step), streams(start, n))` in einem separaten Python-Prozess aus `replay.py` die Rohwerte neu erzeugen. Das Ergebnis hat die Achsen Entscheidungsregel, Seed und Feld. Die archivierten Summen und Prüfsummen ersetzen die Ablage von Millionen Rohzeilen.

### Optionale Neuerstellung der Eingangstabellen

Die enthaltenen [Jahreswerte](inputs/countries.csv) und [Kartengeometrien](inputs/map.json) genügen für die vollständige Reproduktion ohne externe Abrufe. Für einen neuen Datenabzug bei Bedarf [Eurostat JSON](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_chdd_a?lang=en&sinceTimePeriod=2014&untilTimePeriod=2023), [OPSD CSV](https://data.open-power-system-data.org/ninja_pv_wind_profiles/2020-09-16/ninja_pv_wind_profiles_singleindex.csv) und [Natural Earth ZIP](https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_admin_0_countries.zip) herunterladen. Nach Quellenupdates können die Werte abweichen. Mit den folgenden Befehlen lassen sich die beiden abgeleiteten Eingabedateien aus den Downloads neu schreiben.

```bash
python -m pip install pyshp==2.3.1 shapely==2.2.0 pyproj==3.8.0
python -B europe_v1/prepare.py eurodata.json ninja.csv eu50.zip
```
