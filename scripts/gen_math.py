"""Quatro paineis de matematica em movimento, todos calculados de verdade com numpy:
descida do gradiente numa superficie 3D, regressao linear ajustada por gradiente, K-Means e o
teorema central do limite. Uso: python scripts/gen_math.py [pasta_saida]
"""
import math
import sys
from pathlib import Path

import numpy as np

from common import *

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ROOT / "assets"
T = 24
W, H = 445, 300


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def hexc(c):
    return "#%02x%02x%02x" % c


# ------------------------------------------------------------------ 1. descida do gradiente em 3D
def f(x, y):
    return 0.25 * x * x + 0.6 * y * y + 0.18 * math.sin(2 * x) * math.sin(2 * y) + 0.9


def grad(x, y):
    return (0.5 * x + 0.36 * math.cos(2 * x) * math.sin(2 * y), 1.2 * y + 0.36 * math.sin(2 * x) * math.cos(2 * y))


def gradient_descent():
    x, y = -2.2, 1.7
    pts = [(x, y, f(x, y))]
    for _ in range(46):
        gx, gy = grad(x, y)
        x, y = x - 0.22 * gx, y - 0.22 * gy
        pts.append((x, y, f(x, y)))
    return pts


def gradient3d():
    n, R = 17, 2.6
    xs = np.linspace(-R, R, n)
    kx, ky, kz = 1.0, 0.5, 0.62
    def proj(x, y, z):
        return ((x - y) * kx, (x + y) * ky - z * kz)
    quads = []
    zs = [[f(a, b) for b in xs] for a in xs]
    zmin, zmax = min(map(min, zs)), max(map(max, zs))
    for i in range(n - 1):
        for j in range(n - 1):
            q = [proj(xs[i + di], xs[j + dj], zs[i + di][j + dj]) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            zz = np.mean([zs[i][j], zs[i + 1][j], zs[i + 1][j + 1], zs[i][j + 1]])
            quads.append((i + j, q, (zz - zmin) / (zmax - zmin)))
    quads.sort(key=lambda t: t[0])
    path = gradient_descent()
    pp = [proj(a, b, c + 0.06) for a, b, c in path]
    allp = [p for _, q, _ in quads for p in q] + pp
    x0, x1 = min(p[0] for p in allp), max(p[0] for p in allp)
    y0, y1 = min(p[1] for p in allp), max(p[1] for p in allp)
    bx, by, bw, bh = 24, 66, 270, 214
    s = min(bw / (x1 - x0), bh / (y1 - y0))
    tx = lambda p: (bx + (p[0] - x0) * s + (bw - (x1 - x0) * s) / 2, by + (p[1] - y0) * s + (bh - (y1 - y0) * s) / 2)
    inner = []
    lo, mid, hi = (14, 116, 144), (109, 90, 205), (255, 123, 114)
    for _, q, t in quads:
        col = lerp(lo, mid, t * 2) if t < .5 else lerp(mid, hi, (t - .5) * 2)
        pts = " ".join(f"{tx(p)[0]:.1f},{tx(p)[1]:.1f}" for p in q)
        inner.append(f'<polygon points="{pts}" fill="{hexc(col)}" fill-opacity=".92" stroke="#0a1328" stroke-opacity=".55" stroke-width=".6"/>')
    P = [tx(p) for p in pp]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in P)
    seg = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)]
    cum = np.cumsum([0] + seg) / sum(seg)
    t0, t1 = 0.06, 0.66
    kt = f"0;{t0};{t1};0.95;1"
    inner.append(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" filter="url(#glowgd)">'
                 f'<animate attributeName="stroke-dashoffset" values="1;1;0;0;1" keyTimes="{kt}" dur="{T}s" repeatCount="indefinite"/></path>')
    inner.append(f'<circle r="5.5" fill="{AM}" filter="url(#glowgd)"><animateMotion path="{d}" dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1;0" keyTimes="{kt}" calcMode="linear"/></circle>')
    # leitura ao lado
    checks = [0, 2, 4, 7, 11, 16, 23, 32, 46]
    times = [t0 + (t1 - t0) * float(cum[c]) for c in checks]
    losses = [path[c][2] for c in checks]
    lmax = losses[0]
    for k, c in enumerate(checks):
        g = (MONO.path("PASSO", 10, 312, 98, MUT, track=1.6) + ORB9.path(str(c), 22, 312, 126, "#ffffff") +
             MONO.path("PERDA", 10, 312, 160, MUT, track=1.6) + ORB9.path(f"{losses[k]:.3f}".replace(".", ","), 22, 312, 188, CO if k < len(checks) - 1 else LI, max_w=110))
        inner.append(window_group(g, k, len(checks), T, times=times))
    inner.append(f'<rect x="312" y="206" width="110" height="8" rx="4" fill="{LINE}"/>')
    ws = [(losses[k] - losses[-1]) / (lmax - losses[-1]) * 110 for k in range(len(checks))]
    inner.append(f'<rect x="312" y="206" width="110" height="8" rx="4" fill="{CO}">' + seq_anim("width", [f"{max(w_, 2):.1f}" for w_ in ws], T, times[0], times[-1]).replace('values="', 'values="', 1) + '</rect>')
    inner.append(MONO.path("w ← w − 0,22 · ∇L", 9.5, 312, 238, DIM, track=.4).replace("∇", "").replace("←", "")) if False else None
    inner.append(MONO.path("passo = 0,22 · gradiente", 9.5, 312, 238, DIM, track=.3, max_w=120))
    panel(W, H, "DESCIDA DO GRADIENTE", "a bola desce a superfície de perda até o mínimo", inner, "gradient", f"Descida do gradiente em superfície 3D: perda de {losses[0]:.2f} para {losses[-1]:.2f} em {checks[-1]} passos", OUT)


# ------------------------------------------------------------------ 2. regressao linear por gradiente
def regression():
    rng = np.random.default_rng(5)
    n = 38
    x = rng.uniform(0, 10, n)
    y = 2.1 * x + 3 + rng.normal(0, 2.2, n)
    w, b, lr = 0.0, 0.0, 0.012
    states = []
    for it in range(220):
        pred = w * x + b
        gw, gb = (2 * (pred - y) * x).mean(), (2 * (pred - y)).mean()
        if it % 12 == 0 or it == 219:
            states.append((it, w, b, float(((pred - y) ** 2).mean())))
        w, b = w - lr * gw, b - lr * gb * 2.5
    ss_res = ((w * x + b - y) ** 2).sum(); ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot
    bx, by, bw, bh = 34, 70, 250, 190
    ymax = max(y.max(), 10 * w + b) * 1.08
    px = lambda v: bx + bw * v / 10
    py = lambda v: by + bh - bh * v / ymax
    inner = [f'<line x1="{bx}" y1="{by + bh}" x2="{bx + bw}" y2="{by + bh}" stroke="{MUT}" stroke-opacity=".6"/><line x1="{bx}" y1="{by}" x2="{bx}" y2="{by + bh}" stroke="{MUT}" stroke-opacity=".6"/>']
    for k in range(1, 4):
        inner.append(f'<line x1="{bx}" y1="{by + bh * k / 4:.0f}" x2="{bx + bw}" y2="{by + bh * k / 4:.0f}" stroke="{LINE}"/>')
    ns = len(states)
    for xi, yi in zip(x, y):
        ys = [f"{py(w_ * xi + b_):.1f}" for _, w_, b_, _ in states]
        inner.append(f'<line x1="{px(xi):.1f}" y1="{py(yi):.1f}" x2="{px(xi):.1f}" y2="{py(yi):.1f}" stroke="{CO}" stroke-opacity=".45" stroke-width="1.2">' + seq_anim("y2", ys, T, .06, .7) + "</line>")
    for xi, yi in zip(x, y):
        inner.append(f'<circle cx="{px(xi):.1f}" cy="{py(yi):.1f}" r="3.4" fill="{CY}" fill-opacity=".9"/>')
    y1s = [f"{py(b_):.1f}" for _, w_, b_, _ in states]
    y2s = [f"{py(10 * w_ + b_):.1f}" for _, w_, b_, _ in states]
    inner.append(f'<line x1="{px(0)}" y1="{y1s[0]}" x2="{px(10)}" y2="{y2s[0]}" stroke="{AM}" stroke-width="2.8" stroke-linecap="round" filter="url(#glowregression)">' + seq_anim("y1", y1s, T, .06, .7) + seq_anim("y2", y2s, T, .06, .7) + "</line>")
    times = [.06 + (.7 - .06) * k / (ns - 1) for k in range(ns)]
    mmax = states[0][3]
    for k, (it, w_, b_, mse) in enumerate(states):
        g = (MONO.path("ITERAÇÃO", 10, 304, 96, MUT, track=1.4) + ORB9.path(str(it), 20, 304, 122, "#ffffff") +
             MONO.path("ERRO QUADRÁTICO", 10, 304, 154, MUT, track=1.0, max_w=124) + ORB9.path(f"{mse:.1f}".replace(".", ","), 20, 304, 180, CO if k < ns - 1 else LI) +
             MONO.path(f"y = {w_:.2f}x + {b_:.2f}".replace(".", ","), 11, 304, 214, AM, track=.4, max_w=130))
        inner.append(window_group(g, k, ns, T, times=times))
    inner.append(MONO.path(f"R² final = {r2:.2f}".replace(".", ","), 10.5, 304, 240, LI, track=.6))
    inner.append(MONO.path("tracejado vermelho = resíduos", 9, 34, by + bh + 22, DIM, track=.3))
    panel(W, H, "REGRESSÃO LINEAR", "a reta se ajusta aos pontos por gradiente", inner, "regression", f"Regressão linear ajustada por gradiente: R² final {r2:.2f}", OUT)


# ------------------------------------------------------------------ 3. K-Means
def kmeans():
    rng = np.random.default_rng(8)
    centers = np.array([[2.2, 2.5], [7.4, 3.2], [4.6, 7.4]])
    X = np.vstack([c + rng.normal(0, 0.95, (30, 2)) for c in centers])
    init = np.array([[1.0, 8.0], [2.4, 1.2], [8.8, 8.4]])
    C = init.copy()
    hist = []
    for it in range(8):
        d = ((X[:, None, :] - C[None]) ** 2).sum(2)
        lab = d.argmin(1)
        inertia = float(d[np.arange(len(X)), lab].sum())
        hist.append((C.copy(), lab.copy(), inertia))
        newC = np.array([X[lab == k].mean(0) if (lab == k).any() else C[k] for k in range(3)])
        if np.allclose(newC, C):
            break
        C = newC
    cols = [CY, AM, VI]
    bx, by, bw, bh = 30, 70, 270, 200
    px = lambda v: bx + bw * v / 10
    py = lambda v: by + bh - bh * v / 10
    ns = len(hist)
    inner = [f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="none" stroke="{LINE}"/>']
    for i, (x_, y_) in enumerate(X):
        fills = [cols[l[i]] for _, l, _ in hist]
        inner.append(f'<circle cx="{px(x_):.1f}" cy="{py(y_):.1f}" r="3.6" fill="#7b8bb2" fill-opacity=".9">' + seq_anim("fill", fills, T, .08, .66, discrete=True) + "</circle>")
    for k in range(3):
        cxs = [f"{px(c[k][0]):.1f}" for c, _, _ in hist]
        cys = [f"{py(c[k][1]):.1f}" for c, _, _ in hist]
        inner.append(f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="9" fill="#050b17" stroke="{cols[k]}" stroke-width="3" filter="url(#glowkmeans)">' + seq_anim("cx", cxs, T, .08, .66) + seq_anim("cy", cys, T, .08, .66) + "</circle>")
        inner.append(f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="2.6" fill="{cols[k]}">' + seq_anim("cx", cxs, T, .08, .66) + seq_anim("cy", cys, T, .08, .66) + "</circle>")
    for k, (_, _, inertia) in enumerate(hist):
        g = (MONO.path("ITERAÇÃO", 10, 322, 98, MUT, track=1.4) + ORB9.path(str(k + 1), 22, 322, 126, "#ffffff") +
             MONO.path("INÉRCIA", 10, 322, 160, MUT, track=1.4) + ORB9.path(f"{inertia:.0f}", 22, 322, 188, CO if k < ns - 1 else LI, max_w=100))
        inner.append(window_group(g, k, ns, T, .08, .66))
    for k, (name, c) in enumerate(zip(["grupo A", "grupo B", "grupo C"], cols)):
        inner.append(f'<circle cx="326" cy="{216 + k * 16}" r="4" fill="{c}"/>' + MONO.path(name, 10, 336, 220 + k * 16, MUT, track=.6))
    panel(W, H, "K-MEANS", "centróides migram até os grupos se estabilizarem", inner, "kmeans", f"K-Means em {ns} iterações: inércia de {hist[0][2]:.0f} para {hist[-1][2]:.0f}", OUT)


# ------------------------------------------------------------------ 4. teorema central do limite
def clt():
    rng = np.random.default_rng(3)
    n_s, N = 30, 900
    means = rng.exponential(1.0, (N, n_s)).mean(1)
    pop = rng.exponential(1.0, 4000)
    lo, hi, nb = 0.45, 1.75, 24
    edges = np.linspace(lo, hi, nb + 1)
    checks = [5, 12, 25, 50, 100, 180, 300, 480, 700, 900]
    counts = [np.histogram(means[:k], edges)[0] for k in checks]
    cmax = counts[-1].max() * 1.15
    bx, by, bw, bh = 30, 118, 270, 140
    bwid = bw / nb
    inner = []
    ph = np.histogram(pop, np.linspace(0, 5, 21))[0]
    for i, v in enumerate(ph):
        hh = 34 * v / ph.max()
        inner.append(f'<rect x="{322 + i * 5.2:.1f}" y="{98 - hh:.1f}" width="4.2" height="{hh:.1f}" fill="{VI}" fill-opacity=".85"/>')
    inner.append(MONO.path("população (assimétrica)", 9, 322, 114, DIM, track=.3, max_w=104))
    inner.append(f'<line x1="{bx}" y1="{by + bh}" x2="{bx + bw}" y2="{by + bh}" stroke="{MUT}" stroke-opacity=".6"/>')
    for i in range(nb):
        hs = [bh * c[i] / cmax for c in counts]
        ys = [f"{by + bh - h_:.1f}" for h_ in hs]
        hh = [f"{max(h_, 0.01):.1f}" for h_ in hs]
        inner.append(f'<rect x="{bx + i * bwid + 1.2:.1f}" y="{ys[0]}" width="{bwid - 2.4:.1f}" height="{hh[0]}" rx="1.5" fill="{CY}" fill-opacity=".85">' + seq_anim("y", ys, T, .06, .72) + seq_anim("height", hh, T, .06, .72) + "</rect>")
    mu, sd = means.mean(), 1 / math.sqrt(n_s)
    xs = np.linspace(lo, hi, 80)
    dens = np.exp(-0.5 * ((xs - 1.0) / sd) ** 2)
    scale = counts[-1].max() * 1.0
    pts = [(bx + bw * (x_ - lo) / (hi - lo), by + bh - bh * scale * d_ / cmax) for x_, d_ in zip(xs, dens)]
    inner.append(f'<path d="{curve(pts[::3])}" fill="none" stroke="{CO}" stroke-width="2.4" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.66;.74;.95;1" dur="{T}s" repeatCount="indefinite"/></path>')
    for k, c in enumerate(checks):
        g = MONO.path("MÉDIAS COLETADAS", 10, 322, 160, MUT, track=1.0, max_w=110) + ORB9.path(str(c), 24, 322, 190, "#ffffff")
        inner.append(window_group(g, k, len(checks), T, .06, .72))
    inner.append(MONO.path(f"média das médias = {mu:.2f}".replace(".", ","), 9.5, 322, 222, LI, track=.2, max_w=112))
    inner.append(MONO.path("curva = normal teórica", 9.5, 322, 240, CO, track=.2, max_w=112))
    inner.append(MONO.path(f"cada ponto = média de {n_s} sorteios", 9.5, bx, by + bh + 22, DIM, track=.3))
    panel(W, H, "TEOREMA CENTRAL DO LIMITE", "médias de amostras convergem para uma normal", inner, "clt", f"Teorema central do limite: {N} médias de amostras de {n_s} valores de uma distribuição assimétrica formam uma curva normal", OUT)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    gradient3d(); regression(); kmeans(); clt()


if __name__ == "__main__":
    main()
