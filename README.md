<p align="center">
  <img src="bilder/cover-en.png" alt="Cover: From Uncertain Signals to Confident Action" width="360">
</p>

# Vom unsicheren Signal zum sicheren Handeln

Auf Deutsch und auf Englisch (*From Uncertain Signals to Confident Action*)

**Autor:** Tim Straube

Das Buch behandelt die Grundlagen moderner elektrischer und mechatronischer Systeme. Es hat zehn
Teile: neun Fachteile und einen abschließenden Teil, der die Verbindungen zwischen ihnen zeigt.
Jede Formel wird hergeleitet oder begründet, eigene Beispiele mit nachgerechneten Zahlen zeigen die Anwendung, und über hundert Plots und Diagramme
machen das Verhalten der Verfahren sichtbar.

📖 **Fertige PDFs:**

- Deutsch: [`vom-unsicheren-signal-zum-sicheren-handeln.pdf`](vom-unsicheren-signal-zum-sicheren-handeln.pdf)
- English: [`from-uncertain-signals-to-confident-action.pdf`](from-uncertain-signals-to-confident-action.pdf)

## Inhalt

| Teil | Thema | Schwerpunkte |
|------|-------|--------------|
| I | Stochastische Systeme | Wahrscheinlichkeit, Bayes, Zufallsvariablen, Normalverteilung, Grenzwertsätze |
| II | Lineare Systeme | Zustandsraum, Übertragungsfunktion, Diskretisierung, Steuer- und Beobachtbarkeit, Zustandsregler, Beobachter, Bode und Nyquist, PID |
| III | Nichtlineare Systeme | Phasenebene, Grenzzyklen, Lyapunov, exakte Linearisierung, Flachheit, Sliding-Mode-Regelung und -Beobachter |
| IV | Systemoptimierung | Simplex, unbeschränkte und beschränkte Optimierung, Konvexität, Lagrange, KKT, SUMT, SQP, Pareto |
| V | Multi Sensor Data Fusion | Least Squares, Bayes-, Kalman-, EKF-, UKF- und Partikelfilter, Multi-Object Tracking |
| VI | Adaptive Signalverarbeitung | Wiener-Filter, LMS/NLMS, Störkompensation, Beamforming und Richtungsschätzung (Radar) |
| VII | Optimale Regelung | Numerik, LQR, dynamische Programmierung, MPC/MPPI, HJB, Pontryagin, AD |
| VIII | Adaptive Regelung | RLS, MRAC, Self-Tuning Regulator |
| IX | Reinforcement Learning | MDP, Bellman, dynamische Programmierung, TD, Q-Learning, DQN, Policy Gradient, PPO, SAC |
| X | Querverbindungen | Riccati-Gleichung und Dualität, sechs Wege zum LQR, fünf gemeinsame Ideen |

Anhang: Notation und Symbole (mit Liste der Mehrfachbelegungen), Abkürzungen, kommentierte
Literatur und Stichwortverzeichnis.

## Selbst übersetzen

Voraussetzungen:

- eine TeX-Distribution (z. B. TeX Live) mit KOMA-Script, TikZ/pgfplots, tcolorbox, imakeidx und makeindex
- Python 3 mit NumPy (nur zum Neuerzeugen der Simulationsdaten)

Die Simulationsdaten liegen bereits im Ordner `daten/` und werden von beiden Ausgaben gemeinsam
genutzt. Neu erzeugen lassen sie sich mit

```bash
python3 daten.py     # Teile I, III, V, IX (ca. 1–2 Minuten)
python3 daten2.py    # Teile III, IV, VI–VIII
python3 daten3.py    # Teil IV
```

Jede Ausgabe übersetzt man mit drei LaTeX-Läufen und einem Index-Lauf:

```bash
# Deutsch
pdflatex vom-unsicheren-signal-zum-sicheren-handeln
makeindex -s index.ist vom-unsicheren-signal-zum-sicheren-handeln
pdflatex vom-unsicheren-signal-zum-sicheren-handeln
pdflatex vom-unsicheren-signal-zum-sicheren-handeln

# English
pdflatex from-uncertain-signals-to-confident-action
makeindex -s index.ist from-uncertain-signals-to-confident-action
pdflatex from-uncertain-signals-to-confident-action
pdflatex from-uncertain-signals-to-confident-action
```

Wegen der vielen pgfplots-Grafiken dauert ein Durchlauf einige Minuten.

Nach Textänderungen setzen `python3 indizieren.py` (Deutsch) bzw. `python3 index_en.py`
(Englisch) die Einträge für das Stichwortverzeichnis: fett gesetzte Fachbegriffe sowie Kapitel- und
Abschnittstitel. Beide Skripte sind idempotent, ein zweiter Lauf ändert nichts.

## Aufbau des Repositorys

| Pfad | Inhalt |
|------|--------|
| `vom-unsicheren-signal-zum-sicheren-handeln.tex` | Hauptdatei der deutschen Ausgabe: Präambel, Farben, Kästen, Plot-Stile |
| `from-uncertain-signals-to-confident-action.tex` | Hauptdatei der englischen Ausgabe |
| `titelbild.tex` | gemeinsames Titelbild beider Ausgaben (Daten aus `daten.py`) |
| `de/` | deutsche Kapitel: `titelseite`, `titelei`, `vorwort`, `teil1`, `lineare_systeme`, `teil2` … `teil8`, `teil_so`, `anhang`, `rueckseite` |
| `en/` | englische Kapitel: `cover`, `titlepages`, `preface`, `part1`, `linear`, `part2` … `part9`, `appendix`, `backcover` |
| `daten*.py`, `daten/` | Erzeugung der Simulationsdaten und die Daten selbst |
| `indizieren.py`, `index_en.py`, `index.ist` | Stichwortverzeichnis |

Die Dateinamen folgen der historischen Reihenfolge. Deutsch: `teil1` = I, `lineare_systeme` = II,
`teil2` = III, `teil_so` = IV, `teil3` = V, `teil7` = VI, `teil5` = VII, `teil6` = VIII, `teil4` = IX,
`teil8` = X. Englisch: `part1` = I, `linear` = II, `part2` = III, `part3` = IV, `part4` = V,
`part8` = VI, `part6` = VII, `part7` = VIII, `part5` = IX, `part9` = X.

## Rechte

© 2026 Tim Straube. Alle Rechte vorbehalten.
