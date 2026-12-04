"""Observatorio do Clima: cinco paineis de ciencia de dados aplicada ao tempo e a deteccao,
todos calculados de verdade (numpy e scikit-learn). Uso: python scripts/gen_weather.py [pasta_saida]
"""
import math
import sys
from pathlib import Path

import numpy as np

from common import *

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ROOT / "assets"
T = 28


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in c)


STOPS = [(0.0, (36, 84, 190)), (0.28, (34, 190, 220)), (0.5, (90, 200, 120)), (0.72, (250, 204, 60)), (1.0, (235, 80, 70))]


def temp_color(v):
    v = min(max(v, 0), 1)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if v <= b:
            return lerp(ca, cb, (v - a) / (b - a))
    return STOPS[-1][1]


# ---------------------------------------------------------------- 1. mapa de previsao
def forecast_map():
    W, H = 900, 356
    cols, rows = 60, 18
    bx, by, bw, bh = 24, 70, 640, 230
    cw, ch = bw / cols, bh / rows
    steps = 8
    xs = np.linspace(0, 1, cols)[None, :]
    ys = np.linspace(0, 1, rows)[:, None]

    def field(k):
        t = k / (steps - 1)
        base = 0.62 - 0.38 * ys + 0.06 * np.sin(6 * xs + 1.2)
        warm = 0.34 * np.exp(-(((xs - (0.18 + 0.5 * t)) / 0.17) ** 2 + ((ys - 0.34) / 0.26) ** 2))
        cold = -0.30 * np.exp(-(((xs - (0.82 - 0.46 * t)) / 0.14) ** 2 + ((ys - 0.66) / 0.24) ** 2))
        return np.clip(base + warm + cold, 0, 1)

    def rain(k):
        t = k / (steps - 1)
        cx = 0.50 + 0.04 * math.sin(3 * t)
        return np.clip(np.exp(-(((xs - (0.18 + 0.5 * t + 0.1)) / 0.1) ** 2 + ((ys - 0.46) / 0.12) ** 2)) * 1.1, 0, 1)

    F = [field(k) for k in range(steps)]
    R = [rain(k) for k in range(steps)]
    inner = []
    t0, t1 = 0.04, 0.74
    for r in range(rows):
        for c in range(cols):
            fills = [hexc(temp_color(F[k][r, c])) for k in range(steps)]
            kt = ["0"] + [f"{t0 + (t1 - t0) * k / (steps - 1):.4f}" for k in range(steps)] + ["0.95", "1"]
            vals = [fills[0]] + fills + [fills[-1], fills[0]]
            inner.append(f'<rect x="{bx + c * cw:.1f}" y="{by + r * ch:.1f}" width="{cw + .4:.1f}" height="{ch + .4:.1f}" fill="{fills[0]}">'
                         f'<animate attributeName="fill" values="{";".join(vals)}" keyTimes="{";".join(kt)}" dur="{T}s" repeatCount="indefinite"/></rect>')
    for r in range(rows):
        for c in range(cols):
            ops = [round(float(R[k][r, c]) * 0.85, 2) for k in range(steps)]
            if max(ops) < 0.12:
                continue
            kt = ["0"] + [f"{t0 + (t1 - t0) * k / (steps - 1):.4f}" for k in range(steps)] + ["0.95", "1"]
            vals = [ops[0]] + ops + [ops[-1], ops[0]]
            inner.append(f'<rect x="{bx + c * cw:.1f}" y="{by + r * ch:.1f}" width="{cw + .4:.1f}" height="{ch + .4:.1f}" fill="#ffffff" opacity="{ops[0]}">'
                         f'<animate attributeName="opacity" values="{";".join(str(v) for v in vals)}" keyTimes="{";".join(kt)}" dur="{T}s" repeatCount="indefinite"/></rect>')
    # grade de coordenadas
    for i in range(1, 6):
        inner.append(f'<line x1="{bx + bw * i / 6:.0f}" y1="{by}" x2="{bx + bw * i / 6:.0f}" y2="{by + bh}" stroke="#0a1328" stroke-opacity=".35"/>')
    for i in range(1, 4):
        inner.append(f'<line x1="{bx}" y1="{by + bh * i / 4:.0f}" x2="{bx + bw}" y2="{by + bh * i / 4:.0f}" stroke="#0a1328" stroke-opacity=".35"/>')
    # linha de costa
    rnd = np.random.default_rng(12)
    ang = np.linspace(0, 2 * math.pi, 15, endpoint=False)
    rad = 0.7 + 0.28 * rnd.random(15)
    pts = [(bx + bw * (0.46 + 0.2 * r_ * math.cos(a)), by + bh * (0.52 + 0.34 * r_ * math.sin(a))) for a, r_ in zip(ang, rad)]
    d = curve(pts + [pts[0], pts[1]])
    inner.append(f'<path d="{d}" fill="none" stroke="#0a1328" stroke-opacity=".7" stroke-width="1.6"/>')
    inner.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="{CY}" stroke-opacity=".5"/>')
    # varredura
    inner.append(f'<rect x="{bx}" y="{by}" width="3" height="{bh}" fill="#ffffff" opacity=".55"><animate attributeName="x" values="{bx};{bx};{bx + bw - 3};{bx + bw - 3};{bx}" keyTimes="0;.04;.74;.95;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    # leitura lateral
    times = [t0 + (t1 - t0) * k / (steps - 1) for k in range(steps)]
    for k in range(steps):
        g = (MONO.path("PREVISÃO", 10, 692, 104, MUT, track=1.6) + ORB9.path(f"+{k * 3}h", 30, 692, 142, "#ffffff") +
             MONO.path("TEMP. MÁXIMA", 10, 692, 178, MUT, track=1.2) + ORB9.path(f"{int(14 + 22 * F[k].max()):d}°C", 24, 692, 208, AM) +
             MONO.path("CHUVA NA GRADE", 10, 692, 240, MUT, track=1.2) + ORB9.path(f"{int((R[k] > .35).mean() * 100):d}%", 24, 692, 270, CY))
        inner.append(window_group(g, k, steps, T, times=times))
    # legenda
    inner.append('<defs><linearGradient id="lgmap" x1="0" x2="1">' + "".join(f'<stop offset="{o}" stop-color="{hexc(c)}"/>' for o, c in STOPS) + '</linearGradient></defs>')
    inner.append(f'<rect x="{bx}" y="{by + bh + 14}" width="170" height="8" rx="4" fill="url(#lgmap)"/>')
    inner.append(MONO.path("frio", 9, bx, by + bh + 36, DIM) + MONO.path("quente", 9, bx + 170, by + bh + 36, DIM, "end") +
                 MONO.path("branco = chuva prevista", 9, bx + 200, by + bh + 22, DIM, track=.3))
    panel(W, H, "MAPA DE PREVISÃO DO TEMPO", "campo de temperatura e chuva avançando a cada 3 horas", inner, "wmap", "Mapa animado de previsão: campo de temperatura com frente quente, frente fria e chuva", OUT)


# ---------------------------------------------------------------- 2. radar de anomalias
def anomaly():
    W, H = 445, 300
    rng = np.random.default_rng(21)
    n = 90
    t = np.arange(n)
    y = 20 + 6 * np.sin(t / 7.0) + rng.normal(0, 1.1, n)
    idx = [24, 47, 66, 79]
    for i, dv in zip(idx, [9, -10, 11, -8]):
        y[i] += dv
    w = 14
    flag, mu_l, sd_l = [], [], []
    for i in range(n):
        lo = max(0, i - w)
        seg = y[lo:i] if i - lo >= 6 else y[:6]
        mu, sd = seg.mean(), seg.std() + 1e-6
        mu_l.append(mu); sd_l.append(sd)
        flag.append(abs(y[i] - mu) > 3 * sd and i >= 6)
    bx, by, bw, bh = 28, 72, 270, 170
    ymin, ymax = y.min() - 3, y.max() + 3
    px = lambda i: bx + bw * i / (n - 1)
    py = lambda v: by + bh - bh * (v - ymin) / (ymax - ymin)
    inner = [f'<line x1="{bx}" y1="{by + bh}" x2="{bx + bw}" y2="{by + bh}" stroke="{MUT}" stroke-opacity=".6"/>']
    up = [(px(i), py(mu_l[i] + 3 * sd_l[i])) for i in range(6, n)]
    dn = [(px(i), py(mu_l[i] - 3 * sd_l[i])) for i in range(6, n)]
    poly = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in up + dn[::-1]) + "Z"
    inner.append(f'<path d="{poly}" fill="{VI}" fill-opacity=".16"/>')
    inner.append(f'<path d="{curve([(px(i), py(y[i])) for i in range(n)][::2])}" fill="none" stroke="{CY}" stroke-width="2"/>')
    t0, t1 = 0.06, 0.8
    inner.append(f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by + bh}" stroke="{LI}" stroke-width="2" opacity=".8"><animate attributeName="x1" values="{bx};{bx};{bx + bw};{bx + bw};{bx}" keyTimes="0;{t0};{t1};.96;1" dur="{T}s" repeatCount="indefinite"/><animate attributeName="x2" values="{bx};{bx};{bx + bw};{bx + bw};{bx}" keyTimes="0;{t0};{t1};.96;1" dur="{T}s" repeatCount="indefinite"/></line>')
    found = [i for i in range(n) if flag[i]]
    for i in found:
        tf = t0 + (t1 - t0) * i / (n - 1)
        ks = f"0;{tf:.4f};{min(tf + .01, .99):.4f};.96;1"
        inner.append(f'<circle cx="{px(i):.1f}" cy="{py(y[i]):.1f}" r="5.5" fill="none" stroke="{CO}" stroke-width="2.2" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></circle>')
        inner.append(f'<circle cx="{px(i):.1f}" cy="{py(y[i]):.1f}" r="2.4" fill="{CO}" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{ks}" dur="{T}s" repeatCount="indefinite"/></circle>')
    nf = len(found)
    times = [t0 + (t1 - t0) * (i / (n - 1)) for i in found]
    for k in range(nf + 1):
        g = MONO.path("ANOMALIAS", 10, 318, 100, MUT, track=1.4) + ORB9.path(str(k), 34, 318, 142, CO if k else "#ffffff")
        if k == 0:
            inner.append(f'<g opacity="1"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{times[0]:.4f};{times[0] + .001:.4f};.99;1" dur="{T}s" repeatCount="indefinite" calcMode="discrete"/>{g}</g>')
        else:
            a = times[k - 1]; b = times[k] if k < nf else .96
            ks = [0, a, b, 1] if k < nf else [0, a, 1]
            vs = [0, 1, 0, 0] if k < nf else [0, 1, 1]
            inner.append(f'<g opacity="0"><animate attributeName="opacity" values="{";".join(map(str, vs))}" keyTimes="{";".join(f"{x:.4f}" for x in ks)}" dur="{T}s" repeatCount="indefinite" calcMode="discrete"/>{g}</g>')
    inner.append(MONO.path("regra: fora de 3 desvios", 9.5, 318, 190, DIM, track=.2, max_w=116))
    inner.append(MONO.path("da janela móvel de 14", 9.5, 318, 206, DIM, track=.2, max_w=116))
    inner.append(MONO.path("faixa roxa = normal", 9.5, 318, 232, VI, track=.2, max_w=116))
    panel(W, H, "RADAR DE ANOMALIAS", "o detector varre a série e marca o que foge do padrão", inner, "wanom", f"Detector de anomalias com janela móvel: {nf} pontos fora de três desvios", OUT)


# ---------------------------------------------------------------- 3. superficie de probabilidade 3D
def surface3d():
    W, H = 445, 300
    n, R = 13, 2.4
    xs = np.linspace(-R, R, n)
    def p(x, y):
        return (0.95 * math.exp(-((x + 0.9) ** 2 + (y - 0.6) ** 2) / 0.9) + 0.7 * math.exp(-((x - 1.1) ** 2 + (y + 0.8) ** 2) / 0.7)
                + 0.45 * math.exp(-((x - 0.2) ** 2 + (y - 1.7) ** 2) / 0.5) + 0.05)
    Z = [[p(a, b) for b in xs] for a in xs]
    zmax = max(map(max, Z))
    nf = 10
    cx, cy, S = 160, 196, 52
    frames = []
    for f in range(nf):
        th = 2 * math.pi * f / nf
        c, s = math.cos(th), math.sin(th)
        def proj(i, j):
            x, y = xs[i], xs[j]
            X, Y = x * c - y * s, x * s + y * c
            return (cx + X * S * 0.72, cy + Y * S * 0.36 - Z[i][j] * 74), Y
        quads = []
        for i in range(n - 1):
            for j in range(n - 1):
                pts, ds = zip(*[proj(i + a, j + b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
                z = np.mean([Z[i][j], Z[i + 1][j], Z[i + 1][j + 1], Z[i][j + 1]]) / zmax
                quads.append((np.mean(ds), pts, z))
        quads.sort(key=lambda q: q[0])
        g = []
        for _, pts, z in quads:
            col = lerp((20, 70, 140), (34, 211, 238), z * 2) if z < .5 else lerp((34, 211, 238), (255, 123, 114), (z - .5) * 2)
            g.append(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{hexc(col)}" stroke="#0a1328" stroke-opacity=".5" stroke-width=".5"/>')
        frames.append("".join(g))
    inner = []
    for f in range(nf):
        a, b = f / nf, (f + 1) / nf
        ks, vs = ([0, b, 1], [1, 0, 0]) if f == 0 else ([0, a, b, 1], [0, 1, 0, 0]) if f < nf - 1 else ([0, a, 1], [0, 1, 1])
        inner.append(f'<g opacity="0"><animate attributeName="opacity" values="{";".join(map(str, vs))}" keyTimes="{";".join(f"{k:.4f}" for k in ks)}" dur="{T * 0.5}s" repeatCount="indefinite" calcMode="discrete"/>{frames[f]}</g>')
    inner.append(MONO.path("PROBABILIDADE DE CHUVA", 10, 318, 108, MUT, track=1.0, max_w=120))
    inner.append(ORB9.path(f"{int(zmax * 100)}%", 34, 318, 152, CO))
    inner.append(MONO.path("pico da superfície", 9.5, 318, 172, DIM, track=.3, max_w=116))
    inner.append(MONO.path("três massas de ar", 9.5, 318, 214, DIM, track=.2, max_w=116))
    inner.append(MONO.path("somadas num mapa", 9.5, 318, 230, DIM, track=.2, max_w=116))
    inner.append(MONO.path("que gira para ser lido", 9.5, 318, 246, DIM, track=.2, max_w=116))
    panel(W, H, "SUPERFÍCIE DE PROBABILIDADE", "mapa de risco em 3D girando sobre a região", inner, "wsurf", f"Superfície 3D de probabilidade de chuva girando, pico de {int(zmax * 100)}%", OUT)


# ---------------------------------------------------------------- 4. classificacao de imagem de satelite
def satellite():
    from sklearn.cluster import KMeans
    W, H = 445, 300
    gx, gy = 26, 15
    rng = np.random.default_rng(5)
    xs = np.linspace(0, 1, gx)[None, :]
    ys = np.linspace(0, 1, gy)[:, None]
    water = np.exp(-(((xs - .22) / .26) ** 2 + ((ys - .65) / .32) ** 2))
    cloud = np.exp(-(((xs - .68) / .22) ** 2 + ((ys - .28) / .2) ** 2)) + 0.5 * np.exp(-(((xs - .35) / .12) ** 2 + ((ys - .15) / .1) ** 2))
    veg = np.exp(-(((xs - .78) / .26) ** 2 + ((ys - .78) / .24) ** 2))
    label = np.full((gy, gx), 3)
    label[veg > .45] = 2
    label[water > .45] = 0
    label[cloud > .5] = 1
    means = np.array([[40, 90, 160], [235, 238, 245], [60, 140, 70], [150, 120, 80]], float)
    X = (means[label] + rng.normal(0, 20, (gy, gx, 3))).reshape(-1, 3)
    km = KMeans(4, n_init=10, random_state=0).fit(X)
    cl = km.labels_.reshape(gy, gx)
    # cores finais por cluster = classe mais proxima
    cmap = {}
    for k in range(4):
        cmap[k] = int(np.argmin(((means - km.cluster_centers_[k]) ** 2).sum(1)))
    names = ["água", "nuvem", "vegetação", "solo"]
    cols = [(34, 120, 220), (235, 240, 250), (70, 190, 90), (190, 140, 80)]
    bx, by, bw, bh = 24, 72, 270, 170
    cw, ch = bw / gx, bh / gy
    inner = []
    t0, t1 = 0.12, 0.62
    for r in range(gy):
        for c in range(gx):
            raw = X[r * gx + c]
            gray = int(raw.mean())
            fin = hexc(cols[cmap[cl[r, c]]])
            tt = t0 + (t1 - t0) * c / (gx - 1)
            inner.append(f'<rect x="{bx + c * cw:.1f}" y="{by + r * ch:.1f}" width="{cw + .3:.1f}" height="{ch + .3:.1f}" fill="{hexc((gray, gray, gray))}">'
                         f'<animate attributeName="fill" values="{hexc((gray, gray, gray))};{hexc((gray, gray, gray))};{fin};{fin};{hexc((gray, gray, gray))}" keyTimes="0;{tt:.4f};{min(tt + .04, .96):.4f};.94;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    inner.append(f'<rect x="{bx}" y="{by}" width="2.5" height="{bh}" fill="#ffffff" opacity=".7"><animate attributeName="x" values="{bx};{bx};{bx + bw};{bx + bw};{bx}" keyTimes="0;{t0};{t1 + .04:.3f};.94;1" dur="{T}s" repeatCount="indefinite"/></rect>')
    inner.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="{CY}" stroke-opacity=".5"/>')
    pct = [(cl == k).mean() * 100 for k in range(4)]
    for k in range(4):
        cls = cmap[k]
        y_ = 104 + k * 30
        inner.append(f'<rect x="318" y="{y_ - 9}" width="11" height="11" rx="2" fill="{hexc(cols[cls])}"/>')
        inner.append(MONO.path(names[cls], 10.5, 336, y_, "#c4d2f0", track=.4) + MONO.path(f"{pct[k]:.0f}%".replace(".", ","), 10.5, 426, y_, MUT, "end"))
    acc = float(np.mean([cmap[cl[r, c]] == label[r, c] for r in range(gy) for c in range(gx)])) * 100
    inner.append(MONO.path("acerto do K-Means:", 9.5, 318, 240, DIM, track=.2, max_w=116))
    inner.append(ORB9.path(f"{acc:.0f}%".replace(".", ","), 22, 318, 266, LI))
    inner.append(MONO.path("cinza = imagem bruta; cor = classe", 9, bx, by + bh + 20, DIM, track=.3))
    panel(W, H, "DETECÇÃO EM SATÉLITE", "agrupamento de pixels em água, nuvem, vegetação e solo", inner, "wsat", f"Classificação de imagem de satélite por K-Means, acerto de {acc:.0f}%", OUT)
    return acc


# ---------------------------------------------------------------- 5. cone de incerteza
def cone():
    W, H = 445, 300
    rng = np.random.default_rng(14)
    steps = 6
    M = 40
    tracks = []
    for _ in range(M):
        x, y, hd = 0.0, 0.0, 0.35 + rng.normal(0, 0.06)
        pts = [(x, y)]
        for k in range(steps):
            hd += 0.07 + rng.normal(0, 0.06)
            sp = 1.0 + rng.normal(0, 0.08)
            x += sp * math.cos(hd); y += sp * math.sin(hd)
            pts.append((x, y))
        tracks.append(pts)
    A = np.array(tracks)
    mean = A.mean(0)
    sig = np.sqrt(((A - mean) ** 2).sum(2).mean(0))
    allp = np.vstack([A.reshape(-1, 2)])
    x0, x1, y0, y1 = allp[:, 0].min(), allp[:, 0].max(), allp[:, 1].min(), allp[:, 1].max()
    bx, by, bw, bh = 28, 74, 270, 176
    s = min(bw / (x1 - x0), bh / (y1 - y0)) * 0.94
    ox = bx + (bw - (x1 - x0) * s) / 2 - x0 * s
    oy = by + (bh - (y1 - y0) * s) / 2 - y0 * s
    P = lambda p: (ox + p[0] * s, oy + p[1] * s)
    inner = []
    for i in range(1, 6):
        inner.append(f'<line x1="{bx + bw * i / 6:.0f}" y1="{by}" x2="{bx + bw * i / 6:.0f}" y2="{by + bh}" stroke="{LINE}"/>')
    for i in range(1, 4):
        inner.append(f'<line x1="{bx}" y1="{by + bh * i / 4:.0f}" x2="{bx + bw}" y2="{by + bh * i / 4:.0f}" stroke="{LINE}"/>')
    inner.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="{LINE}"/>')
    for tr in tracks[:18]:
        d = "M" + " L".join(f"{P(p)[0]:.1f},{P(p)[1]:.1f}" for p in tr)
        inner.append(f'<path d="{d}" fill="none" stroke="{VI}" stroke-opacity=".35" stroke-width="1" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" values="1;1;0;0;1" keyTimes="0;.06;.6;.95;1" dur="{T}s" repeatCount="indefinite"/></path>')
    # cone: raio = 1,64 sigma
    mp = [P(p) for p in mean]
    L, Rr = [], []
    for k in range(steps + 1):
        a = mp[max(k - 1, 0)]; b = mp[min(k + 1, steps)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        nrm = math.hypot(dx, dy) or 1
        nx, ny = -dy / nrm, dx / nrm
        r = 1.64 * sig[k] * s
        L.append((mp[k][0] + nx * r, mp[k][1] + ny * r)); Rr.append((mp[k][0] - nx * r, mp[k][1] - ny * r))
    poly = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in L + Rr[::-1]) + "Z"
    inner.append(f'<path d="{poly}" fill="{CO}" fill-opacity="0" stroke="{CO}" stroke-opacity=".9" stroke-width="1.6"><animate attributeName="fill-opacity" values="0;0;.2;.2;0" keyTimes="0;.5;.66;.95;1" dur="{T}s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values="0;0;.9;.9;0" keyTimes="0;.5;.66;.95;1" dur="{T}s" repeatCount="indefinite"/></path>')
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in mp)
    inner.append(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" values="1;1;0;0;1" keyTimes="0;.06;.6;.95;1" dur="{T}s" repeatCount="indefinite"/></path>')
    inner.append(f'<circle r="6" fill="{AM}"><animateMotion path="{d}" dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1;0" keyTimes="0;.06;.6;.95;1" calcMode="linear"/></circle>')
    for k in range(steps + 1):
        tt = 0.06 + 0.54 * k / steps
        inner.append(f'<circle cx="{mp[k][0]:.1f}" cy="{mp[k][1]:.1f}" r="3.2" fill="#ffffff" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{tt:.3f};{min(tt + .01, .99):.3f};.95;1" dur="{T}s" repeatCount="indefinite"/></circle>')
    for k in range(steps + 1):
        tt = 0.06 + 0.54 * k / steps
        g = (MONO.path("DIA DA PREVISÃO", 10, 318, 104, MUT, track=1.2, max_w=120) + ORB9.path(str(k), 34, 318, 146, "#ffffff") +
             MONO.path("INCERTEZA (RAIO)", 10, 318, 182, MUT, track=1.0, max_w=120) + ORB9.path(f"{1.64 * sig[k] * 100:.0f} km".replace(".", ","), 20, 318, 210, CO))
        a_, b_ = [0.0, tt][1], (0.06 + 0.54 * (k + 1) / steps) if k < steps else .95
        ks, vs = ([0, b_, 1], [1, 0, 0]) if k == 0 else ([0, tt, b_, 1], [0, 1, 0, 0]) if k < steps else ([0, tt, .95, 1], [0, 1, 1, 0])
        inner.append(f'<g opacity="0"><animate attributeName="opacity" values="{";".join(map(str, vs))}" keyTimes="{";".join(f"{x:.4f}" for x in ks)}" dur="{T}s" repeatCount="indefinite" calcMode="discrete"/>{g}</g>')
    inner.append(MONO.path("40 simulações de trajetória", 9.5, 318, 240, DIM, track=.2, max_w=120))
    inner.append(MONO.path("cone = 1,64 desvio-padrão", 9.5, 318, 256, DIM, track=.2, max_w=120))
    panel(W, H, "TRILHA E CONE DE INCERTEZA", "simulação de Monte Carlo da trajetória de uma tempestade", inner, "wcone", "Trajetória de uma tempestade com cone de incerteza calculado por 40 simulações", OUT)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    forecast_map(); anomaly(); surface3d(); satellite(); cone()


if __name__ == "__main__":
    main()
