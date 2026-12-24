#!/usr/bin/env python3
"""Erzeugt die Daten für die Kapitel "Simulation" und "Informationstheorie" (Teil I).
Nur numpy nötig.

    python3 daten4.py
"""
import math
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
WERTE = []


def wert(name, value, fmt="{:.3f}"):
    WERTE.append("\\def\\w%s{%s}" % (name, fmt.format(value) if not isinstance(value, str) else value))


def save(name, header, rows):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(" ".join(header) + "\n")
        for r in rows:
            f.write(" ".join(f"{float(v):.6g}" for v in r) + "\n")


# --------------------------------------------------------------- RANDU vs. guter Generator
# RANDU: z_i = 65539 z_{i-1} mod 2^31. Es gilt u_{i+2} - 6 u_{i+1} + 9 u_i ∈ Z, d. h. alle
# Tripel liegen auf wenigen parallelen Ebenen mit Normale n = (9, -6, 1). Projektion der Tripel
# auf eine Ebene, die n enthält: Die Ebenen erscheinen als Linien.
def randu(n, z0=1):
    z = z0
    out = np.empty(n)
    for i in range(n):
        z = (65539 * z) % 2 ** 31
        out[i] = z / 2 ** 31
    return out


def projektion(u):
    p = np.stack([u[:-2], u[1:-1], u[2:]], axis=1)
    n = np.array([9.0, -6.0, 1.0])
    n /= np.linalg.norm(n)
    d = np.array([1.0, 1.0, -3.0])           # Blickrichtung, liegt in den Ebenen (n·d = 0)
    d /= np.linalg.norm(d)
    e = np.cross(n, d)                        # zweite Bildachse
    return p @ e, p @ n


N = 3000
a1, a2 = projektion(randu(N + 2))
save("sim_randu.dat", ["a", "b"], zip(a1, a2))
mt = np.random.Generator(np.random.MT19937(11))   # Mersenne Twister
b1, b2 = projektion(mt.random(N + 2))
save("sim_gut.dat", ["a", "b"], zip(b1, b2))
# Anzahl der Ebenen, die den Würfel schneiden
k = np.round(9 * randu(N + 2)[:-2] - 6 * randu(N + 2)[1:-1] + randu(N + 2)[2:]).astype(int)
wert("RanduEbenen", len(np.unique(k)), "{:d}")

# --------------------------------------------------------------- Cholesky: Radarmessungen
mu = np.array([20.0, 1.0])
S = np.array([[0.04, 0.06], [0.06, 0.25]])
A = np.linalg.cholesky(S)
X = rng.standard_normal((2, 1000))
Y = A @ X + mu[:, None]
save("sim_radar.dat", ["y1", "y2"], Y.T)
c = 5.991  # chi^2_2, 95 %
w, V = np.linalg.eigh(S)
rows = []
for t in np.linspace(0, 2 * math.pi, 120):
    rows.append(mu + V @ (np.sqrt(c * w) * np.array([math.cos(t), math.sin(t)])))
save("sim_radar_ell.dat", ["y1", "y2"], rows)
d = Y - mu[:, None]
m2 = np.einsum("ij,ij->j", d, np.linalg.solve(S, d))
wert("RadarAnteil", 100 * np.mean(m2 <= c), "{:.1f}")

# --------------------------------------------------------------- Verwerfungsmethode f(x) = 2x
M = 400
x = rng.random(M)
u = rng.random(M)
ok = u * 2 <= 2 * x
save("sim_verw_ja.dat", ["x", "y"], zip(x[ok], 2 * u[ok]))
save("sim_verw_nein.dat", ["x", "y"], zip(x[~ok], 2 * u[~ok]))
wert("VerwAnzahl", M, "{:d}")
wert("VerwAngenommen", int(ok.sum()), "{:d}")

# --------------------------------------------------------------- Monte-Carlo-Integration
# I = ∫_0^1 exp(-x^2) dx; Standardabweichung von g(U) für das Band
Nmc = 10000
g = np.exp(-rng.random((3, Nmc)) ** 2)
mittel = np.cumsum(g, axis=1) / np.arange(1, Nmc + 1)
I = 0.746824132812427
gg = np.linspace(0, 1, 200001)
sig = math.sqrt(np.trapezoid(np.exp(-2 * gg ** 2), gg) - I ** 2)
ns = sorted(set(np.unique(np.round(np.logspace(0, 4, 300)).astype(int))))
save("sim_mc.dat", ["n", "m1", "m2", "m3", "ob", "un"],
     [[n, *mittel[:, n - 1], I + 2 * sig / math.sqrt(n), I - 2 * sig / math.sqrt(n)] for n in ns])
wert("McSigma", sig, "{:.3f}")
wert("McSchaetz", mittel[0, -1], "{:.4f}")
wert("McFehler", 2 * sig / math.sqrt(Nmc), "{:.4f}")

with open(os.path.join(OUT, "werte4.tex"), "w") as f:
    f.write("% erzeugt von daten4.py\n" + "\n".join(WERTE) + "\n")
print("\n".join(WERTE))
