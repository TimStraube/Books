# Setzt \index-Einträge hinter fett gesetzte Begriffe und Kapitel-/Abschnittstitel.
# Idempotent: bereits indizierte Stellen werden übersprungen.
import re, glob, os
BLOCK = {'Operationen zählen','Vergleich der Filter','Aufwand senken','Wann fällt der Aufwand ins Gewicht?','Struktur nutzen','Messungen nacheinander verarbeiten','Gain vorab berechnen','Fünf gemeinsame Ideen','Aus Fehlern lernen','Mit Unsicherheit rechnen','Vom Ziel rückwärts denken','Stabilität und Schrittweite','Modell und Wirklichkeit',
 'Lösung und Stabilität','Regelkreis','Steuerbarkeit und Beobachtbarkeit','Stabilität linearer Systeme','aktiv','global','linearen','normierte','Ordnung','quadratisch','Regelung','standardisierte',
 'Trajektorien','unabhängig','Update','Zustand','ausnutzen','explorieren','Einfach','Hohe Varianz',
 'Markov-Eigenschaft des Zustands','Messungen hängen nur vom aktuellen Zustand ab','Multinomial',
 'Natürlich für Schaltaktoren','Nicht-parametrisch','Parametrisch','Robust','Schlechte Sample Efficiency',
 'Schrittweitenempfindlich','Zustand nötig','Interferenzunterdrückung und Beamforming','Systematisch',
 'Gleichungsnebenbedingungen','Problemstellung','Grundstruktur','Aufgabe','Algorithmen','Zusammenhänge',
 'Eigenschaften','Entwurf','Annahmen','Algorithmus','Ungleichungen','Verteilungen','Kompensation',
 'Weitere Richtungen','Aufbau und Training','Eine Landkarte','Statistische Tests','Bellman überall',
 'Kleinste Quadrate in sechs Verkleidungen','Gradientenabstieg und eine gemeinsame Stabilitätsgrenze',
 'Stichproben mit Gewichten','Schalten: Bang-Bang, Sliding Mode und Zweipunktregler',
 'Linearisieren auf drei Arten','Eigenwerte und Eigenvektoren','Sechs Wege zum LQR',
 'Riccati-Gleichung in vier Teilen','Was heißt nichtlinear?','Typische nichtlineare Effekte',
 'Eine Gleichung, viele Gesichter: Riccati und der LQR','Weitere Querverbindungen','Probleme des EKF',
 'Probleme des einfachen Policy Gradient','Anwendung: Eigenbewegung aus Radardaten','Zeitdiskrete Form',
 'Entwurf mit Lyapunov','Optimierung als gemeinsame Sprache','Überblick','Nützliche Umformungen',
 'Standardform und Geometrie','Grundlagen der Optimierung','Aufbau des Sliding-Mode-Beobachters',
 'Gemeinsame, Rand- und bedingte Verteilungen','Struktur eines Trackers','Numerische Grundlagen',
 'Grundlagen nichtlinearer Systeme','Neuronale Netze in Kürze','Fortgeschrittene Verfahren','Policy-Optimierung mit Vertrauensbereich','Kontinuierliche Aktionen: DDPG, TD3 und SAC','Deep Q-Networks','Der DQN-Algorithmus','Weitere Verbesserungen','Welches Verfahren wofür?','Ausblick','Der ganze Weg: eine Suchdrohne','Was die Kette zusammenhält','Signal','Modell','Schätzung','Entscheidung','Handlung','Grenzen des einfachen Policy Gradient','Adaptive Störkompensation',
 'Statistik für die Fusion','Bewertung von Schätzern','Verfahren ohne Ableitungen','Skalarisierung',
 'Optimale Schrittweite','Signalmodell','Kovarianzmatrix','Flache Ausgänge finden','Ungleichungen und Grenzwertsätze',
 'Ungleichungen: die KKT-Bedingungen','Diskretes Bayes-Filter','Punktschätzer','Parametrisch und nicht-parametrisch',
 'Bedingter Erwartungswert','Transformation mehrerer Zufallsvariablen','Summe unabhängiger Zufallsvariablen',
 'Existenz und Nichtexistenz','Amplitude bei schwach nichtlinearen Systemen','Nachweis über Polarkoordinaten',
 'Stabilitätsbegriffe','Lyapunov-Funktionen finden','Gleitbedingung und Erreichbarkeit',
 'Schaltfläche in Regelungsnormalform','Inkrementeller Mittelwert','Bias und Varianz','Batch-Methoden',
 'Steuerung mit Funktionsapproximation','Überanpassung und Architekturen','Metriken der Objekterkennung',
 'Modelle in Regressionsform','Least Squares und persistente Anregung','Trajektorienplanung und Folgeregelung','Flache Systeme',
 'Sequentieller und simultaner Ansatz','Das Prinzip des zurückweichenden Horizonts','Stichprobenbasierte NMPC',
 'Annahmen und Gaussian Product Theorem','Skalare Fusion zweier Messungen','Partikelfilter und Kalman-Filter',
 'Nebenbedingungen im Lernziel','Welcher Ansatz wofür?','Ein Modell','Genügend Stellreserve','Monte-Carlo-Darstellung','Distanzmaße','Zuordnungsverfahren',
 'Track-Management mit dem SPRT','Univariate Zufallsvariablen','Multivariate Zufallsvariablen',
 'Das Wahrscheinlichkeitsmodell','Mittlerer quadratischer Fehler','Adaptive Systeme und Zufallsprozesse',
 'Existenz und Eindeutigkeit von Lösungen','Ruhelagen und Linearisierung','Richtungsfeld und Isoklinen',
 'Klassifikation singulärer Punkte','Optimalitätsbedingungen','Das Optimalsteuerungsproblem','Lineares MPC',
 'Nichtlineare MPC','Direkte Verfahren','Zustandsraum und Least Squares','Prädiktion und Update',
 'Liniensuche','Abstiegsverfahren','Indirekte Methode: Stabilität in erster Näherung','Direkte Methode',
 'Wiederholung: Luenberger-Beobachter','Dualität von Schätzung und Regelung','Die Riccati-Gleichung in vier Teilen'}
MAP = {'Rechenaufwand der Filter':'Rechenaufwand','GRPO: Gruppen statt Critic':'GRPO','Laplace-Transformation und Übertragungsfunktion':'Übertragungsfunktion',
 'z-Transformation und Differenzengleichung':'z-Transformation','Nyquist-Kriterium und Stabilitätsreserven':'Nyquist-Kriterium',
 'Frequenzgang und Bode-Diagramm':'Bode-Diagramm','Stabilisierbarkeit, Entdeckbarkeit und Kalman-Zerlegung':'Kalman-Zerlegung',
 'Zustandsrückführung und Polvorgabe':'Zustandsrückführung','Luenberger-Beobachter':'Luenberger-Beobachter',
 'Zustandsraum und Übertragungsfunktion':'Zustandsraum','Frequenzbereich und Stabilitätsreserven':'Frequenzbereich',
 'Zustandsregler und Beobachter':'Zustandsregler','Zustandsraummodell':'Zustandsraummodell','Backup-Diagrammen':'Backup-Diagramm',
 'diskreten algebraischen Riccati-Gleichung':'Riccati-Gleichung!diskrete algebraische',
 'algebraische Riccati-Gleichung':'Riccati-Gleichung!algebraische',
 'Korrelationskoeffizienten':'Korrelationskoeffizient','Lagrange-Multiplikatoren':'Lagrange-Multiplikator',
 'persistenter Anregung':'persistente Anregung','Semi-Gradienten':'Semi-Gradient',
 'sequentielle Likelihood-Quotiententest':'Likelihood-Quotiententest, sequentieller',
 'unbekannten Eingang':'unbekannter Eingang','Wertfunktionen':'Wertfunktion',
 'Stetigkeitsbedingungen':'Stetigkeitsbedingung','Target-Netze':'Target-Netz','Faltungsnetze':'Faltungsnetz',
 'Rekurrente Netze':'rekurrentes Netz','Nebenkeulen':'Nebenkeule','MC':'Monte-Carlo-Methode',
 'TD':'Temporal-Difference-Lernen','QP':'quadratisches Programm','Schlupfvariable':'Schlupfvariable',
 'Hilfsvariablen':'Hilfsvariable','Basisvariablen':'Basisvariable','Optimierungsvariablen':'Optimierungsvariable',
 'Nebenbedingungen':'Nebenbedingung','zulässige Variationen':'zulässige Variation',
 'Lagrange-Funktion':'Lagrange-Funktion','Komplementarität':'Komplementarität',
 'Self-Tuning Regulator (indirekt)':'Self-Tuning Regulator','Model Reference Adaptive System (direkt)':'Model Reference Adaptive System',
 'Linear-quadratische Regelung (LQR)':'LQR','Rekursives Least Squares mit Vergessensfaktor':'Recursive Least Squares',
 'Rekursives Least Squares':'Recursive Least Squares','Die MIT-Regel':'MIT-Regel',
 'Self-Tuning Regulator mit Polvorgabe':'Polvorgabe','Die RST-Struktur':'RST-Regler',
 'Relativer Grad und Eingangs-Ausgangs-Linearisierung':'Eingangs-Ausgangs-Linearisierung',
 'Newton- und Gradientenverfahren':'Newton-Verfahren','Hauptachsentransformation und KLT':'Hauptachsentransformation',
 'Eigenvektor-Beamformer und Vektoriteration':'Eigenvektor-Beamformer','Richtungsschätzung mit MUSIC':'MUSIC',
 'Nullstellensuche mit dem Newton-Verfahren':'Newton-Verfahren','Pontryagins Prinzip des Minimums':'Pontryagins Minimumprinzip',
 'Gradientenverfahren und LMS-Algorithmus':'LMS-Algorithmus','Monte Carlo und Temporal Difference':'Temporal-Difference-Lernen',
 '$n$-Step TD und TD($\\lambda$)':'TD($\\lambda$)','SARSA und Q-Learning':'Q-Learning',
 'REINFORCE und Baseline':'REINFORCE','Natural Gradient und TRPO':'TRPO','DDPG und TD3':'DDPG',
 'SIR- und Bootstrap-Filter':'SIR-Filter','SIS und Degeneration':'Sequential Importance Sampling',
 'NEES und ANEES':'NEES','Die $\\chi^2$-Verteilung':'chi2@$\\chi^2$-Verteilung',
 'Bayes für Dichten':'Satz von Bayes','Erwartungswert und Varianz':'Erwartungswert',
 'Kovarianz und Korrelation':'Kovarianz','Markov-Eigenschaft und Markov-Ketten':'Markov-Kette',
 'Return und Diskontierung':'Diskontierung','Policy und Wertfunktionen':'Wertfunktion',
 'Bellman-Gleichung für MRPs':'Bellman-Gleichung','Zufallsprozesse':'Zufallsprozess',
 'Markov-Entscheidungsprozesse':'Markov Decision Process','Bellman-Gleichungen':'Bellman-Gleichung',
 'Gain Scheduling':'Gain Scheduling','Lie-Ableitungen':'Lie-Ableitung','Kovarianzellipsen':'Kovarianzellipse',
 'Die Unscented Transformation':'Unscented Transformation','Die Cramér-Rao-Schranke':'Cramér-Rao-Schranke',
 'Die Wiener-Hopf-Gleichung':'Wiener-Hopf-Gleichung','Die diophantische Gleichung':'diophantische Gleichung',
 'Die Hamilton-Jacobi-Bellman-Gleichung':'Hamilton-Jacobi-Bellman-Gleichung','Der LMS-Algorithmus':'LMS-Algorithmus',
 'Der NLMS-Algorithmus':'NLMS-Algorithmus','Das Policy-Gradient-Theorem':'Policy-Gradient-Theorem',
 'Das stationäre Kalman-Filter':'Kalman-Filter!stationäres','Das lineare Kalman-Filter':'Kalman-Filter',
 'Das Extended Kalman-Filter':'Extended Kalman-Filter','Das Unscented Kalman-Filter':'Unscented Kalman-Filter',
 'Das Partikelfilter':'Partikelfilter','Das Bayes-Filter':'Bayes-Filter','Das Wiener-Filter':'Wiener-Filter',
 'Die Phasenebene':'Phasenebene','Der Simplex-Algorithmus':'Simplex-Algorithmus',
 'Das allgemeine Optimierungsproblem':'Optimierungsproblem','Ungleichungen: die KKT-Bedingungen':'KKT-Bedingungen',
 'Straf- und Barriereverfahren':'Straffunktion','Getränkedose':'Getränkedose',
 'Effiziente Lösung':'effiziente Lösung','Pareto-Optimalität':'Pareto-Optimalität',
 'Exploration':'Exploration','Tracking':'Tracking (Sliding Mode)','Gating':'Gating','Chattering':'Chattering',
}
UML = str.maketrans({'ä':'ae','ö':'oe','ü':'ue','Ä':'Ae','Ö':'Oe','Ü':'Ue','ß':'ss','é':'e','è':'e'})
def entry(t):
    t = t.strip().rstrip(':').strip()
    if t in BLOCK or len(t) < 2: return None
    t = MAP.get(t, t)
    t = re.sub(r'^(Der|Die|Das|Eine|Ein) ', '', t)
    if '@' in t: return t
    parts = t.split('!')
    out=[]
    for p in parts:
        key = re.sub(r'[\\$\{\}^_]','',p).translate(UML).lower()
        out.append(p if key==p else key+'@'+p)
    return '!'.join(out)
nb=ns=0
for f in sorted(glob.glob('de/teil*.tex'))+['de/lineare_systeme.tex']:
    if not os.path.exists(f): continue
    lines=open(f).read().split('\n'); new=[]
    for L in lines:
        if '\\caption' in L or L.lstrip().startswith('%'):
            new.append(L); continue
        def bold(m):
            global nb
            e=entry(m.group(1))
            if not e: return m.group(0)
            nb+=1; return m.group(0)+'\\index{'+e+'}'
        L=re.sub(r'\\textbf\{([^{}$\\]+)\}(?!\\index)', bold, L)
        m=re.match(r'^\\(chapter|section)\{((?:[^{}]|\{[^{}]*\})+)\}((?:\\label\{[^}]*\})*)\s*$', L)
        if m and '\\index' not in L and m.group(2)!='Querverbindungen':
            e=entry(m.group(2))
            if e: L=L+'\\index{'+e+'}'; ns+=1
        new.append(L)
    open(f,'w').write('\n'.join(new))
print('bold',nb,'titel',ns)
