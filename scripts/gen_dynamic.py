"""Gera os cards dinamicos (ficha, mapa de linguagens, escada, selo de seguidores e o laboratorio
de estatistica) a partir da API GraphQL do GitHub. Roda no workflow e publica na branch output.

Uso: GITHUB_TOKEN=... GITHUB_USER=usuario python scripts/gen_dynamic.py [pasta_saida]
     python scripts/gen_dynamic.py --demo [pasta_saida]     # dados ficticios, para pre-visualizar
Dependencias: numpy, fonttools.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

import numpy as np

from common import *

args = [a for a in sys.argv[1:] if not a.startswith("--")]
DEMO = "--demo" in sys.argv
OUT = Path(args[0] if args else "dist")
OUT.mkdir(parents=True, exist_ok=True)
USER = os.environ.get("GITHUB_USER", PROFILE["github_user"])
W = 900
WD = ["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"]
WD_FULL = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"]


def write(name, svg):
    (OUT / name).write_text(svg, encoding="utf-8")
    print("ok", name)


# ------------------------------------------------------------------ dados
def gql(query, **variables):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]


BASE = """query($u:String!){ user(login:$u){ name createdAt followers{totalCount} pullRequests{totalCount} issues{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100){ totalCount nodes{ stargazerCount
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}} } } } }"""
YEAR = """query($u:String!,$f:DateTime!,$t:DateTime!){ user(login:$u){ contributionsCollection(from:$f,to:$t){
  totalCommitContributions totalPullRequestReviewContributions
  contributionCalendar{weeks{contributionDays{contributionCount date}}} } } }"""


def collect():
    u = gql(BASE, u=USER)["user"]
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    commits = reviews = 0
    for y in range(created.year, now.year + 1):
        f = max(created, dt.datetime(y, 1, 1, tzinfo=dt.timezone.utc))
        t = min(now, dt.datetime(y, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
        c = gql(YEAR, u=USER, f=f.isoformat(), t=t.isoformat())["user"]["contributionsCollection"]
        commits += c["totalCommitContributions"]; reviews += c["totalPullRequestReviewContributions"]
    f = max(created, now - dt.timedelta(days=364))
    cal = gql(YEAR, u=USER, f=f.isoformat(), t=now.isoformat())["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in cal for d in w["contributionDays"]]
    repos = u["repositories"]["nodes"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]
            cur = langs.setdefault(n["name"], {"size": 0, "color": n["color"] or "#8b949e"})
            cur["size"] += e["size"]
    return {"name": u["name"] or USER, "commits": commits, "prs": u["pullRequests"]["totalCount"], "issues": u["issues"]["totalCount"],
            "reviews": reviews, "stars": sum(r["stargazerCount"] for r in repos), "repos": u["repositories"]["totalCount"],
            "followers": u["followers"]["totalCount"], "langs": sorted(langs.items(), key=lambda kv: -kv[1]["size"]), "days": days}


def demo():
    rng = np.random.default_rng(21)
    end = dt.date.today()
    days = []
    wk = [0.35, 1.3, 1.7, 1.8, 1.5, 1.1, 0.5]
    for i in range(364):
        d = end - dt.timedelta(days=363 - i)
        lam = wk[d.isoweekday() % 7] * (0.7 + 1.1 * i / 364)
        c = int(rng.poisson(lam) * (3 if rng.random() < 0.05 else 1))
        days.append((d, c))
    return {"name": PROFILE["display_name"], "commits": 483, "prs": 31, "issues": 12, "reviews": 19, "stars": 4, "repos": 8,
            "followers": 9, "days": days,
            "langs": [("Python", {"size": 640, "color": "#3572A5"}), ("Jupyter Notebook", {"size": 190, "color": "#DA5B0B"}), ("CSS", {"size": 80, "color": "#563d7c"}),
                      ("HTML", {"size": 50, "color": "#e34c26"}), ("R", {"size": 25, "color": "#198CE7"}), ("SQL", {"size": 15, "color": "#e38c00"})]}


# ------------------------------------------------------------------ XP e patentes (escada de modelos)
RANKS = [(0, "BASELINE", "MÉDIA MÓVEL", "a"), (900, "APRENDIZ", "REGRESSÃO LINEAR", "b"), (1800, "ANALISTA", "ÁRVORE DE DECISÃO", "a"),
         (3200, "CIENTISTA", "RANDOM FOREST", "b"), (5500, "ESPECIALISTA", "GRADIENT BOOSTING", "a"), (8000, "SÊNIOR", "REDE NEURAL", "b"),
         (11000, "PRINCIPAL", "LSTM", "a"), (15000, "ARQUITETO", "TRANSFORMER", "b"), (22000, "MESTRE", "LLM", "a")]


def xp_of(d):
    return d["commits"] + 5 * d["prs"] + 3 * d["issues"] + 2 * d["reviews"] + 10 * d["stars"] + 2 * d["repos"]


def rank_of(xp):
    idx = max(i for i, r in enumerate(RANKS) if xp >= r[0])
    cur = RANKS[idx][0]
    if idx + 1 < len(RANKS):
        nxt = RANKS[idx + 1][0]
        return idx, nxt, (xp - cur) / (nxt - cur)
    return idx, cur, 1.0


def grow_bar(x, yb, w, h, color, t_frac, T, rx=2, op=1):
    k = [0, t_frac, t_frac + .12, .95, 1]
    return (f'<rect x="{x:.1f}" y="{yb:.1f}" width="{w:.1f}" height="0" fill="{color}" rx="{rx}" fill-opacity="{op}">'
            + loop_anim("y", [yb, yb, yb - h, yb - h, yb], k, T) + loop_anim("height", [0, 0, h, h, 0], k, T) + "</rect>")


# ------------------------------------------------------------------ ficha
def card_rank(d):
    xp = xp_of(d)
    idx, nxt, prog = rank_of(xp)
    _, patente, modelo, _ = RANKS[idx]
    level = int(math.sqrt(xp / 10)) + 1
    w, h = 445, 250
    rows = [("COMMITS", d["commits"], CY), ("PULL REQUESTS", d["prs"], LI), ("ISSUES", d["issues"], AM),
            ("REVISÕES DE CÓDIGO", d["reviews"], VI), ("ESTRELAS", d["stars"], "#ffb347"), ("REPOSITÓRIOS", d["repos"], CO)]
    inner = [ORB9.path("FICHA DO CIENTISTA", 13, 24, 34, CY, track=2.6), MONO.path(d["name"].upper(), 10, w - 22, 34, DIM, "end", track=1.4, max_w=180)]
    for i, (lab, val, col) in enumerate(rows):
        y = 72 + i * 24
        inner.append(f'<circle cx="30" cy="{y - 4}" r="3.5" fill="{col}" filter="url(#glowrk)"/>')
        inner.append(MONO.path(lab, 11, 44, y, MUT, track=1.4))
        inner.append(MONO7.path(num(val), 14, 232, y, "#ffffff", "end"))
    cx, cy, r = 340, 108, 46
    circ = 2 * math.pi * r
    off = circ * (1 - prog)
    inner.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="8"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CY}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#glowrk)">'
                 + loop_anim("stroke-dashoffset", [f"{circ:.1f}", f"{circ:.1f}", f"{off:.1f}", f"{off:.1f}", f"{circ:.1f}"], [0, .05, .3, .95, 1], 14) + "</circle>")
    inner.append(MONO.path("NÍVEL", 10, cx, cy - 10, MUT, "middle", track=3))
    inner.append(ORB9.path(str(level), 34, cx, cy + 26, "#ffffff", "middle"))
    inner.append(ORB9.path(patente, 12, cx, cy + 70, CYH, "middle", track=1.8, max_w=150))
    inner.append(MONO.path(modelo, 11, cx, cy + 88, VI, "middle", track=1.4, max_w=150))
    nxt_name = RANKS[min(idx + 1, len(RANKS) - 1)][2]
    label = f"XP {num(xp)} / {num(nxt)}    PRÓXIMO: {nxt_name}" if idx + 1 < len(RANKS) else f"XP {num(xp)}    NÍVEL MÁXIMO"
    inner.append(MONO.path(label, 10, 24, h - 38, MUT, track=1, max_w=w - 48))
    bw = w - 48
    inner.append(f'<rect x="24" y="{h - 28}" width="{bw}" height="9" rx="4.5" fill="{LINE}"/>'
                 f'<rect x="24" y="{h - 28}" width="0" height="9" rx="4.5" fill="url(#cyanrk)" filter="url(#glowrk)">'
                 + loop_anim("width", [0, 0, f"{bw * prog:.1f}", f"{bw * prog:.1f}", 0], [0, .05, .3, .95, 1], 14) + "</rect>")
    write("rank.svg", frame(w, h, f"Ficha: {patente}, modelo {modelo}, nível {level}, {xp} XP", "\n".join(inner), "rk"))


# ------------------------------------------------------------------ mapa de linguagens
def card_langs(d):
    w, h = 445, 250
    tot = sum(v["size"] for _, v in d["langs"]) or 1
    top = d["langs"][:6]
    shares = [(n, v["color"], v["size"] / tot * 100) for n, v in top]
    boxx0, boxx1, boxy0, boxy1 = 22, 232, 56, 232
    placed = []
    for n, col, s in shares:
        r = 14 + math.sqrt(s) * 4.6
        best = None
        for gx in range(int(boxx0 + r), int(boxx1 - r) + 1, 4):
            for gy in range(int(boxy0 + r), int(boxy1 - r) + 1, 4):
                if all(math.hypot(gx - px, gy - py) >= r + pr + 4 for px, py, pr, *_ in placed):
                    dist = math.hypot(gx - (boxx0 + boxx1) / 2, gy - (boxy0 + boxy1) / 2)
                    if best is None or dist < best[0]:
                        best = (dist, gx, gy)
        if best:
            placed.append((best[1], best[2], r, col, n))
    inner = [ORB9.path("MAPA DE LINGUAGENS", 13, 24, 34, CY, track=2.2, max_w=250),
             MONO.path("tamanho = % do código", 9.5, w - 22, 34, DIM, "end", track=.6, max_w=130)]
    for i, (x, y, r, col, n) in enumerate(placed):
        dx, dy = (6 + i * 2) * (1 if i % 2 else -1), 5 + i
        inner.append(f'<g><circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-width="2" filter="url(#glowlg)"/>'
                     f'<circle cx="{x}" cy="{y}" r="{max(r * .35, 3):.1f}" fill="{col}"/>'
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" dur="{7 + i}s" repeatCount="indefinite"/></g>')
    for i, (n, col, s) in enumerate(shares):
        y = 82 + i * 27
        inner.append(f'<circle cx="262" cy="{y - 4}" r="4" fill="{col}"/>')
        inner.append(MONO.path(n.replace("Jupyter Notebook", "Jupyter").upper(), 11, 276, y, "#c4d2f0", track=.8, max_w=92))
        inner.append(MONO7.path(f"{s:.1f}%".replace(".", ","), 12, w - 24, y, "#ffffff", "end"))
        inner.append(f'<line x1="262" y1="{y + 8}" x2="{w - 24}" y2="{y + 8}" stroke="{LINE}"/>')
    write("langs.svg", frame(w, h, "Mapa de linguagens: " + ", ".join(f"{n} {s:.1f}%" for n, _, s in shares), "\n".join(inner), "lg"))


# ------------------------------------------------------------------ escada
def card_ladder(d):
    xp = xp_of(d)
    cur = rank_of(xp)[0]
    n = len(RANKS)
    w, h = W, 190
    step = (w - 124) / (n - 1)
    y0 = 84
    xs = [62 + i * step for i in range(n)]
    inner = [ORB9.path("ESCADA DE MODELOS", 15, 26, 36, CY, track=3), MONO.path("DO BASELINE AO LLM", 11, w - 26, 36, DIM, "end", track=3),
             f'<line x1="{xs[0]}" y1="{y0}" x2="{xs[-1]}" y2="{y0}" stroke="{LINE}" stroke-width="4" stroke-linecap="round"/>',
             f'<line x1="{xs[0]}" y1="{y0}" x2="{xs[cur]}" y2="{y0}" stroke="url(#cyanld)" stroke-width="4" stroke-linecap="round" filter="url(#glowld)"/>']
    for i, (mn, pat, mod, side) in enumerate(RANKS):
        x = xs[i]
        col = CY if i <= cur else DIM
        fill = (CY if side == "a" else VI) if i <= cur else "#0b1226"
        stroke = CY if side == "a" else VI
        pulse = '<animate attributeName="r" values="10;14;10" dur="2s" repeatCount="indefinite"/>' if i == cur else ""
        inner.append(MONO.path(num(mn), 10, x, y0 - 22, MUT, "middle"))
        inner.append(f'<circle cx="{x}" cy="{y0}" r="{10 if i == cur else 8}" fill="{fill}" stroke="{stroke}" stroke-width="2" {"filter=\"url(#glowld)\"" if i <= cur else ""}>{pulse}</circle>')
        inner.append(INT6.path(mod, 11, x, y0 + 34, "#ffffff" if i == cur else "#a9b9de", "middle", max_w=step - 8))
        inner.append(MONO.path(pat, 9, x, y0 + 50, CYH if i == cur else DIM, "middle", track=1, max_w=step - 8))
    xc = xs[cur]
    inner.append(f'<polygon points="{xc - 6},{y0 + 66} {xc + 6},{y0 + 66} {xc},{y0 + 57}" fill="{AM}"/>')
    tw = ORB9.width("VOCÊ ESTÁ AQUI", 10, 2)
    inner.append(ORB9.path("VOCÊ ESTÁ AQUI", 10, min(max(xc, 16 + tw / 2), w - 16 - tw / 2), y0 + 82, AM, "middle", track=2))
    write("ladder.svg", frame(w, h, f"Escada de modelos: posição atual {RANKS[cur][2]}", "\n".join(inner), "ld"))


def badge_followers(d):
    write("badge-followers.svg", badge("seguidores", str(d["followers"]), VI, "fl"))


# ------------------------------------------------------------------ laboratorio de estatistica
def series(d):
    cnt = np.array([c for _, c in d["days"]], dtype=float)
    dates = [x for x, _ in d["days"]]
    wd = np.array([x.isoweekday() % 7 for x in dates])
    nweeks = len(cnt) // 7
    weekly = cnt[len(cnt) - nweeks * 7:].reshape(nweeks, 7).sum(1)
    return cnt, wd, weekly


def stat_frame(w, h, title, sub, inner, uid, alt):
    head = [ORB9.path(title, 13, 24, 34, CY, track=2.6, max_w=w - 48), MONO.path(sub, 10, 24, 52, DIM, track=.8, max_w=w - 48)]
    write(f"{uid}.svg", frame(w, h, alt, "\n".join(head + inner), uid))


def stat_trend(d):
    cnt, wd, weekly = series(d)
    sm = smooth(list(weekly), 3)
    mean, lo, hi, slope = forecast_linear(list(weekly), 8, anchor=sm[-1])
    w, h = W, 320
    inner = [chart(list(weekly), sm, (mean, lo, hi), (30, 92, 580, 170), "tr", loop=14, t0=0.2)]
    tiles = [("MÉDIA SEMANAL", f"{weekly.mean():.1f}".replace(".", ","), CY), ("TENDÊNCIA / SEM", f"{slope:+.2f}".replace(".", ","), CO),
             ("PREVISÃO · 8 SEM", num(sum(mean)), LI)]
    for i, (lab, val, col) in enumerate(tiles):
        ty = 78 + i * 74
        inner.append(f'<rect x="650" y="{ty}" width="226" height="64" rx="8" fill="#0a1328" stroke="{LINE}"/>')
        inner.append(MONO.path(lab, 10, 666, ty + 22, MUT, track=1.6))
        inner.append(ORB9.path(val, 24, 666, ty + 52, col, max_w=190))
    inner.append(MONO.path("regressão linear sobre a média semanal · faixa = intervalo de confiança de 95%", 11, 30, h - 22, DIM, track=.4))
    stat_frame(w, h, "TENDÊNCIA E PREVISÃO", "contribuições por semana · pontos = semanas · linha = média móvel de 3 semanas", inner, "trend",
               f"Tendência de {slope:+.2f} contribuições por semana; previsão de {sum(mean):.0f} nas próximas 8 semanas")


def stat_dist(d):
    cnt, wd, weekly = series(d)
    w, h = 445, 260
    cap = 10
    c = np.minimum(cnt, cap).astype(int)
    hist = np.bincount(c, minlength=cap + 1)
    dens = hist / hist.sum()
    bw = 1.06 * cnt.std() * len(cnt) ** (-1 / 5) or 1
    xs = np.linspace(0, cap, 120)
    kde = np.array([np.mean(np.exp(-0.5 * ((x - cnt) / bw) ** 2) / (bw * math.sqrt(2 * math.pi))) for x in xs])
    x0, y0, pw, ph = 36, 214, 380, 130
    ymax = max(dens.max(), kde.max()) * 1.1
    bwid = pw / (cap + 1)
    inner = []
    for k in range(4):
        gy = y0 - ph * k / 3
        inner.append(f'<line x1="{x0}" y1="{gy:.0f}" x2="{x0 + pw}" y2="{gy:.0f}" stroke="{LINE}"/>')
    for i, v in enumerate(dens):
        hh = ph * v / ymax
        inner.append(grow_bar(x0 + i * bwid + 3, y0, bwid - 6, hh, CY, .04 + i * .02, 14, op=.8))
        inner.append(MONO.path(str(i) if i < cap else f"{cap}+", 9, x0 + i * bwid + bwid / 2, y0 + 14, MUT, "middle"))
    pts = [(x0 + bwid / 2 + x * bwid, y0 - ph * v / ymax) for x, v in zip(xs, kde)]
    inner.append(f'<clipPath id="kdec"><rect x="{x0}" y="60" width="0" height="180">{loop_anim("width", [0, 0, pw, pw, 0], [0, .3, .5, .95, 1], 14)}</rect></clipPath>'
                 f'<path d="{curve(pts[::4])}" fill="none" stroke="{CO}" stroke-width="2.4" clip-path="url(#kdec)"/>')
    mu, med = cnt.mean(), float(np.median(cnt))
    for val, col in [(mu, AM), (med, LI)]:
        xx = x0 + bwid / 2 + min(val, cap) * bwid
        inner.append(f'<line x1="{xx:.1f}" y1="{y0 - ph - 6}" x2="{xx:.1f}" y2="{y0}" stroke="{col}" stroke-dasharray="4 4" stroke-width="1.6"/>')
    xcur = x0
    for txt, col in [(f"média {mu:.2f}".replace(".", ","), AM), (f"mediana {med:.0f}", LI), (f"desvio {cnt.std():.2f}".replace(".", ","), MUT)]:
        inner.append(MONO.path(txt, 11, xcur, 242, col, track=.5))
        xcur += MONO.width(txt, 11, .5) + 14
    inner.append(MONO.path(f"dias ativos {np.mean(cnt > 0) * 100:.0f}%", 11, w - 22, 242, LI, "end", track=.6))
    inner.append(MONO.path("contribuições no dia", 9, x0 + pw, 71 + 4, DIM, "end"))
    stat_frame(w, h, "DISTRIBUIÇÃO", "contribuições por dia · histograma + densidade (KDE)", inner, "dist",
               f"Distribuição diária: média {mu:.2f}, mediana {med:.0f}, desvio {cnt.std():.2f}, dias ativos {np.mean(cnt > 0) * 100:.0f}%")


def stat_weekday(d):
    cnt, wd, weekly = series(d)
    w, h = 445, 260
    x0, y0, pw, ph = 36, 206, 384, 118
    groups = [cnt[wd == k] for k in range(7)]
    means = [g.mean() if len(g) else 0 for g in groups]
    ymax = max(np.percentile(g, 95) if len(g) else 1 for g in groups) * 1.25 or 1
    best = int(np.argmax(means))
    sx = pw / 7
    inner = []
    for k in range(4):
        gy = y0 - ph * k / 3
        inner.append(f'<line x1="{x0}" y1="{gy:.0f}" x2="{x0 + pw}" y2="{gy:.0f}" stroke="{LINE}"/>')
    for k, g in enumerate(groups):
        cx = x0 + sx * k + sx / 2
        col = LI if k == best else CY
        q1, med, q3 = np.percentile(g, [25, 50, 75])
        iqr = q3 - q1
        lo_w, hi_w = max(g.min(), q1 - 1.5 * iqr), min(g.max(), q3 + 1.5 * iqr)
        Y = lambda v: y0 - ph * min(v, ymax) / ymax
        t = .05 + k * .05
        inner.append(f'<g opacity="0">{loop_anim("opacity", [0, 0, 1, 1, 0], [0, t, t + .1, .95, 1], 14)}'
                     f'<line x1="{cx}" y1="{Y(lo_w):.1f}" x2="{cx}" y2="{Y(hi_w):.1f}" stroke="{col}" stroke-width="1.6"/>'
                     f'<line x1="{cx - 8}" y1="{Y(lo_w):.1f}" x2="{cx + 8}" y2="{Y(lo_w):.1f}" stroke="{col}" stroke-width="1.6"/>'
                     f'<line x1="{cx - 8}" y1="{Y(hi_w):.1f}" x2="{cx + 8}" y2="{Y(hi_w):.1f}" stroke="{col}" stroke-width="1.6"/>'
                     f'<rect x="{cx - 17}" y="{Y(q3):.1f}" width="34" height="{max(Y(q1) - Y(q3), 2):.1f}" rx="3" fill="{col}" fill-opacity=".25" stroke="{col}" stroke-width="1.8"/>'
                     f'<line x1="{cx - 17}" y1="{Y(med):.1f}" x2="{cx + 17}" y2="{Y(med):.1f}" stroke="#ffffff" stroke-width="2.4"/>'
                     f'<polygon points="{cx},{Y(means[k]) - 5:.1f} {cx + 5},{Y(means[k]):.1f} {cx},{Y(means[k]) + 5:.1f} {cx - 5},{Y(means[k]):.1f}" fill="{AM}"/></g>')
        inner.append(MONO.path(WD[k], 10, cx, y0 + 16, LI if k == best else MUT, "middle", track=1))
    inner.append(MONO.path(f"dia mais ativo: {WD_FULL[best]} · média {means[best]:.1f}".replace(".", ","), 11, x0, 242, MUT, track=.6))
    inner.append(f'<polygon points="{w - 156},242 {w - 151},237 {w - 146},242 {w - 151},247" fill="{AM}"/>' + MONO.path("média", 10, w - 140, 246, MUT) + f'<line x1="{w - 94}" y1="242" x2="{w - 80}" y2="242" stroke="#ffffff" stroke-width="2.4"/>' + MONO.path("mediana", 10, w - 74, 246, MUT))
    stat_frame(w, h, "RITMO SEMANAL", "boxplot de contribuições por dia da semana", inner, "weekday", f"Dia mais ativo: {WD_FULL[best]}, média {means[best]:.1f} contribuições")


def acf(x, nlags):
    x = x - x.mean()
    den = (x * x).sum() or 1
    return np.array([(x[:-k] * x[k:]).sum() / den for k in range(1, nlags + 1)])


def stat_acf(d):
    cnt, wd, weekly = series(d)
    w, h = 445, 260
    L = 28
    r = acf(cnt, L)
    band = 1.96 / math.sqrt(len(cnt))
    x0, y0, pw, ph = 36, 122, 384, 54
    ymax = max(abs(r).max(), band) * 1.2
    sx = pw / L
    inner = [f'<line x1="{x0}" y1="{y0}" x2="{x0 + pw}" y2="{y0}" stroke="{MUT}" stroke-opacity=".6"/>']
    for sgn in (1, -1):
        yy = y0 - sgn * ph * band / ymax
        inner.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0 + pw}" y2="{yy:.1f}" stroke="{CO}" stroke-dasharray="5 4" stroke-opacity=".8"/>')
    for k, v in enumerate(r):
        cx = x0 + sx * k + sx / 2
        hh = ph * abs(v) / ymax
        sig = abs(v) > band
        col = LI if (k + 1) % 7 == 0 and sig else (CY if sig else DIM)
        t = .04 + k * .018
        kk = [0, t, t + .1, .95, 1]
        yb = y0
        tipy = y0 - ph * v / ymax
        inner.append(f'<line x1="{cx:.1f}" y1="{y0}" x2="{cx:.1f}" y2="{y0}" stroke="{col}" stroke-width="3" stroke-linecap="round">{loop_anim("y2", [y0, y0, f"{tipy:.1f}", f"{tipy:.1f}", y0], kk, 14)}</line>')
        inner.append(f'<circle cx="{cx:.1f}" cy="{y0}" r="3.2" fill="{col}">{loop_anim("cy", [y0, y0, f"{tipy:.1f}", f"{tipy:.1f}", y0], kk, 14)}</circle>')
        if (k + 1) % 7 == 0:
            inner.append(MONO.path(f"lag {k + 1}", 9, cx, y0 + ph + 20, LI if sig else MUT, "middle"))
    inner.append(MONO.path("autocorrelação (ACF) · lags de 1 a 28 dias", 10, x0, y0 + ph + 40, DIM, track=.4))
    top = int(np.argmax(r[1:]) + 1) + 1 if len(r) > 1 else 1
    sig7 = abs(r[6]) > band
    msg = f"r(7) = {r[6]:.2f}".replace(".", ",") + ("  ·  ritmo semanal" if sig7 else "  ·  sem ritmo semanal claro")
    inner.append(MONO.path(msg, 11, x0, 242, LI if sig7 else MUT, track=.6))
    inner.append(MONO.path("tracejado = banda de 95%", 10, w - 22, 242, CO, "end"))
    stat_frame(w, h, "AUTOCORRELAÇÃO", "o hoje depende do ontem? e de uma semana atrás?", inner, "acf", f"Autocorrelação das contribuições diárias; r no lag 7 = {r[6]:.2f}")


def stat_corr(d):
    cnt, wd, weekly = series(d)
    w, h = 445, 260
    n = len(cnt)
    t0 = 14
    y = cnt[t0:]
    lag1, lag7, lag14 = cnt[t0 - 1:n - 1], cnt[t0 - 7:n - 7], cnt[t0 - 14:n - 14]
    roll = np.array([cnt[i - 7:i].mean() for i in range(t0, n)])
    names = ["HOJE", "LAG 1", "LAG 7", "LAG 14", "MÉDIA 7D"]
    M = np.corrcoef(np.vstack([y, lag1, lag7, lag14, roll]))
    M = np.nan_to_num(M)
    x0, y0, cs = 132, 80, 30
    inner = []
    for i, nm in enumerate(names):
        inner.append(MONO.path(nm, 9.5, x0 - 8, y0 + i * cs + cs / 2 + 3, MUT, "end", track=.8))
        inner.append(MONO.path(["HOJE", "L1", "L7", "L14", "M7D"][i], 9, x0 + i * cs + cs / 2, y0 - 8, MUT, "middle", track=.3))
    for i in range(5):
        for j in range(5):
            v = M[i, j]
            col = CY if v >= 0 else CO
            op = .12 + .78 * abs(v)
            t = (i + j) * .025 + .04
            inner.append(f'<g opacity="0">{loop_anim("opacity", [0, 0, 1, 1, 0], [0, t, t + .08, .95, 1], 14)}'
                         f'<rect x="{x0 + j * cs + 1.5}" y="{y0 + i * cs + 1.5}" width="{cs - 3}" height="{cs - 3}" rx="5" fill="{col}" fill-opacity="{op:.2f}"/>'
                         + MONO7.path(f"{v:.2f}".replace(".", ","), 9, x0 + j * cs + cs / 2, y0 + i * cs + cs / 2 + 3, "#ffffff", "middle") + "</g>")
    best = int(np.argmax(np.abs(M[0, 1:]))) + 1
    inner.append(MONO.path(f"melhor preditor de hoje: {names[best].lower()} (r = {M[0, best]:.2f})".replace(".", ","), 11, 24, 246, LI, track=.4, max_w=w - 48))
    stat_frame(w, h, "MATRIZ DE CORRELAÇÃO", "features de previsão · Pearson", inner, "corr", f"Melhor preditor das contribuições de hoje: {names[best]}, r = {M[0, best]:.2f}")


def card_quotes():
    """Sorteia frases do banco (seed = dia) e mostra cada uma por 18 s."""
    import maxims
    n, per = 14, 18
    seed = int(dt.date.today().strftime("%Y%m%d"))
    qs = maxims.pick(n, seed)
    W_, h = 900, 130
    T = n * per
    fade = 0.7 / T
    inner = [ORB9.path("MÁXIMAS DE DADOS", 12, 28, 34, CY, track=3.5), f'<line x1="28" y1="46" x2="{W_ - 28}" y2="46" stroke="{LINE}"/>']
    for i, qt in enumerate(qs):
        s_, e_ = i / n, (i + 1) / n
        if i == 0:
            kt, vals = [0, fade, e_ - fade, e_, 1], [1, 1, 1, 0, 0]
        elif i == n - 1:
            kt, vals = [0, s_, s_ + fade, 1], [0, 0, 1, 1]
        else:
            kt, vals = [0, s_, s_ + fade, e_ - fade, e_, 1], [0, 0, 1, 1, 0, 0]
        lines = INT6.wrap(qt, 19, 800)
        g = [INT6.path(l, 19, W_ / 2, 84 + j * 26 - (len(lines) - 1) * 13 + 10, "#e6f1ff", "middle") for j, l in enumerate(lines)]
        g.append(MONO.path(f"frase {maxims.POOL.index(qt) + 1} de {len(maxims.POOL)}", 10, W_ - 30, h - 14, DIM, "end"))
        inner.append(f'<g opacity="0">{loop_anim("opacity", vals, kt, T)}{"".join(g)}</g>')
    write("quotes.svg", frame(W_, h, "Máximas originais sobre dados e modelos: " + " ".join(qs), "\n".join(inner), "qt", corners=False))


def main():
    d = demo() if DEMO else collect()
    card_rank(d); card_langs(d); card_ladder(d); badge_followers(d)
    stat_trend(d); stat_dist(d); stat_weekday(d); stat_acf(d); stat_corr(d)
    card_quotes()


if __name__ == "__main__":
    main()
