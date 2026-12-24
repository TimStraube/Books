#!/usr/bin/env python3
"""Erzeugt die Datendateien (daten/*.dat) und berechnete Zahlenwerte (daten/werte.tex)
für die Abbildungen und Beispiele im Buch. Nur numpy nötig.

    python3 daten.py
"""
import math
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
WERTE = []


def wert(name, value, fmt="{:.3f}"):
    WERTE.append("\\def\\w%s{%s}" % (name, fmt.format(value) if not isinstance(value, str) else value))


def save(name, header, rows):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(" ".join(header) + "\n")
        for r in rows:
            if r is None:
                f.write(" ".join(["nan"] * len(header)) + "\n")
            else:
                f.write(" ".join(f"{float(v):.6g}" for v in r) + "\n")


def rk4(f, x, t, dt):
    k1 = f(x, t)
    k2 = f(x + dt / 2 * k1, t + dt / 2)
    k3 = f(x + dt / 2 * k2, t + dt / 2)
    k4 = f(x + dt * k3, t + dt)
    return x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def trajektorie(f, x0, T, dt=0.01, box=3.3, stride=3, rueckwaerts=False):
    x = np.array(x0, float)
    g = (lambda x, t: -f(x, t)) if rueckwaerts else f
    pts = [x.copy()]
    t = 0.0
    i = 0
    while t < T:
        x = rk4(g, x, t, dt)
        t += dt
        i += 1
        if np.max(np.abs(x)) > box or np.linalg.norm(x) < 0.01:
            pts.append(x.copy())
            break
        if i % stride == 0:
            pts.append(x.copy())
    return pts


# ---------------------------------------------------------------- Teil I
# Zentraler Grenzwertsatz: standardisierte Summe von n Uniform(0,1)
dx = 0.001
u = np.ones(int(round(1 / dx)))
dens = {1: u.copy()}
cur = u.copy()
for n in range(2, 9):
    cur = np.convolve(cur, u) * dx
    dens[n] = cur
rows = []
for z in np.linspace(-3.5, 3.5, 351):
    row = [z]
    for n in (1, 2, 4, 8):
        f = dens[n]
        s = math.sqrt(n / 12)
        idx = (n / 2 + z * s) / dx
        row.append(float(np.interp(idx, np.arange(len(f)), f, left=0, right=0)) * s)
    row.append(math.exp(-z * z / 2) / math.sqrt(2 * math.pi))
    rows.append(row)
save("zgs.dat", ["z", "n1", "n2", "n4", "n8", "phi"], rows)

# Gesetz der großen Zahlen: laufender Mittelwert von Würfelwürfen
N = 5000
wuerfe = rng.integers(1, 7, size=(3, N))
mittel = np.cumsum(wuerfe, axis=1) / np.arange(1, N + 1)
ns = sorted(set(np.unique(np.round(np.logspace(0, math.log10(N), 300)).astype(int))))
rows = [[n, *mittel[:, n - 1], 3.5 + 1.708 * 2 / math.sqrt(n), 3.5 - 1.708 * 2 / math.sqrt(n)] for n in ns]
save("ggz.dat", ["n", "m1", "m2", "m3", "ob", "un"], rows)

# Binomial vs. Poisson
rows = []
for k in range(0, 13):
    b20 = math.comb(20, k) * 0.15 ** k * 0.85 ** (20 - k)
    b300 = math.comb(300, k) * 0.01 ** k * 0.99 ** (300 - k)
    po = 3 ** k / math.factorial(k) * math.exp(-3)
    rows.append([k, b20, b300, po])
save("binpois.dat", ["k", "b20", "b300", "pois"], rows)

# Kovarianzellipse mit Stichprobe
mu = np.array([1.0, 2.0])
Sig = np.array([[4.0, 1.5], [1.5, 1.0]])
L = np.linalg.cholesky(Sig)
pts = mu + (L @ rng.standard_normal((2, 400))).T
save("kovpunkte.dat", ["x", "y"], pts)
d = math.sqrt((Sig[0, 0] - Sig[1, 1]) ** 2 + 4 * Sig[1, 0] ** 2)
r1 = math.sqrt(0.5 * (Sig[0, 0] + Sig[1, 1] + d))
r2 = math.sqrt(0.5 * (Sig[0, 0] + Sig[1, 1] - d))
alpha = math.atan((d - (Sig[0, 0] - Sig[1, 1])) / (2 * Sig[1, 0]))
wert("KovD", d)
wert("KovRa", r1)
wert("KovRb", r2)
wert("KovAlpha", math.degrees(alpha), "{:.1f}")
wert("KovAlphaRad", alpha)
anteil = [np.mean(np.einsum("ij,jk,ik->i", pts - mu, np.linalg.inv(Sig), pts - mu) <= c * c) for c in (1, 2, 3)]
for c, a in zip(("Eins", "Zwei", "Drei"), anteil):
    wert("KovAnteil" + c, 100 * a, "{:.0f}")

# ---------------------------------------------------------------- Teil II
# Lineare Phasenportraits
systeme = {
    "knoten": np.array([[-1.0, 1.0], [0.0, -2.0]]),
    "sattel": np.array([[1.0, 0.5], [0.5, -1.0]]),
    "strudel": np.array([[-0.3, 1.0], [-1.0, -0.3]]),
    "zentrum": np.array([[0.0, 1.0], [-1.0, 0.0]]),
}
for name, A in systeme.items():
    f = lambda x, t, A=A: A @ x
    rows = []
    if name == "zentrum":
        starts = [(r, 0.0) for r in (0.6, 1.2, 1.8, 2.4, 3.0)]
        for s in starts:
            for p in trajektorie(f, s, 2 * math.pi + 0.05, stride=2):
                rows.append(p)
            rows.append(None)
    else:
        starts = [(x, y) for x in np.arange(-3, 3.01, 1.0) for y in (-3.0, 3.0)]
        starts += [(x, y) for y in np.arange(-2, 2.01, 1.0) for x in (-3.0, 3.0)]
        for s in starts:
            for p in trajektorie(f, s, 25, box=3.05):
                rows.append(p)
            rows.append(None)
    save(f"pp_{name}.dat", ["x", "y"], rows)
    q = []
    for x in np.linspace(-2.7, 2.7, 10):
        for y in np.linspace(-2.7, 2.7, 10):
            v = A @ np.array([x, y])
            n = np.linalg.norm(v)
            if n > 1e-9:
                q.append([x, y, 0.32 * v[0] / n, 0.32 * v[1] / n])
    save(f"pq_{name}.dat", ["x", "y", "u", "v"], q)

# Van-der-Pol (eps = 1)
eps = 1.0
vdp = lambda x, t: np.array([x[1], -x[0] + eps * (1 - x[0] ** 2) * x[1]])
rows = []
for s, T in (((0.1, 0.0), 30), ((-3.0, 3.0), 12), ((3.0, -3.0), 12), ((0.5, 3.5), 12)):
    for p in trajektorie(vdp, s, T, box=4.5, stride=2):
        rows.append(p)
    rows.append(None)
save("vdp_phase.dat", ["x", "y"], rows)
x = np.array([0.1, 0.0])
rows = [[0.0, *x]]
for i in range(1, 3001):
    x = rk4(vdp, x, 0, 0.01)
    if i % 5 == 0:
        rows.append([i * 0.01, *x])
save("vdp_zeit.dat", ["t", "x1", "x2"], rows)

# Einzugsbereich: x1' = -x2, x2' = x1 + (x1^2-1) x2
g = lambda x, t: np.array([-x[1], x[0] + (x[0] ** 2 - 1) * x[1]])
A = np.array([[0.0, -1.0], [1.0, -1.0]])
n = 2
M = np.kron(np.eye(n), A.T) + np.kron(A.T, np.eye(n))
P = np.linalg.solve(M, -np.eye(n).reshape(-1)).reshape(n, n)
P = 0.5 * (P + P.T)
wert("Pa", P[0, 0], "{:.2f}")
wert("Pb", P[0, 1], "{:.2f}")
wert("Pc", P[1, 1], "{:.2f}")
X1, X2 = np.meshgrid(np.linspace(-3, 3, 1201), np.linspace(-3, 3, 1201))
Vv = P[0, 0] * X1 ** 2 + 2 * P[0, 1] * X1 * X2 + P[1, 1] * X2 ** 2
G1, G2 = -X2, X1 + (X1 ** 2 - 1) * X2
Vd = 2 * ((P[0, 0] * X1 + P[0, 1] * X2) * G1 + (P[0, 1] * X1 + P[1, 1] * X2) * G2)
maske = (Vd >= 0) & (X1 ** 2 + X2 ** 2 > 0.01)
cstern = float(np.min(Vv[maske]))
wert("Cstern", cstern, "{:.2f}")
Lc = np.linalg.cholesky(P)
ell = []
for t in np.linspace(0, 2 * math.pi, 120):
    y = math.sqrt(cstern) * np.array([math.cos(t), math.sin(t)])
    ell.append(np.linalg.solve(Lc.T, y))
save("ea_ellipse.dat", ["x", "y"], ell)
x = np.array([2.0, 0.0])
for i in range(4000):
    x = rk4(vdp, x, 0, 0.01)
zyk = [x.copy()]
for i in range(700):
    x = rk4(vdp, x, 0, 0.01)
    if i % 2 == 0:
        zyk.append(x.copy())
save("ea_zyklus.dat", ["x", "y"], zyk)
rows = []
for s in ((1.5, 1.5), (-1.5, -1.5), (0.5, 2.0), (-0.5, -2.0), (2.2, 1.0), (-2.2, -1.0), (2.0, 2.4), (-2.0, -2.4)):
    for p in trajektorie(g, s, 20, box=3.0, stride=2):
        rows.append(p)
    rows.append(None)
save("ea_traj.dat", ["x", "y"], rows)

# Gedämpftes Pendel: theta'' = -sin(theta) - 0.4 theta'
pend = lambda x, t: np.array([x[1], -math.sin(x[0]) - 0.4 * x[1]])
rows = []
for s in ((-3.0, 2.5), (3.0, -2.5), (-2.0, 0.0), (1.0, 2.2), (-1.0, -2.2)):
    for p in trajektorie(pend, s, 25, box=3.6, stride=2):
        rows.append(p)
    rows.append(None)
save("pendel_traj.dat", ["x", "y"], rows)
rows = []
for c in (0.3, 0.8, 1.4, 2.0):
    for zweig in (1, -1):
        for th in np.linspace(-math.pi, math.pi, 241):
            arg = 2 * (c - 1 + math.cos(th))
            rows.append([th, zweig * math.sqrt(arg)] if arg >= 0 else None)
        rows.append(None)
save("pendel_hoehen.dat", ["x", "y"], rows)

# Sliding Mode: x1' = x2, x2' = sin(x1) + 0.5 sin(2t) + u, s = x2 + x1
c, k, phi = 1.0, 2.0, 0.1
sign = lambda s: 1.0 if s > 0 else (-1.0 if s < 0 else 0.0)
sat = lambda s: max(-1.0, min(1.0, s))


def smc_sim(x0, dt, T, glatt):
    x = np.array(x0, float)
    out = []
    t = 0.0
    while t <= T:
        s = x[1] + c * x[0]
        u = -c * x[1] - k * (sat(s / phi) if glatt else sign(s))
        out.append([t, x[0], x[1], s, u])
        f = math.sin(x[0]) + 0.5 * math.sin(2 * t)
        x = x + dt * np.array([x[1], f + u])
        t += dt
    return out


rows = []
for x0 in ((-2.5, 2.0), (2.5, -1.0), (1.0, 2.5), (-1.5, -2.0)):
    for i, r in enumerate(smc_sim(x0, 0.001, 6, False)):
        if i % 20 == 0:
            rows.append([r[1], r[2]])
    rows.append(None)
save("smc_phase.dat", ["x", "y"], rows)
a = smc_sim((-2.5, 2.0), 0.01, 5, False)
b = smc_sim((-2.5, 2.0), 0.01, 5, True)
save("smc_zeit.dat", ["t", "x1", "s", "u", "x1g", "sg", "ug"],
     [[ra[0], ra[1], ra[3], ra[4], rb[1], rb[3], rb[4]] for ra, rb in zip(a, b)])

# Pneumatischer Schlitten mit Schaltventilen: x'' = -delta x' + a u, u = +-1
delta, a_s = 0.5, 1.0


def schlitten(schalt, x0=(2.0, 0.0), dt=0.001, T=14.0):
    x = np.array(x0, float)
    out = []
    for i in range(int(T / dt)):
        u = -1.0 if schalt(x) > 0 else 1.0
        if i % 10 == 0:
            out.append([i * dt, x[0], x[1], u])
        x = x + dt * np.array([x[1], -delta * x[1] + a_s * u])
    return out


sa = schlitten(lambda x: x[0])
sb = schlitten(lambda x: x[0] + 0.8 * x[1])
save("schlitten.dat", ["t", "x1a", "x2a", "ua", "x1b", "x2b", "ub"],
     [[ra[0], ra[1], ra[2], ra[3], rb[1], rb[2], rb[3]] for ra, rb in zip(sa, sb)])

# ---------------------------------------------------------------- Teil III
# Linearer KF, CV-Modell
T = 1.0
F = np.array([[1, T], [0, 1]])
Gm = np.array([[T * T / 2], [T]])
H = np.array([[1.0, 0.0]])
sa, sz = 0.2, 2.0
Q = sa ** 2 * Gm @ Gm.T
R = np.array([[sz ** 2]])


def kf_lauf(rng, Qf, K=50, merken=False):
    x = np.array([0.0, 1.0])
    xs, zs = [], []
    for kk in range(K):
        if kk > 0:
            x = F @ x + (Gm * rng.normal(0, sa)).ravel()
        xs.append(x.copy())
        zs.append(x[0] + rng.normal(0, sz))
    xh = np.array([zs[0], 0.0])
    Pk = np.diag([sz ** 2, 4.0])
    out, nees = [], []
    for kk in range(K):
        if kk > 0:
            xh = F @ xh
            Pk = F @ Pk @ F.T + Qf
            S = H @ Pk @ H.T + R
            Kg = Pk @ H.T @ np.linalg.inv(S)
            xh = xh + (Kg @ (np.array([zs[kk]]) - H @ xh)).ravel()
            Pk = Pk - Kg @ S @ Kg.T
        else:
            Kg = np.array([[1.0], [0.0]])
        e = xh - xs[kk]
        nees.append(float(e @ np.linalg.inv(Pk) @ e))
        out.append([kk, xs[kk][0], zs[kk], xh[0], math.sqrt(Pk[0, 0]), xs[kk][1], xh[1],
                    math.sqrt(Pk[1, 1]), Kg[0, 0], Kg[1, 0]])
    return out, nees


lauf, _ = kf_lauf(np.random.default_rng(3), Q)
save("kf.dat", ["k", "p", "z", "ph", "sp", "v", "vh", "sv", "K1", "K2"], lauf)
wert("KfKinf", lauf[-1][8])
wert("KfSinf", lauf[-1][4])

Mmc = 100
for name, Qf in (("ok", Q), ("opt", Q / 25), ("pess", Q * 25)):
    alle = np.array([kf_lauf(np.random.default_rng(100 + i), Qf)[1] for i in range(Mmc)])
    np.save if False else None
    globals()["anees_" + name] = alle.mean(axis=0) / 2
z = 1.96
a_ = 2 / (9 * 2 * Mmc)
ob = (1 - a_ + z * math.sqrt(a_)) ** 3
un = (1 - a_ - z * math.sqrt(a_)) ** 3
wert("AneesOb", ob)
wert("AneesUn", un)
save("anees.dat", ["k", "ok", "opt", "pess"],
     [[i, anees_ok[i], anees_opt[i], anees_pess[i]] for i in range(1, 50)])

# Unscented Transform vs. Linearisierung (Polar -> kartesisch)
r0, sr, th0, sth = 1.0, 0.02, math.pi / 2, math.radians(15)
mu = np.array([r0, th0])
Sx = np.diag([sr ** 2, sth ** 2])
gfun = lambda v: np.array([v[0] * math.cos(v[1]), v[0] * math.sin(v[1])])
big = mu + rng.standard_normal((200000, 2)) * [sr, sth]
yb = np.stack([big[:, 0] * np.cos(big[:, 1]), big[:, 0] * np.sin(big[:, 1])], axis=1)
mc_m, mc_S = yb.mean(axis=0), np.cov(yb.T)
save("ut_punkte.dat", ["x", "y"], yb[:600])
J = np.array([[math.cos(th0), -r0 * math.sin(th0)], [math.sin(th0), r0 * math.cos(th0)]])
ek_m, ek_S = gfun(mu), J @ Sx @ J.T
al, be, ka = 1.0, 0.0, 1.0  # kappa = 3 - n trifft das 4. Moment der Normalverteilung, daher beta = 0
lam = al ** 2 * (2 + ka) - 2
Ls = np.linalg.cholesky((2 + lam) * Sx)
sig = [mu] + [mu + Ls[:, i] for i in range(2)] + [mu - Ls[:, i] for i in range(2)]
Wm = [lam / (2 + lam)] + [1 / (2 * (2 + lam))] * 4
Wc = [lam / (2 + lam) + 1 - al ** 2 + be] + [1 / (2 * (2 + lam))] * 4
ys = [gfun(s) for s in sig]
ut_m = sum(w * y for w, y in zip(Wm, ys))
ut_S = sum(w * np.outer(y - ut_m, y - ut_m) for w, y in zip(Wc, ys))
save("ut_sigma.dat", ["x", "y"], ys)


def ellipse(m, S, cc=2.0, n=100):
    Lq = np.linalg.cholesky(S)
    return [m + cc * Lq @ np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * math.pi, n)]


for name, (m, S) in {"mc": (mc_m, mc_S), "ekf": (ek_m, ek_S), "ukf": (ut_m, ut_S)}.items():
    save(f"ut_ell_{name}.dat", ["x", "y"], ellipse(m, S))
    wert("Ut" + name.upper() + "my", m[1])
wert("UtLam", lam, "{:.0f}")

# Diskretes Bayes-Filter: Drohne auf einem Rundflug, Felsen in den Abschnitten 2, 3 und 7
felsen = {2, 3, 7}
lik = np.array([0.8 if i in felsen else 0.1 for i in range(10)])
b0 = np.ones(10) / 10
b1 = lik * b0
b1 /= b1.sum()
b2 = np.zeros(10)
for i in range(10):
    for sch, p in ((0, 0.1), (1, 0.8), (2, 0.1)):
        b2[(i + sch) % 10] += p * b1[i]
b3 = lik * b2
b3 /= b3.sum()
save("rundflug.dat", ["i", "b0", "b1", "b2", "b3"], [[i, b0[i], b1[i], b2[i], b3[i]] for i in range(10)])
wert("BgMax", b3[3])

# Partikelfilter auf dem nichtlinearen Benchmark
Np, K = 500, 50
x = 0.1
xs, zs = [], []
for kk in range(1, K + 1):
    x = x / 2 + 25 * x / (1 + x * x) + 8 * math.cos(1.2 * kk) + rng.normal(0, math.sqrt(10))
    xs.append(x)
    zs.append(x * x / 20 + rng.normal(0, 1))
part = rng.normal(0.1, 2, Np)
logw_sis = np.zeros(Np)
part_sis = part.copy()
rows = []
for kk in range(1, K + 1):
    pr = lambda p: p / 2 + 25 * p / (1 + p * p) + 8 * math.cos(1.2 * kk) + rng.normal(0, math.sqrt(10), len(p))
    part = pr(part)
    w = np.exp(-0.5 * (zs[kk - 1] - part ** 2 / 20) ** 2)
    w = w / w.sum() if w.sum() > 0 else np.ones(Np) / Np
    neff_sir = 1 / np.sum(w ** 2)
    est = float(np.sum(w * part))
    lo, hi = np.percentile(part, [5, 95])
    cdf = np.cumsum(w)
    us = (np.arange(Np) + rng.random()) / Np
    part = part[np.minimum(np.searchsorted(cdf, us), Np - 1)]
    part_sis = pr(part_sis)
    logw_sis += -0.5 * (zs[kk - 1] - part_sis ** 2 / 20) ** 2
    ws = np.exp(logw_sis - logw_sis.max())
    ws /= ws.sum()
    rows.append([kk, xs[kk - 1], est, np.percentile(part, 5), np.percentile(part, 95), neff_sir, 1 / np.sum(ws ** 2)])
save("pf.dat", ["k", "x", "est", "lo", "hi", "neffsir", "neffsis"], rows)

# SPRT / Track-Score
kappa, pd = 2.0, 0.9
lnA = math.log(0.05 / 0.99)
lnB = math.log(0.95 / 0.01)
wert("LnA", lnA, "{:.2f}")
wert("LnB", lnB, "{:.2f}")
for name, wahr in (("wahr", True), ("falsch", False)):
    rows = []
    r2 = np.random.default_rng(11 if wahr else 12)
    for lauf_i in range(4):
        Lsc = 0.0
        rows.append([0, 0.0])
        for kk in range(1, 25):
            if wahr:
                det = r2.random() < pd
                d2 = r2.chisquare(2)
            else:
                det = r2.random() < 0.4
                d2 = r2.uniform(0, 9.21)
            Lsc += (kappa - d2 / 2) if det else math.log(1 - pd)
            rows.append([kk, Lsc])
            if Lsc < lnA or Lsc > lnB:
                break
        rows.append(None)
    save(f"sprt_{name}.dat", ["k", "L"], rows)

# RANSAC Egomotion
vx, vy = 10.0, 1.5
th = np.radians(rng.uniform(-60, 60, 40))
vr = -(vx * np.cos(th) + vy * np.sin(th)) + rng.normal(0, 0.15, 40)
tho = np.radians(rng.uniform(-60, 60, 10))
vro = -(vx * np.cos(tho) + vy * np.sin(tho)) + rng.uniform(3, 9, 10) * rng.choice([-1, 1], 10)
TH = np.concatenate([th, tho])
VR = np.concatenate([vr, vro])
Hm = -np.stack([np.cos(TH), np.sin(TH)], axis=1)
ls = np.linalg.lstsq(Hm, VR, rcond=None)[0]
best, best_in = None, None
for it in range(200):
    idx = rng.choice(len(TH), 2, replace=False)
    try:
        m = np.linalg.solve(Hm[idx], VR[idx])
    except np.linalg.LinAlgError:
        continue
    inl = np.abs(Hm @ m - VR) < 0.5
    if best_in is None or inl.sum() > best_in.sum():
        best_in, best = inl, m
rs = np.linalg.lstsq(Hm[best_in], VR[best_in], rcond=None)[0]
save("ransac_punkte.dat", ["th", "vr", "inl"], [[math.degrees(a), b, int(c)] for a, b, c in zip(TH, VR, best_in)])
wert("RsLsx", ls[0], "{:.2f}")
wert("RsLsy", ls[1], "{:.2f}")
wert("RsRx", rs[0], "{:.2f}")
wert("RsRy", rs[1], "{:.2f}")
wert("RsInl", int(best_in.sum()), "{:d}")

# ---------------------------------------------------------------- Teil IV
# Weg zur Ladestation: 4x4 Felder, zufällige Policy (iterative Policy Evaluation)
def ladestation_eval(iters):
    V = np.zeros((4, 4))
    for _ in range(iters):
        Vn = np.zeros((4, 4))
        for i in range(4):
            for j in range(4):
                if (i, j) in ((0, 0), (3, 3)):
                    continue
                s = 0.0
                for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ii, jj = min(max(i + di, 0), 3), min(max(j + dj, 0), 3)
                    s += 0.25 * (-1 + V[ii, jj])
                Vn[i, j] = s
        V = Vn
    return V


with open(os.path.join(OUT, "ladestation.tex"), "w") as f:
    for name, it in (("Eins", 1), ("Zwei", 2), ("Drei", 3), ("Unendl", 1000)):
        V = ladestation_eval(it)
        zeilen = []
        for i in range(4):
            zeilen.append(" & ".join(f"{V[i, j]:.1f}".replace("-0.0", "0.0") for j in range(4)))
        f.write("\\def\\lade%s{%s}\n" % (name, " \\\\ ".join(zeilen)))

# Flug entlang einer Felswand: SARSA vs. Q-Learning
HH, WW = 4, 12
ACT = ((-1, 0), (1, 0), (0, -1), (0, 1))


def felswand_step(s, a):
    i, j = s
    i, j = min(max(i + ACT[a][0], 0), HH - 1), min(max(j + ACT[a][1], 0), WW - 1)
    if i == HH - 1 and 0 < j < WW - 1:
        return (HH - 1, 0), -100, False
    return (i, j), -1, (i, j) == (HH - 1, WW - 1)


def felswand_lauf(algo, r, n_ep=500, eps=0.1, alpha=0.5):
    Qt = np.zeros((HH, WW, 4))
    sums = []

    def wahl(s):
        if r.random() < eps:
            return int(r.integers(4))
        q = Qt[s]
        return int(r.choice(np.flatnonzero(q == q.max())))

    for _ in range(n_ep):
        s = (HH - 1, 0)
        a = wahl(s)
        tot = 0
        for _ in range(1000):
            s2, rew, fertig = felswand_step(s, a)
            tot += rew
            a2 = wahl(s2)
            ziel = rew + (0 if fertig else (Qt[s2][a2] if algo == "sarsa" else Qt[s2].max()))
            Qt[s][a] += alpha * (ziel - Qt[s][a])
            s, a = s2, a2
            if fertig:
                break
        sums.append(max(tot, -100))
    return np.array(sums)


runs = 30
sar = np.mean([felswand_lauf("sarsa", np.random.default_rng(i)) for i in range(runs)], axis=0)
qle = np.mean([felswand_lauf("q", np.random.default_rng(1000 + i)) for i in range(runs)], axis=0)
glatt = lambda y: np.convolve(np.pad(y, (5, 4), mode="edge"), np.ones(10) / 10, mode="valid")
save("felswand.dat", ["ep", "sarsa", "q"], [[i + 1, a_, b_] for i, (a_, b_) in enumerate(zip(glatt(sar), glatt(qle)))])
wert("FelswandSarsa", sar[-100:].mean(), "{:.1f}")
wert("FelswandQ", qle[-100:].mean(), "{:.1f}")

# Suche in einer Schlucht: TD(0) vs. MC
wahr = np.arange(1, 6) / 6


def schlucht_lauf(methode, alpha, r, n_ep=100):
    V = np.full(5, 0.5)
    fehler = []
    for _ in range(n_ep):
        s = 2
        besucht = []
        while True:
            s2 = s + (1 if r.random() < 0.5 else -1)
            rew = 1.0 if s2 == 5 else 0.0
            ende = s2 in (-1, 5)
            besucht.append(s)
            if methode == "td":
                V[s] += alpha * (rew + (0 if ende else V[s2]) - V[s])
            if ende:
                break
            s = s2
        if methode == "mc":
            G = 1.0 if s2 == 5 else 0.0
            for st in besucht:
                V[st] += alpha * (G - V[st])
        fehler.append(math.sqrt(np.mean((V - wahr) ** 2)))
    return np.array(fehler)


kurven = {}
for m, al in (("td", 0.05), ("td", 0.15), ("mc", 0.01), ("mc", 0.03)):
    kurven[f"{m}{al}"] = np.mean([schlucht_lauf(m, al, np.random.default_rng(i)) for i in range(100)], axis=0)
save("schlucht.dat", ["ep", "td05", "td15", "mc01", "mc03"],
     [[i + 1, kurven["td0.05"][i], kurven["td0.15"][i], kurven["mc0.01"][i], kurven["mc0.03"][i]] for i in range(100)])

# Softmax-Policy für Q = (1, 2, 1.5)
Qv = np.array([1.0, 2.0, 1.5])
rows = []
for i in range(3):
    row = [i + 1]
    for tau in (0.2, 1.0, 5.0):
        e = np.exp(Qv / tau)
        row.append((e / e.sum())[i])
    rows.append(row)
save("softmax.dat", ["a", "t02", "t1", "t5"], rows)

# ---------------------------------------------------------------- Titelbild
# Van-der-Pol mit Rauschen, das mit der Zeit abklingt: Aus einer Wolke unsicherer Startwerte
# (Signale) laufen viele Bahnen auf denselben Grenzzyklus; eine davon ist hervorgehoben.
vdp_t = lambda x, t: np.array([x[1], -x[0] + 0.6 * (1 - x[0] ** 2) * x[1]])


def titelbahn(x, T, sigma, r, dt=0.01, stride=4):
    x, n, m, bahn = np.array(x, float), np.zeros(2), np.zeros(2), []
    for i in range(int(T / dt) + 1):
        if i % stride == 0:
            bahn.append(x + sigma * math.exp(-i * dt / 3.5) * m)
        x = rk4(vdp_t, x, 0, dt)
        n = n * (1 - dt / 0.12) + math.sqrt(dt) * r.normal(size=2)
        m = m + dt / 0.06 * (n - m)  # zweiter Tiefpass: glatter Verlauf ohne Zacken
    return bahn


r_titel = np.random.default_rng(4)
bahnen, punkte = [], []
for _ in range(34):
    b = titelbahn(r_titel.normal(size=2) * 0.42, 13, 0.3, r_titel)
    punkte.append(b[0])
    bahnen += [*b, None]
save("titel_bahnen.dat", ["x", "y"], bahnen)
save("titel_punkte.dat", ["x", "y"], punkte)
aussen = []
for s in ((-3.3, 3.8), (-4.8, 3.2), (0.3, 3.9), (1.6, 4.0), (4.2, -3.4), (4.8, -1.6)):
    aussen += [*titelbahn(s, 7, 0.0, r_titel), None]
save("titel_aussen.dat", ["x", "y"], aussen)
save("titel_wahl.dat", ["x", "y"], titelbahn((0.02, 0.01), 22, 0.0, r_titel))
# genau ein Umlauf des Grenzzyklus, von Nulldurchgang zu Nulldurchgang (x2 fällt durch 0)
lang = titelbahn((2.0, 0.0), 60, 0.0, r_titel, stride=2)
null = [i for i in range(1, len(lang)) if lang[i - 1][1] > 0 >= lang[i][1]]
zyklus = lang[null[-2]:null[-1]]
save("titel_zyklus.dat", ["x", "y"], zyklus)

with open(os.path.join(OUT, "werte.tex"), "w") as f:
    f.write("% automatisch erzeugt von daten.py\n" + "\n".join(WERTE) + "\n")
print("fertig:", len(os.listdir(OUT)), "Dateien")
