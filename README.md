<p align="center">
  <img src="bilder/cover.png" alt="Cover: Vom unsicheren Signal zum sicheren Handeln" width="360">
</p>

# Vom unsicheren Signal zum sicheren Handeln

**Autor:** Tim Straube

Das Buch behandelt die Grundlagen moderner elektrischer und mechatronischer Systeme. Es hat zehn
Teile: neun Fachteile und einen abschließenden Teil, der die Verbindungen zwischen ihnen zeigt.
Jede Formel wird hergeleitet oder begründet, eigene Beispiele mit nachgerechneten Zahlen zeigen die Anwendung, und über hundert Plots und Diagramme
machen das Verhalten der Verfahren sichtbar.

📖 **Fertiges PDF:** [`vom-unsicheren-signal-zum-sicheren-handeln.pdf`](vom-unsicheren-signal-zum-sicheren-handeln.pdf)

## Inhalt

| Teil | Thema | Schwerpunkte |
|------|-------|--------------|
| I | Stochastische Systeme | Wahrscheinlichkeit, Bayes, Zufallsvariablen, Normalverteilung, Grenzwertsätze |
| II | Lineare Systeme | Zustandsraum, Übertragungsfunktion, Diskretisierung, Steuer- und Beobachtbarkeit, Zustandsregler, Beobachter, Bode und Nyquist, PID |
| III | Nichtlineare Systeme | Phasenebene, Grenzzyklen, Lyapunov, exakte Linearisierung, Flachheit, Sliding-Mode-Regelung und -Beobachter |
| IV | Systemoptimierung | Simplex, unbeschränkte und beschränkte Optimierung, Konvexität, Lagrange, KKT, SUMT, SQP, Pareto |
| V | Sensorfusion | Least Squares, Bayes-, Kalman-, EKF-, UKF- und Partikelfilter, Multi-Object Tracking |
| VI | Adaptive Signalverarbeitung | Wiener-Filter, LMS/NLMS, Störkompensation, Beamforming und Richtungsschätzung (Radar) |
| VII | Optimale Regelung | Numerik, LQR, dynamische Programmierung, MPC/MPPI, HJB, Pontryagin, AD |
| VIII | Adaptive Regelung | RLS, MRAC, Self-Tuning Regulator |
| IX | Reinforcement Learning | MDP, Bellman, dynamische Programmierung, TD, Q-Learning, DQN, Policy Gradient, PPO, SAC, Safe RL |
| X | Querverbindungen | Riccati-Gleichung und Dualität, sechs Wege zum LQR, fünf gemeinsame Ideen |

Anhang: Notation und Symbole (mit Liste der Mehrfachbelegungen), Rechenregeln für Matrizen, Abkürzungen, kommentierte
Literatur und Stichwortverzeichnis.

## Selbst übersetzen

Voraussetzungen:

- eine TeX-Distribution (z. B. TeX Live) mit KOMA-Script, TikZ/pgfplots, tcolorbox, imakeidx und makeindex
- Python 3 mit NumPy (nur zum Neuerzeugen der Simulationsdaten)

Die Simulationsdaten liegen bereits im Ordner `daten/`. Neu erzeugen lassen sie sich mit

```bash
python3 daten.py     # Teile I, III, V, IX (ca. 1–2 Minuten)
python3 daten2.py    # Teile III, IV, VI–VIII
python3 daten3.py    # Teil IV
python3 daten4.py    # Teil I: Simulation und Informationstheorie
```

Übersetzt wird mit `make` (benötigt zusätzlich `latexmk`):

```bash
make          # Buch übersetzen
make clean    # Hilfsdateien löschen (das PDF bleibt)
```

Jedes TikZ-Bild wird einmal als eigene PDF in `abb-de/` abgelegt und danach nur
noch eingebunden. Neu erzeugt (parallel auf allen Kernen) werden nur Bilder, deren Code sich
geändert hat. Ändern sich die Präambel der Hauptdatei oder die Simulationsdaten in `daten/`, werden
alle Bilder neu erzeugt. Der allererste Build dauert deshalb etwa 10 Minuten, ein Build
nach einer Textänderung etwa eine Minute. Mit `make clean-abb` lässt sich der Bild-Cache von Hand
leeren.

Die Bilder sind pro Kapiteldatei nummeriert (`abb-de/teil2-0.pdf`, …); ein neues Bild verschiebt
so nur die Nummern im selben Teil. Zwei Ausnahmen werden nicht ausgelagert und sind im Quelltext mit
`external/export next=false` markiert: Bilder mit `remember picture,overlay` (Umschläge) und Bilder,
die `\index`-Einträge enthalten, weil diese sonst im Stichwortverzeichnis fehlen würden.

Nach Textänderungen setzt `python3 indizieren.py` die Einträge für das Stichwortverzeichnis: fett gesetzte Fachbegriffe sowie Kapitel- und
Abschnittstitel. Das Skript ist idempotent, ein zweiter Lauf ändert nichts.

## Aufbau des Repositorys

| Pfad | Inhalt |
|------|--------|
| `vom-unsicheren-signal-zum-sicheren-handeln.tex` | Hauptdatei: Präambel, Farben, Kästen, Plot-Stile |
| `titelbild.tex` | Titelbild (Daten aus `daten.py`) |
| `de/` | Kapitel: `titelseite`, `titelei`, `vorwort`, `teil1`, `lineare_systeme`, `teil2` … `teil8`, `teil_so`, `anhang`, `rueckseite` |
| `daten*.py`, `daten/` | Erzeugung der Simulationsdaten und die Daten selbst |
| `indizieren.py`, `index.ist` | Stichwortverzeichnis |
| `Makefile`, `.latexmkrc` | Übersetzen mit Bild-Cache |

Die Dateinamen folgen der historischen Reihenfolge: `teil1` = I, `lineare_systeme` = II,
`teil2` = III, `teil_so` = IV, `teil3` = V, `teil7` = VI, `teil5` = VII, `teil6` = VIII, `teil4` = IX,
`teil8` = X.

## Rechte

© 2026 Tim Straube. Alle Rechte vorbehalten.
