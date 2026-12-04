"""Gera os SVGs estaticos em assets/ (hero, tagline, divisor, titulos, model card, arena, arsenal,
frases, rodape, selo do LinkedIn). Tudo le profile.json. Uso: python scripts/gen_static.py [pasta_saida]
"""
import math
import random
import re
import sys
from pathlib import Path

import numpy as np

import arena
from common import *

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)
P = PROFILE
W = 900


def write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print("ok", name, f"{len(svg)//1024} KB")


# ------------------------------------------------------------------ hero
def hero():
    h = 190
    rnd = random.Random(11)
    fn = lambda t: 30 + 1.1 * t + 17 * math.sin(t / 3.4)
    raw = [fn(t) + rnd.gauss(0, 4.5) for t in range(46)]
    hist = smooth(raw, 3)
    mean = [fn(46 + k) + 2 for k in range(14)]
    hi = [m + 7 + 2.2 * k for k, m in enumerate(mean)]
    lo = [m - 7 - 2.2 * k for k, m in enumerate(mean)]
    inner = ['<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#e6fbff"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
             '<radialGradient id="halo" cx=".3" cy=".5" r=".8"><stop offset="0" stop-color="#22d3ee" stop-opacity=".14"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient></defs>',
             f'<rect width="{W}" height="{h}" fill="url(#halo)"/>']
    for _ in range(24):
        x, y, r = rnd.uniform(10, W - 10), rnd.uniform(14, h - 14), rnd.uniform(.8, 1.9)
        d, b = rnd.uniform(6, 13), rnd.uniform(0, 6)
        col = rnd.choice([CY, CYH, VI, "#ffffff"])
        inner.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" opacity=".2"><animate attributeName="cy" values="{y:.0f};{y - 24:.0f};{y:.0f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".1;.8;.1" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
    inner.append(chart(raw, hist, (mean, lo, hi), (500, 30, 380, 130), "hr", loop=14, t0=0.2, labels=False))
    inner.append(INT6.path(P["role_label"], 13, 36, 52, CY, track=5, max_w=440))
    inner.append(ORB9.path(P["name_line1"], 50, 36, 108, "url(#tg)", track=2, max_w=450, extra='filter="url(#glowhero)"'))
    inner.append(ORB9.path(P["name_line2"], 50, 36, 160, "url(#tg)", track=2, max_w=450, extra='filter="url(#glowhero)"'))
    inner.append(MONO.path(">>> modelo.fit(dados).predict(futuro)", 11, 500, 178, MUT, track=.3, max_w=380))
    write("hero.svg", frame(W, h, f'{P["display_name"]}: {P["role_label"]}', "\n".join(inner), "hero", scan=False, corners=False, radius=14))


# ------------------------------------------------------------------ tagline
def tagline():
    lines = INT4.wrap(P["tagline"], 16, 740)
    h = 74 + 24 * len(lines)
    inner = [f'<polygon points="{hex_pts(44, 38, 11)}" fill="none" stroke="{CY}" stroke-width="2"/><circle cx="44" cy="38" r="3.4" fill="{CY}"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" repeatCount="indefinite"/></circle>',
             ORB9.path(P["role_short"], 16, W / 2, 44, f"url(#cyantagline)", "middle", track=4.5, extra='filter="url(#glowtagline)"')]
    for i, ln in enumerate(lines):
        inner.append(INT4.path(ln, 16, W / 2, 82 + i * 24, "#cfe0ff", "middle"))
    write("tagline.svg", frame(W, h, P["tagline"], "\n".join(inner), "tagline", scan=False, corners=False))


# ------------------------------------------------------------------ divisor
def divider():
    rnd = random.Random(3)
    pts, v = [], 18.0
    n = 46
    for i in range(n):
        v += rnd.gauss(0, 4.5) + (18 - v) * .1
        v = min(max(v, 6), 30)
        pts.append((20 + i * (W - 40) / (n - 1), v + 2))
    d = curve(pts)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="40" viewBox="0 0 {W} 40" role="img" aria-label="">
<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".25" stop-color="{CY}" stop-opacity=".9"/><stop offset=".75" stop-color="{VI}" stop-opacity=".9"/><stop offset="1" stop-color="{VI}" stop-opacity="0"/></linearGradient>
<filter id="g" x="-20%" y="-100%" width="140%" height="300%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<path id="p" d="{d}" fill="none" stroke="url(#fade)" stroke-width="2.2" filter="url(#g)"/>
<circle r="4.2" fill="#ffffff" filter="url(#g)"><animateMotion dur="6s" repeatCount="indefinite"><mpath href="#p"/></animateMotion></circle>
</svg>
"""
    write("divider.svg", svg)


# ------------------------------------------------------------------ titulos de secao
def header(fname, title, uid):
    h = 64
    inner = [f'<polygon points="{hex_pts(40, 32, 12)}" fill="none" stroke="{CY}" stroke-width="2"/><circle cx="40" cy="32" r="3.6" fill="{CY}"><animate attributeName="r" values="3.6;5;3.6" dur="2s" repeatCount="indefinite"/></circle>',
             ORB9.path(title.upper(), 24, 68, 42, f"url(#cyan{uid})", track=3, max_w=740, extra=f'filter="url(#glow{uid})"'),
             f'<circle cx="{W - 26}" cy="32" r="3.5" fill="{CO}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>',
             f'<rect x="20" y="{h - 8}" width="{W - 40}" height="2" fill="url(#cyan{uid})" opacity=".55"/>']
    write(fname, frame(W, h, title, "\n".join(inner), uid, corners=False))


# ------------------------------------------------------------------ model card
def modelcard():
    h = 300
    rnd = random.Random(9)
    layers = [4, 6, 6, 3]
    lx = [48, 118, 188, 258]
    cy0 = 160
    pos = []
    for li, n in enumerate(layers):
        gap = 34
        pos.append([(lx[li], cy0 + (i - (n - 1) / 2) * gap) for i in range(n)])
    inner = []
    edges = []
    for a in range(len(layers) - 1):
        for p1 in pos[a]:
            for p2 in pos[a + 1]:
                edges.append((p1, p2))
                inner.append(f'<line x1="{p1[0]}" y1="{p1[1]:.0f}" x2="{p2[0]}" y2="{p2[1]:.0f}" stroke="{CY}" stroke-opacity=".16"/>')
    for e in rnd.sample(edges, 16):
        (x1, y1), (x2, y2) = e
        d, b = rnd.uniform(1.8, 3.6), rnd.uniform(0, 3)
        col = rnd.choice([CYH, VI, LI])
        inner.append(f'<circle r="2.6" fill="{col}" filter="url(#glowmc)"><animateMotion path="M{x1},{y1:.0f} L{x2},{y2:.0f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
    for li, layer in enumerate(pos):
        col = [CY, VI, VI, LI][li]
        for i, (x, y) in enumerate(layer):
            inner.append(f'<circle cx="{x}" cy="{y:.0f}" r="7" fill="#06101f" stroke="{col}" stroke-width="2"/><circle cx="{x}" cy="{y:.0f}" r="2.6" fill="{col}"><animate attributeName="opacity" values="1;.3;1" dur="{rnd.uniform(1.6, 3):.1f}s" begin="{rnd.uniform(0, 2):.1f}s" repeatCount="indefinite"/></circle>')
    for x, t in zip(lx, ["ENTRADA", "OCULTA", "OCULTA", "SAÍDA"]):
        inner.append(MONO.path(t, 9, x, 262, DIM, "middle", track=1.2))
    inner.append(f'<line x1="316" y1="70" x2="316" y2="270" stroke="{LINE}"/>')
    inner.append(ORB9.path("MODEL CARD", 15, 346, 44, f"url(#cyanmc)", track=3.5))
    inner.append(MONO.path("STATUS  TREINADO", 11, W - 52, 44, MUT, "end", track=2))
    inner.append(f'<circle cx="{W - 36}" cy="40" r="4" fill="{LI}"><animate attributeName="opacity" values="1;.25;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    inner.append(f'<rect x="346" y="58" width="{W - 346 - 28}" height="1.5" fill="url(#cyanmc)" opacity=".5"/>')
    rows = [("NOME", P["display_name"]), ("PAPEL", P["role_short"].title().replace(" & ", " & ")), ("STACK", P["stack"]),
            ("FOCO", P["focus"]), ("PRÁTICAS", P["practices"]), ("BASE", P["location"])]
    for i, (k, v) in enumerate(rows):
        y = 98 + i * 34
        inner.append(MONO.path(k, 12, 346, y, CY, track=2.6))
        inner.append(INT4.path(v, 17, 486, y + 1, TXT, max_w=W - 486 - 30))
    write("modelcard.svg", frame(W, h, f'Model card de {P["display_name"]}: ' + "; ".join(f"{k} {v}" for k, v in rows), "\n".join(inner), "mc"))


# ------------------------------------------------------------------ arena dos modelos
MODEL_COLORS = {"Naive sazonal": "#94a3b8", "Tendência + Fourier": VI, "Random Forest": AM, "Gradient Boosting": LI, "Rede Neural (MLP)": CO}


def arena_svg():
    y, ntr, rows = arena.run()
    h, T = 500, 20
    bx, by, bw, bh = 34, 96, 560, 300
    n = len(y)
    allv = list(y) + [v for r in rows for v in r["pred"]]
    lo_, hi_ = min(allv) - 4, max(allv) + 4
    px = lambda i: bx + bw * i / (n - 1)
    py = lambda v: by + bh - bh * (v - lo_) / (hi_ - lo_)
    xcut, xend = px(ntr - 1), px(n - 1)
    train = [(px(i), py(v)) for i, v in enumerate(y[:ntr])]
    truth = [(px(ntr - 1), py(y[ntr - 1]))] + [(px(ntr + k), py(v)) for k, v in enumerate(y[ntr:])]
    a, b, c, d, e = 0.04, 0.26, 0.30, 0.60, 0.97
    inner = [f'<defs><clipPath id="ctr"><rect x="{bx - 6}" y="{by - 10}" width="0" height="{bh + 20}">{loop_anim("width", [0, 0, xcut - bx + 6, xcut - bx + 6, 0], [0, a, b, e, 1], T)}</rect></clipPath>'
             f'<clipPath id="cfc"><rect x="{xcut:.1f}" y="{by - 10}" width="0" height="{bh + 20}">{loop_anim("width", [0, 0, xend - xcut + 6, xend - xcut + 6, 0], [0, c, d, e, 1], T)}</rect></clipPath></defs>']
    inner.append(MONO.path(f"SÉRIE SINTÉTICA  ·  {ntr} PONTOS DE TREINO  ·  {n - ntr} PASSOS À FRENTE", 11, bx, 46, MUT, track=1.6))
    inner.append(MONO.path("RMSE  ·  MENOR É MELHOR", 11, W - 30, 46, MUT, "end", track=1.6))
    for k in range(5):
        gy = by + bh * k / 4
        inner.append(f'<line x1="{bx}" y1="{gy:.0f}" x2="{bx + bw}" y2="{gy:.0f}" stroke="{LINE}"/>')
    inner.append(f'<rect x="{xcut:.1f}" y="{by}" width="{xend - xcut:.1f}" height="{bh}" fill="{CO}" fill-opacity=".04"/>')
    inner.append(f'<line x1="{xcut:.1f}" y1="{by - 4}" x2="{xcut:.1f}" y2="{by + bh}" stroke="{MUT}" stroke-dasharray="3 4"/>')
    inner.append(MONO.path("treino", 11, xcut - 8, by - 10, MUT, "end"))
    inner.append(MONO.path("teste", 11, xcut + 8, by - 10, CO))
    inner.append(f'<g clip-path="url(#ctr)"><path d="{curve(train)}" fill="none" stroke="{CY}" stroke-width="2.4" stroke-linecap="round"/></g>')
    fcg = [f'<path d="{curve(truth)}" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>']
    for r in reversed(rows):
        col = MODEL_COLORS[r["name"]]
        pts = [(px(ntr - 1), py(y[ntr - 1]))] + [(px(ntr + k), py(v)) for k, v in enumerate(r["pred"])]
        fcg.append(f'<path d="{curve(pts)}" fill="none" stroke="{col}" stroke-width="2.2" stroke-dasharray="6 5" stroke-linecap="round" opacity=".95"/>')
    inner.append(f'<g clip-path="url(#cfc)">{"".join(fcg)}</g>')
    inner.append(f'<line y1="{by - 8}" y2="{by + bh}" stroke="#ffffff" stroke-opacity=".7" stroke-width="1.5" x1="{xcut:.1f}" x2="{xcut:.1f}" opacity="0">'
                 + loop_anim("x1", [xcut, xcut, xend, xend, xend], [0, c, d, d + .001, 1], T) + loop_anim("x2", [xcut, xcut, xend, xend, xend], [0, c, d, d + .001, 1], T)
                 + loop_anim("opacity", [0, 0, 1, 1, 0, 0], [0, c, c + .01, d, d + .02, 1], T) + '</line>')
    inner.append(f'<line x1="{bx}" y1="{by + bh + 22}" x2="{bx + 40}" y2="{by + bh + 22}" stroke="#ffffff" stroke-width="3"/>' + MONO.path("real", 11, bx + 48, by + bh + 26, TXT))
    inner.append(f'<line x1="{bx + 110}" y1="{by + bh + 22}" x2="{bx + 150}" y2="{by + bh + 22}" stroke="{CY}" stroke-width="3"/>' + MONO.path("histórico", 11, bx + 158, by + bh + 26, TXT))
    inner.append(MONO.path("tracejado = previsão de cada modelo", 11, bx + 260, by + bh + 26, MUT))
    # placar
    px0 = 636
    worst = max(r["rmse"] for r in rows)
    for i, r in enumerate(rows):
        yy = 78 + i * 62
        col = MODEL_COLORS[r["name"]]
        win = i == 0
        inner.append(ORB9.path(str(i + 1), 20, px0, yy + 24, LI if win else DIM))
        inner.append(f'<circle cx="{px0 + 46}" cy="{yy + 14}" r="5" fill="{col}"/>')
        inner.append(INT6.path(r["name"], 14, px0 + 60, yy + 19, TXT if win else "#b6c4e6", max_w=118))
        inner.append(MONO7.path(f'{r["rmse"]:.2f}'.replace(".", ","), 13, W - 30, yy + 19, LI if win else MUT, "end"))
        bwid = 176 * r["rmse"] / worst
        inner.append(f'<rect x="{px0 + 60}" y="{yy + 30}" width="176" height="8" rx="4" fill="{LINE}"/>')
        inner.append(f'<rect x="{px0 + 60}" y="{yy + 30}" width="0" height="8" rx="4" fill="{col}">{loop_anim("width", [0, 0, bwid, bwid, 0], [0, .62 + i * .02, .74 + i * .02, e, 1], T)}</rect>')
        if win:
            cx_, cy_ = px0 + 4, yy - 12
            inner.append(f'<g opacity="0">{loop_anim("opacity", [0, 0, 1, 1, 0], [0, .78, .80, e, 1], T)}'
                         f'<path d="M{cx_},{cy_ + 12}l-3,-12l7,5l6,-9l6,9l7,-5l-3,12z" fill="{AM}" filter="url(#glowar)"/></g>')
    inner.append(MONO.path(f'MAPE do líder: {rows[0]["mape"]:.1f}%'.replace(".", ","), 11, px0, 78 + 5 * 62 + 4, MUT, track=.8))
    inner.append(MONO.path("modelos treinados no build · scikit-learn · hold-out", 10, W - 30, h - 18, DIM, "end", track=.6))
    title = "Arena dos modelos: " + "; ".join(f'{i + 1}º {r["name"]} RMSE {r["rmse"]:.2f}' for i, r in enumerate(rows))
    write("arena.svg", frame(W, h, title, "\n".join(inner), "ar"))


# ------------------------------------------------------------------ arsenal (hexagonos com icones)
ICON_COLORS = {"python": "#FFD43B", "numpy": "#4DABCF", "pandas": "#8b7cf6", "postgresql": "#5b8fd1", "jupyter": "#F37626", "r": "#4a90d9", "matplotlib": "#4aa3d8", "plotly": "#7a8ff0",
               "scikitlearn": "#F7931E", "tensorflow": "#FF6F00", "pytorch": "#EE4C2C", "keras": "#D00000", "opencv": "#5C3EE8", "huggingface": "#FFD21E", "apachespark": "#E25A1C",
               "docker": "#2496ED", "fastapi": "#10b9a5", "streamlit": "#FF4B4B", "git": "#F05032", "githubactions": "#2088FF", "apacheairflow": "#017CEE", "kubernetes": "#326CE5"}
ICON_NAMES = {"python": "Python", "numpy": "NumPy", "pandas": "Pandas", "postgresql": "PostgreSQL", "jupyter": "Jupyter", "r": "R", "matplotlib": "Matplotlib", "plotly": "Plotly",
              "scikitlearn": "scikit-learn", "tensorflow": "TensorFlow", "pytorch": "PyTorch", "keras": "Keras", "opencv": "OpenCV", "huggingface": "Hugging Face", "apachespark": "Spark",
              "docker": "Docker", "fastapi": "FastAPI", "streamlit": "Streamlit", "git": "Git", "githubactions": "GitHub Actions", "apacheairflow": "Airflow", "kubernetes": "Kubernetes"}
DEFAULT_ARSENAL = [
    ("DADOS & ANÁLISE", CY, ["python", "numpy", "pandas", "postgresql", "jupyter", "matplotlib"]),
    ("ML & IA", VI, ["scikitlearn", "tensorflow", "pytorch", "keras", "opencv", "huggingface"]),
    ("PRODUÇÃO & INFRA", LI, ["docker", "fastapi", "streamlit", "git", "githubactions", "apacheairflow"]),
]


def icon_svg(key, x, y, size, prefix):
    raw = (ROOT / "scripts" / "icons" / f"{key}.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    body = raw[raw.index(">", raw.index("<svg")) + 1: raw.rindex("</svg>")]
    body = re.sub(r'<metadata.*?</metadata>', '', body, flags=re.S)
    body = re.sub(r'<(sodipodi|inkscape):[^>]*/>', '', body)
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', body)
    body = re.sub(r'(xlink:)?href="#([^"]+)"', lambda m: f'{m.group(1) or ""}href="#{prefix}{m.group(2)}"', body)
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" viewBox="{vb}">{body}</svg>'


def arsenal():
    groups = DEFAULT_ARSENAL
    rowh, top = 118, 28
    h = top + rowh * len(groups) + 10
    inner = []
    pitch, x0 = 108, 222
    for gi, (label, col, keys) in enumerate(groups):
        cy = top + gi * rowh + 52
        inner.append(ORB9.path(label, 17, 30, cy + 6, col, track=2.6, max_w=170))
        inner.append(f'<line x1="196" y1="{cy - 40}" x2="196" y2="{cy + 40}" stroke="{LINE}"/>')
        if gi:
            inner.append(f'<line x1="26" y1="{top + gi * rowh - 4}" x2="{W - 26}" y2="{top + gi * rowh - 4}" stroke="{LINE}" stroke-dasharray="2 5"/>')
        for ki, k in enumerate(keys):
            cx = x0 + ki * pitch + 30
            tc = ICON_COLORS[k]
            inner.append(f'<polygon points="{hex_pts(cx, cy - 8, 31)}" fill="{tc}" fill-opacity=".10" stroke="{tc}" stroke-width="1.8" stroke-opacity=".85">'
                         f'<animate attributeName="stroke-opacity" values=".85;.35;.85" dur="{3 + (ki % 3) * .6:.1f}s" begin="{ki * .25:.2f}s" repeatCount="indefinite"/></polygon>')
            inner.append(icon_svg(k, cx - 16, cy - 8 - 16, 32, f"i{gi}{ki}"))
            inner.append(INT4.path(ICON_NAMES[k], 11.5, cx, cy + 46, "#c4d2f0", "middle", max_w=82))
    write("arsenal.svg", frame(W, h, "Caixa de ferramentas: " + ", ".join(ICON_NAMES[k] for _, _, ks in groups for k in ks), "\n".join(inner), "ars", corners=False))


def linkedin():
    if P.get("linkedin"):
        write("badge-linkedin.svg", badge("contato", "linkedin", CY, "li"))


if __name__ == "__main__":
    hero(); tagline(); divider(); modelcard(); arena_svg(); arsenal(); linkedin()
    header("h-modelcard.svg", "Model Card", "hmc")
    header("h-arena.svg", "Arena dos Modelos", "har")
    header("h-arsenal.svg", "Caixa de Ferramentas", "hars")
    header("h-weather.svg", "Observatório do Clima", "hwe")
    header("h-math.svg", "Matemática em Movimento", "hma")
    header("h-quotes.svg", "Máximas de Dados", "hqt")
    header("h-dossie.svg", "Ficha do Cientista e Mapa de Linguagens", "hdo")
    header("h-lab.svg", "Laboratório de Estatística", "hlab")
    header("h-commits.svg", "Um Ano de Commits", "hco")
