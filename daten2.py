#!/usr/bin/env python3
"""Daten für Teil V-VII (Optimale Regelung, Adaptive Regelung, Signalverarbeitung).

    python3 daten2.py
"""
import math
import os

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(21)
WERTE = []


def wert(name, value, fmt="{:.3f}"):
    WERTE.append("\\def\\w%s{%s}" % (name, fmt.format(value)))


def save(name, header, rows):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(" ".join(header) + "\n")
        for r in rows:
            if r is None:
                f.write(" ".join(["nan"] * len(header)) + "\n")
            else:
                f.write(" ".join(f"{float(v):.6g}" for v in r) + "\n")


# ================================================================ Teil V
# Numerische Integration: x' = -2x + sin(t)... Testgleichung x' = lambda x, lambda=-3
lam = -3.0
rows = []
for h, name in ((0.1, "a"), (0.5, "b"), (0.7, "c")):
    pass
T = 4.0
def euler(h):
    x, t, out = 1.0, 0.0, [[0.0, 1.0]]
    while t < T - 1e-9:
        x = x + h * lam * x
        t += h
        out.append([t, x])
    return out
def rk4(h):
    f = lambda x: lam * x
    x, t, out = 1.0, 0.0, [[0.0, 1.0]]
    while t < T - 1e-9:
        k1 = f(x); k2 = f(x + h / 2 * k1); k3 = f(x + h / 2 * k2); k4 = f(x + h * k3)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += h
        out.append([t, x])
    return out
def euler_impl(h):
    x, t, out = 1.0, 0.0, [[0.0, 1.0]]
    while t < T - 1e-9:
        x = x / (1 - h * lam)
        t += h
        out.append([t, x])
    return out
save("int_euler02.dat", ["t", "x"], euler(0.2))
save("int_euler06.dat", ["t", "x"], euler(0.6))
save("int_euler07.dat", ["t", "x"], euler(0.7))
save("int_impl06.dat", ["t", "x"], euler_impl(0.6))
save("int_rk406.dat", ["t", "x"], rk4(0.6))

# Konvergenzordnung: Fehler bei t=1 über h
rows = []
for h in [0.4, 0.2, 0.1, 0.05, 0.025, 0.0125, 0.00625]:
    n = int(round(1 / h))
    xe, xr = 1.0, 1.0
    f = lambda x: lam * x
    for _ in range(n):
        xe = xe + h * f(xe)
        k1 = f(xr); k2 = f(xr + h / 2 * k1); k3 = f(xr + h / 2 * k2); k4 = f(xr + h * k3)
        xr = xr + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    ex = math.exp(lam)
    rows.append([h, abs(xe - ex), abs(xr - ex)])
save("int_ordnung.dat", ["h", "euler", "rk4"], rows)

# Newton: f(x) = x^3 - 2x - 5 (Wallis), exakt vs. Newton-Typ mit fester Ableitung
f = lambda x: x ** 3 - 2 * x - 5
fp = lambda x: 3 * x ** 2 - 2
xs = 2.0945514815423265
rows = []
xn, xt = 3.0, 3.0
M = fp(3.0)
for k in range(9):
    rows.append([k, max(abs(xn - xs), 1e-16), max(abs(xt - xs), 1e-16)])
    if abs(xn - xs) > 1e-15:
        xn = xn - f(xn) / fp(xn)
    xt = xt - f(xt) / M
save("newton.dat", ["k", "exakt", "typ"], rows)
wert("NewtonM", M, "{:.0f}")
wert("NewtonKontr", abs(1 - fp(xs) / M), "{:.2f}")

# Gradientenabstieg vs. Newton auf f = 0.5 (x1^2 + 10 x2^2)
Hm = np.diag([1.0, 10.0])
x = np.array([9.0, 1.5])
pfad = [x.copy()]
for k in range(40):
    g = Hm @ x
    x = x - 0.18 * g
    pfad.append(x.copy())
save("opt_gradient.dat", ["x", "y"], pfad)
save("opt_newton.dat", ["x", "y"], [[9.0, 1.5], [0.0, 0.0]])
rows = []
for c in (0.5, 2, 8, 20, 45):
    for t in np.linspace(0, 2 * math.pi, 120):
        rows.append([math.sqrt(2 * c) * math.cos(t), math.sqrt(2 * c / 10) * math.sin(t)])
    rows.append(None)
save("opt_hoehen.dat", ["x", "y"], rows)

# Innere-Punkte / Barriere: min (x-2)^2 s.t. x <= 1, Barriere -tau ln(1-x)
rows = []
for xv in np.linspace(-0.5, 0.999, 300):
    row = [xv, (xv - 2) ** 2]
    for tau in (1.0, 0.3, 0.05):
        row.append((xv - 2) ** 2 - tau * math.log(1 - xv))
    rows.append(row)
save("barriere.dat", ["x", "f", "t1", "t03", "t005"], rows)
for tau, nm in ((1.0, "A"), (0.3, "B"), (0.05, "C")):
    # Minimum: 2(x-2) + tau/(1-x) = 0  -> 2(x-2)(1-x) + tau = 0 -> -2x^2 +6x -4 + tau = 0
    a, b, c = -2.0, 6.0, -4.0 + tau
    r = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    r2 = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
    xm = r if r < 1 else r2
    wert("Barr" + nm, xm, "{:.3f}")

# Lineares MPC vs. gesättigter LQR: Doppelintegrator, |u| <= 1
dt = 0.1
A = np.array([[1, dt], [0, 1]])
B = np.array([[dt * dt / 2], [dt]])
Q = np.diag([1.0, 0.1])
R = np.array([[0.01]])
P = Q.copy()
for _ in range(2000):
    K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
    P = Q + A.T @ P @ (A - B @ K)
K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
wert("LqrKa", K[0, 0], "{:.1f}")
wert("LqrKb", K[0, 1], "{:.1f}")
Nh = 30


def mpc_u(x0):
    # verdichtetes QP: X = Sx x0 + Su U, min U' H U + 2 f' U, |u| <= 1
    nx = 2
    Sx = np.zeros((nx * Nh, nx))
    Su = np.zeros((nx * Nh, Nh))
    Ak = np.eye(2)
    for i in range(Nh):
        Ak = A @ Ak
        Sx[i * nx:(i + 1) * nx] = Ak
        for j in range(i + 1):
            Su[i * nx:(i + 1) * nx, j:j + 1] = np.linalg.matrix_power(A, i - j) @ B
    Qb = np.kron(np.eye(Nh), Q)
    Qb[-2:, -2:] = P
    H = Su.T @ Qb @ Su + R[0, 0] * np.eye(Nh)
    fv = Su.T @ Qb @ Sx @ x0
    U = np.zeros(Nh)
    L = np.linalg.eigvalsh(H).max()
    y, tk = U.copy(), 1.0
    for _ in range(600):  # FISTA mit Projektion auf die Box
        Un = np.clip(y - (H @ y + fv) / L, -1, 1)
        tn = (1 + math.sqrt(1 + 4 * tk * tk)) / 2
        y = Un + (tk - 1) / tn * (Un - U)
        U, tk = Un, tn
    return U[0]


rows = []
xm_ = np.array([-4.0, 0.0])
xl = np.array([-4.0, 0.0])
for k in range(81):
    um = mpc_u(xm_)
    ul = float(np.clip(-(K @ xl)[0], -1, 1))
    rows.append([k * dt, xm_[0], xm_[1], um, xl[0], xl[1], ul])
    xm_ = A @ xm_ + B[:, 0] * um
    xl = A @ xl + B[:, 0] * ul
save("mpc.dat", ["t", "x1m", "x2m", "um", "x1l", "x2l", "ul"], rows)

# MPPI: Doppelintegrator x'' = u, |u|<=2, Ziel x=1 in Ruhe, Hindernis keins; Stichproben-Rollouts
dt2, Hh, Ks, lam_ = 0.05, 30, 64, 1.0
def rollout_cost(x0, U):
    x = x0.copy(); J = 0.0; traj = [x.copy()]
    for u in U:
        x = x + dt2 * np.array([x[1], u])
        J += 10 * (x[0] - 1) ** 2 + 1 * x[1] ** 2 + 0.01 * u * u
        traj.append(x.copy())
    return J, traj
x0 = np.array([0.0, 0.0])
Unom = np.zeros(Hh)
proben = []
for it in range(1):
    eps = rng.normal(0, 1.5, (Ks, Hh))
    Us = np.clip(Unom + eps, -2, 2)
    Js, trajs = [], []
    for i in range(Ks):
        J, tr = rollout_cost(x0, Us[i])
        Js.append(J); trajs.append(tr)
    Js = np.array(Js)
    w = np.exp(-(Js - Js.min()) / lam_ * 0.02)
    w /= w.sum()
    Unew = Unom + (w[:, None] * (Us - Unom)).sum(axis=0)
    rows = []
    for i in range(Ks):
        for kk, p in enumerate(trajs[i]):
            rows.append([kk * dt2, p[0]])
        rows.append(None)
    save("mppi_proben.dat", ["t", "x"], rows)
    _, trm = rollout_cost(x0, Unew)
    save("mppi_mittel.dat", ["t", "x"], [[kk * dt2, p[0]] for kk, p in enumerate(trm)])
    save("mppi_gewichte.dat", ["J", "w"], sorted(zip(Js, w)))

# ================================================================ Teil VI
# RLS mit Vergessensfaktor: y(k) = a y(k-1) + b u(k-1) + e, Sprung von b
N = 400
u = rng.choice([-1.0, 1.0], N)
a_true = np.full(N, 0.8)
b_true = np.where(np.arange(N) < 200, 0.5, 1.0)
y = np.zeros(N)
for k in range(1, N):
    y[k] = a_true[k] * y[k - 1] + b_true[k] * u[k - 1] + rng.normal(0, 0.05)
rows = []
res = {}
for lamf in (1.0, 0.95):
    th = np.zeros(2)
    Pm = 1000 * np.eye(2)
    out = []
    for k in range(1, N):
        phi = np.array([y[k - 1], u[k - 1]])
        Kk = Pm @ phi / (lamf + phi @ Pm @ phi)
        th = th + Kk * (y[k] - phi @ th)
        Pm = (Pm - np.outer(Kk, phi) @ Pm) / lamf
        out.append(th.copy())
    res[lamf] = out
save("rls.dat", ["k", "a1", "b1", "a95", "b95", "btrue"],
     [[k, res[1.0][k - 1][0], res[1.0][k - 1][1], res[0.95][k - 1][0], res[0.95][k - 1][1], b_true[k]] for k in range(1, N)])

# MRAC: Strecke y' = -a y + b u (b unbekannt, a=1), Referenz ym' = -ym + r, u = theta r
# MIT-Regel: theta' = -gamma e ym  (wegen de/dtheta = (b/b0) ym)
def mrac(gamma, regel, T=60, dt=0.002):
    bp = 2.0
    yv = ym = th = 0.0
    out = []
    t = 0.0
    i = 0
    while t <= T:
        r = 1.0 if (t % 20) < 10 else -1.0
        uu = th * r
        e = yv - ym
        if i % 25 == 0:
            out.append([t, yv, ym, th])
        if regel == "mit":
            dth = -gamma * e * ym
        else:  # Lyapunov
            dth = -gamma * e * r
        yv += dt * (-yv + bp * uu)
        ym += dt * (-ym + r)
        th += dt * dth
        t += dt
        i += 1
    return out
m1 = mrac(0.5, "mit")
m2 = mrac(5.0, "mit")
m3 = mrac(2.0, "lyap")
save("mrac.dat", ["t", "y1", "ym", "th1", "y2", "th2", "y3", "th3"],
     [[a_[0], a_[1], a_[2], a_[3], b_[1], b_[3], c_[1], c_[3]] for a_, b_, c_ in zip(m1, m2, m3)])

# Flachheit: Polynom 5. Ordnung für Übergang y: 0 -> 1 in T=2
T5 = 2.0
rows = []
for t in np.linspace(0, T5, 101):
    s = t / T5
    yv = 10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5
    yd = (30 * s ** 2 - 60 * s ** 3 + 30 * s ** 4) / T5
    ydd = (60 * s - 180 * s ** 2 + 120 * s ** 3) / T5 ** 2
    uu = ydd + yv ** 3  # System x1'=x2, x2'=-x1^3+u
    rows.append([t, yv, yd, ydd, uu])
save("flach.dat", ["t", "y", "yd", "ydd", "u"], rows)

# ================================================================ Teil VII
# LMS-Systemidentifikation: unbekanntes FIR h (4 Taps), Eingang weiß bzw. gefärbt
h = np.array([1.0, 0.5, -0.3, 0.1])
Nn = 2000
def lms_run(mu, farbig, normiert=False, r=None):
    r = r or np.random.default_rng(5)
    w = r.normal(0, 1, Nn + 10)
    x = w.copy()
    if farbig:
        for k in range(1, len(x)):
            x[k] = 0.9 * x[k - 1] + w[k] * math.sqrt(1 - 0.81)
    b = np.zeros(4)
    D = []
    for k in range(4, Nn):
        xv = x[k:k - 4:-1] if k >= 4 else None
        xv = np.array([x[k], x[k - 1], x[k - 2], x[k - 3]])
        yv = h @ xv + r.normal(0, 0.01)
        e = yv - b @ xv
        if normiert:
            b = b + mu * e * xv / (xv @ xv + 1e-6)
        else:
            b = b + mu * e * xv
        D.append(10 * math.log10(np.sum((h - b) ** 2) / np.sum(h ** 2) + 1e-12))
    return D
d1 = lms_run(0.01, False)
d2 = lms_run(0.05, False)
d3 = lms_run(0.05, True)
d4 = lms_run(0.5, True, normiert=True)
save("lms.dat", ["k", "w001", "w005", "f005", "nlms"],
     [[k + 4, d1[k], d2[k], d3[k], d4[k]] for k in range(0, len(d1), 5)])

# Echokompensation: NLMS mit lokaler Störung, alpha = 1 vs 0.3 vs optimal
L = 64
r2 = np.random.default_rng(9)
hecho = r2.normal(0, 1, L) * np.exp(-np.arange(L) / 10)
Ne = 6000
xs_ = r2.normal(0, 1, Ne + L)
noise = r2.normal(0, 0.3, Ne + L)
def echo(alpha_fun):
    bh = np.zeros(L)
    D = []
    for k in range(L, Ne + L):
        xv = xs_[k:k - L:-1]
        eps_ = (hecho - bh) @ xv
        yv = hecho @ xv + noise[k]
        e = yv - bh @ xv
        al = alpha_fun(eps_, e)
        bh = bh + al * e * xv / (xv @ xv + 1e-6)
        D.append(10 * math.log10(np.sum((hecho - bh) ** 2) / np.sum(hecho ** 2)))
    return D
e1 = echo(lambda eps_, e: 1.0)
e2 = echo(lambda eps_, e: 0.2)
# optimal (Orakel): E{eps^2}/E{e^2}, hier mit gleitenden Mittelwerten
class Glatt:
    def __init__(s):
        s.pe, s.pee = 1.0, 1.0
    def __call__(s, eps_, e):
        s.pe = 0.98 * s.pe + 0.02 * eps_ ** 2
        s.pee = 0.98 * s.pee + 0.02 * e ** 2
        return min(1.0, s.pe / s.pee)
e3 = echo(Glatt())
save("echo.dat", ["k", "a1", "a02", "aopt"], [[k, e1[k], e2[k], e3[k]] for k in range(0, Ne, 20)])

# Array: ULA M=8, d = lambda/2; DAS-Richtdiagramm, MVDR mit Störer, MUSIC
M = 8
def a_vec(theta_deg, d=0.5):
    th = math.radians(theta_deg)
    return np.exp(-1j * 2 * math.pi * d * np.arange(M) * math.sin(th))
thetas = np.linspace(-90, 90, 721)
w_das = a_vec(0) / M
th0, thi = 0.0, 35.0
Rxx = 1.0 * np.outer(a_vec(th0), a_vec(th0).conj()) + 10.0 * np.outer(a_vec(thi), a_vec(thi).conj()) + 0.1 * np.eye(M)
Ri = np.linalg.inv(Rxx)
w_mvdr = Ri @ a_vec(th0) / (a_vec(th0).conj() @ Ri @ a_vec(th0))
w_das_alias = a_vec(0, d=1.0) / M
rows = []
for t in thetas:
    rows.append([t,
                 20 * math.log10(abs(w_das.conj() @ a_vec(t)) + 1e-6),
                 20 * math.log10(abs(w_mvdr.conj() @ a_vec(t)) + 1e-6),
                 20 * math.log10(abs(w_das_alias.conj() @ a_vec(t, d=1.0)) + 1e-6)])
save("beam.dat", ["th", "das", "mvdr", "alias"], rows)
# MUSIC mit zwei Quellen bei -10 und 5 Grad, 100 Snapshots
src = [-10.0, 5.0]
Asrc = np.stack([a_vec(s) for s in src], axis=1)
Nsn = 100
S = (rng.normal(size=(2, Nsn)) + 1j * rng.normal(size=(2, Nsn))) / math.sqrt(2)
Nz = 0.3 * (rng.normal(size=(M, Nsn)) + 1j * rng.normal(size=(M, Nsn))) / math.sqrt(2)
X = Asrc @ S + Nz
Rh = X @ X.conj().T / Nsn
ev, U = np.linalg.eigh(Rh)
Un = U[:, :M - 2]
rows = []
for t in np.linspace(-40, 40, 801):
    av = a_vec(t)
    pm = 1 / np.real(av.conj() @ Un @ Un.conj().T @ av)
    pd = np.real(av.conj() @ Rh @ av) / M ** 2
    rows.append([t, pm, pd])
rows = np.array(rows)
rows[:, 1] = 10 * np.log10(rows[:, 1] / rows[:, 1].max())
rows[:, 2] = 10 * np.log10(rows[:, 2] / rows[:, 2].max())
save("music.dat", ["th", "music", "das"], rows)
save("eigenwerte.dat", ["i", "ev"], [[i + 1, v] for i, v in enumerate(sorted(ev, reverse=True))])

with open(os.path.join(OUT, "werte2.tex"), "w") as f:
    f.write("% automatisch erzeugt von daten2.py\n" + "\n".join(WERTE) + "\n")
print("fertig")
