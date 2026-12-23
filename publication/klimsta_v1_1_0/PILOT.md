# Pilot vom 23. Dezember 2026

**Die finanzielle Tragfähigkeit verändert die Interpretation der CO₂-Ergebnisse.** Bei 5 % Passwahrscheinlichkeit erreicht die reine CO₂-Strategie einen niedrigen Mittelwert unter abgeschlossenen Spielen, scheitert aber in 131 von 200 Fällen. In 128 dieser Fälle ist bei Spielende grünes Gas installiert. Die Karte hat in der Heiztabelle null Heizungs-CO₂, kann aber bei geringem Wärmeschutz hohe Budgetabzüge verursachen.

## Kooperativer Hauptvergleich

200 gemeinsame Stapel je Strategie. Die Passwahrscheinlichkeit von 0,05 gilt je Entscheidung. Niedrigere Punkte sind günstiger. Die Zielmarke unter 300 bezieht sich auf alle 200 Starts und verlangt zugleich einen erfolgreichen Abschluss.

| Strategie | Abschluss | Mittlere Punkte bei Abschluss | Erfolgreich unter 300 |
|---|---:|---:|---:|
| Zufall | 150 | 342,2 | 74 |
| CO₂ | 69 | 47,6 | 68 |
| Wärmeschutz | 200 | 345,5 | 57 |
| Netzbezug | 200 | 807,3 | 0 |
| Zufriedenheit | 200 | 776,5 | 0 |
| CO₂ mit Budgetprüfung, explorativ | 198 | 45,9 | 197 |

**Zusatzlauf nach der ersten Auswertung.** Die Budgetprüfung verwirft eine Karte, wenn danach die nächste Wertung ohne weitere Käufe zu einem negativen Budget führen würde. Gegenüber der reinen CO₂-Regel kommen 129 erfolgreiche Abschlüsse hinzu. In allen 69 gemeinsam abgeschlossenen Spielen sind die Endpunkte identisch. Der Unterschied der beiden Mittelwerte entsteht hier durch die Zusammensetzung der abgeschlossenen Spiele. Beide verbliebenen Ausfälle betreffen Fernwärme mit Budget null nach Runde 1 und einer negativen Wertung ohne Käufe in Runde 2. Die Prüfung deckt nur eine Runde ab.

**Plausibilität der Skala.** 22 der 69 erfolgreichen CO₂-Spiele und 56 der 198 erfolgreichen Spiele mit Budgetprüfung enden unter null. Negative Werte ergeben sich aus Gutschriften für Betrieb und Einbau bei niedrigen Heiz- und Stromwerten. Nur der Netzbezug wird bei null begrenzt. Vor der Hauptstudie sollten diese Spielpunkte und ihre physikalische Interpretation getrennt geprüft werden.

## Sensitivität und Vergleichsmodi

Bei Passwahrscheinlichkeiten von 0, 0,05 und 0,25 schafft die reine CO₂-Strategie 67, 69 bzw. 104 Abschlüsse. Die Zahl der erfolgreichen Spiele unter 300 beträgt 67, 68 bzw. 87. Freiwilliges Passen kann das Insolvenzrisiko beeinflussen. Die Regeln unterscheiden sich auch darin, ob sie bei fehlendem Zielgewinn von sich aus aufhören.

In den kleineren Funktionstests schließt die reine CO₂-Strategie im Kreativmodus 0 von 50 Spielen und im Expertenmodus 12 von 50 Spielen ab. Alle 50 kreativen Ausfälle betreffen grünes Gas. Ein mittlerer Endwert ist für diese Gruppe nicht definiert. Vor einem Vergleich der Modi sollte die Budgetprüfung auch dort getestet werden. Die fünf Heuristiken bilden keine gemessenen menschlichen Strategien ab.

## Umfang und Datenschema

- 3.000 kooperative Spiele aus 200 Stapeln × 5 Strategien × 3 Passwerten. Dazu 200 kooperative Spiele mit Budgetprüfung bei 0,05.
- 250 kreative und 250 Expertenspiele aus je 50 Seeds × 5 Strategien bei 0,05. In Summe 3.700 Spiele. Die ursprünglichen 3.500 Spielprotokolle blieben nach Ergänzung der Budgetprüfung per Hash identisch.
- Seeds 1100000 bis 1100199, für Nebenmodi bis 1100049. Dies sind wiederverwendete Versuchsbedingungen. Für eine unabhängige Hauptanalyse neue Seeds wählen und die Regeln vorab festlegen.
- [Einzelspiele](results/games.csv) enthalten den Stand bei Abbruch oder Abschluss in vp_to_stop, nicht abgeschlossene Spiele sind mit completed=0 markiert. hands kennzeichnet die vier geplanten kooperativen Auslagen, trace das vollständige Rundenprotokoll. first_round_draws zählt im Expertenmodus Stapelzüge in Runde 1.
- [Zusammenfassung](results/summary.csv) gibt Abschlusszahlen und Zielerreichung als Anzahlen aus. Mittelwert und Median der Punkte gelten nur für Abschlüsse. Käufe zählen über alle Starts. paired_delta_vs_random ist der mittlere Punkteunterschied zur Zufallsstrategie auf den paired_n beidseitig erfolgreich abgeschlossenen Stapeln. Leere Felder bezeichnen nicht definierte oder nicht vorgesehene Vergleiche.
