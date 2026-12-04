"""Utilitarios compartilhados: texto em contornos (sem depender de fontes do navegador),
paleta, moldura dos cards e animacoes em loop (SMIL, funciona dentro de <img> no GitHub).
Dependencia: fonttools.
"""
import json
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
PROFILE = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))

# paleta: ciano = dado, coral = previsao, violeta = modelo, lima = acerto
CY, CYH, VI, LI, CO, AM = "#22d3ee", "#67e8f9", "#a78bfa", "#a3e635", "#ff7b72", "#fbbf24"
TXT, MUT, DIM, LINE = "#e6edf3", "#8ea3d6", "#5d6f9c", "#1b2745"


class Font:
    def __init__(self, filename):
        self.f = TTFont(FONTS / filename)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]

    def adv(self, ch):
        g = self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
        return self.hmtx[g][0] / self.upm

    def width(self, text, size, track=0):
        return sum(self.adv(c) * size + track for c in text) - (track if text else 0)

    def path(self, text, size, x, y, fill, anchor="start", track=0, max_w=None, extra=""):
        w = self.width(text, size, track)
        if max_w and w > max_w:
            k = max_w / w
            size, track, w = size * k, track * k, max_w
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        s = size / self.upm
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}")
        cx = x
        for ch in text:
            name = self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
            if ch != " ":
                self.gs[name].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            cx += self.adv(ch) * size + track
        d = pen.getCommands()
        return f'<path d="{d}" fill="{fill}" {extra}/>' if d else ""

    def wrap(self, text, size, max_w, track=0):
        lines, cur = [], ""
        for word in text.split():
            t = (cur + " " + word).strip()
            if self.width(t, size, track) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


ORB9 = Font("orbitron-latin-900-normal.woff")
ORB7 = Font("orbitron-latin-700-normal.woff")
INT4 = Font("inter-latin-400-normal.woff")
INT6 = Font("inter-latin-600-normal.woff")
MONO = Font("jetbrains-mono-latin-400-normal.woff")
MONO7 = Font("jetbrains-mono-latin-700-normal.woff")


def num(n):
    return f"{int(n):,}".replace(",", ".")


def frame(w, h, title, inner, uid, accent=CY, corners=True, scan=True, radius=12):
    corner = (f'<path d="M10 28V10h18M{w-28} 10h18v18M{w-10} {h-28}v18h-18M28 {h-10}H10v-18" fill="none" stroke="{accent}" stroke-width="2"/>'
              if corners else "")
    scanline = (f'<rect y="-60" width="{w}" height="60" fill="url(#scan{uid})"><animate attributeName="y" values="-60;{h}" dur="6s" repeatCount="indefinite"/></rect>'
                if scan else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050b17"/><stop offset="1" stop-color="#0b1530"/></linearGradient>
<linearGradient id="scan{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}" stop-opacity=".10"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>
<linearGradient id="cyan{uid}" x1="0" x2="1"><stop offset="0" stop-color="#0891b2"/><stop offset="1" stop-color="{CYH}"/></linearGradient>
<linearGradient id="coral{uid}" x1="0" x2="1"><stop offset="0" stop-color="#e5484d"/><stop offset="1" stop-color="#ffb4ae"/></linearGradient>
<linearGradient id="violet{uid}" x1="0" x2="1"><stop offset="0" stop-color="#7c3aed"/><stop offset="1" stop-color="#d8b4fe"/></linearGradient>
<linearGradient id="lime{uid}" x1="0" x2="1"><stop offset="0" stop-color="#65a30d"/><stop offset="1" stop-color="#d9f99d"/></linearGradient>
<pattern id="grid{uid}" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="{CY}" stroke-opacity=".05"/></pattern>
<filter id="glow{uid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="clip{uid}"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>
</defs>
<g clip-path="url(#clip{uid})">
<rect width="{w}" height="{h}" fill="url(#bg{uid})"/>
<rect width="{w}" height="{h}" fill="url(#grid{uid})"/>
{scanline}
{inner}
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{radius}" fill="none" stroke="{accent}" stroke-opacity=".5"/>
{corner}
</svg>
"""


def loop_anim(attr, values, keytimes, dur, begin="0s", extra=""):
    return (f'<animate attributeName="{attr}" values="{";".join(str(v) for v in values)}" '
            f'keyTimes="{";".join(str(k) for k in keytimes)}" dur="{dur}s" begin="{begin}" repeatCount="indefinite" {extra}/>')


def curve(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def smooth(s, k=3):
    out = []
    for i in range(len(s)):
        w = s[max(0, i - k // 2): i + k // 2 + 1]
        out.append(sum(w) / len(w))
    return out


def forecast_linear(series, h=8, anchor=None):
    """Regressao linear com intervalo de confianca de 95%; ancora opcional na ultima media movel."""
    n = len(series)
    xs = list(range(n))
    xb, yb = sum(xs) / n, sum(series) / n
    sxx = sum((x - xb) ** 2 for x in xs) or 1
    b = sum((x - xb) * (y - yb) for x, y in zip(xs, series)) / sxx
    a = yb - b * xb
    sigma = math.sqrt(sum((y - (a + b * x)) ** 2 for x, y in zip(xs, series)) / max(1, n - 2))
    mean, lo, hi = [], [], []
    for k in range(h):
        x = n + k
        m = a + b * x
        if anchor is not None:
            m += (anchor - (a + b * (n - 1))) * 0.75 ** (k + 1)
        half = 1.96 * sigma * math.sqrt(1 + 1 / n + (x - xb) ** 2 / sxx)
        mean.append(max(0, m)); lo.append(max(0, m - half)); hi.append(m + half)
    return mean, lo, hi, b


def chart(raw, hist, fc, box, uid, loop=None, t0=0.3, points=True, labels=True, hist_color=CY, fc_color=CO, hist_frac=0.35, fc_frac=0.2):
    """Serie historica + previsao com IC. loop=None: anima uma vez; loop=N: repete a cada N segundos."""
    x, y, w, h = box
    mean, lo, hi = fc
    n, m = len(hist), len(mean)
    total = n + m - 1
    ymax = max(max(raw), max(hi)) * 1.08 or 1
    px = lambda i: x + w * i / total
    py = lambda v: y + h - h * v / ymax
    hp = [(px(i), py(v)) for i, v in enumerate(hist)]
    fp = [(px(n - 1), py(hist[-1]))] + [(px(n + k), py(v)) for k, v in enumerate(mean)]
    up = [(px(n - 1), py(hist[-1]))] + [(px(n + k), py(v)) for k, v in enumerate(hi)]
    dn = [(px(n - 1), py(hist[-1]))] + [(px(n + k), py(v)) for k, v in enumerate(lo)]
    band = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in up) + " L" + " L".join(f"{a:.1f},{b:.1f}" for a, b in reversed(dn)) + " Z"
    area = curve(hp) + f" L{hp[-1][0]:.1f},{y + h:.1f} L{hp[0][0]:.1f},{y + h:.1f} Z"
    xt = hp[-1][0]
    wh, wf = xt - x + 8, x + w - xt + 8
    if loop:
        a1, a2 = hist_frac, hist_frac + fc_frac
        ah = loop_anim("width", [0, wh, wh, 0], [0, a1, 0.97, 1], loop, f"{t0}s")
        af = loop_anim("width", [0, 0, wf, wf, 0], [0, a1, a2, 0.97, 1], loop, f"{t0}s")
        dot_op = loop_anim("opacity", [0, 0, 1, 1, 0], [0, a1, a1 + 0.02, 0.97, 1], loop, f"{t0}s")
    else:
        ah = f'<animate attributeName="width" from="0" to="{wh:.1f}" dur="2.4s" begin="{t0}s" fill="freeze"/>'
        af = f'<animate attributeName="width" from="0" to="{wf:.1f}" dur="1.5s" begin="{t0 + 2.4}s" fill="freeze"/>'
        dot_op = f'<set attributeName="opacity" to="1" begin="{t0 + 2.4}s"/>'
    o = [f'<defs><linearGradient id="{uid}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hist_color}" stop-opacity=".30"/><stop offset="1" stop-color="{hist_color}" stop-opacity="0"/></linearGradient>'
         f'<clipPath id="{uid}h"><rect x="{x - 8}" y="{y - 16}" width="0" height="{h + 32}">{ah}</rect></clipPath>'
         f'<clipPath id="{uid}f"><rect x="{xt:.1f}" y="{y - 16}" width="0" height="{h + 32}">{af}</rect></clipPath></defs>']
    for k in range(5):
        gy = y + h * k / 4
        o.append(f'<line x1="{x}" y1="{gy:.1f}" x2="{x + w}" y2="{gy:.1f}" stroke="{LINE}" stroke-opacity=".8"/>')
    o.append(f'<g clip-path="url(#{uid}h)"><path d="{area}" fill="url(#{uid}g)"/>')
    if points:
        o += [f'<circle cx="{px(i):.1f}" cy="{py(v):.1f}" r="1.9" fill="{hist_color}" fill-opacity=".45"/>' for i, v in enumerate(raw)]
    o.append(f'<path d="{curve(hp)}" fill="none" stroke="{hist_color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>')
    o.append(f'<g clip-path="url(#{uid}f)"><path d="{band}" fill="{fc_color}" fill-opacity=".16"/>'
             f'<path d="{curve(fp)}" fill="none" stroke="{fc_color}" stroke-width="2.6" stroke-dasharray="7 6" stroke-linecap="round"/></g>')
    o.append(f'<line x1="{xt:.1f}" y1="{y - 6}" x2="{xt:.1f}" y2="{y + h}" stroke="{MUT}" stroke-dasharray="3 4" stroke-opacity=".8"/>')
    if labels:
        o.append(MONO.path("hoje", 11, xt - 6, y - 10, MUT, "end"))
        o.append(MONO.path("previsão", 11, xt + 6, y - 10, fc_color))
    rep = ""
    if loop:
        rep = f'<animate attributeName="r" values="4;13" dur="1.8s" begin="{t0 + loop * hist_frac}s" repeatCount="indefinite"/>'
    o.append(f'<circle cx="{xt:.1f}" cy="{hp[-1][1]:.1f}" r="4" fill="{hist_color}" opacity="0">{dot_op}</circle>')
    return "\n".join(o)


def hex_pts(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * i - 90)):.1f},{cy + r * math.sin(math.radians(60 * i - 90)):.1f}" for i in range(6))


def badge(label, value, color, uid, w_label=None):
    """Selo de duas partes (rotulo | valor), com texto em contornos."""
    lw = (w_label or int(MONO.width(label, 11, 2.4)) + 28)
    vw = int(MONO7.width(value, 12, 1.6)) + 28
    w, h = lw + vw, 38
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}: {escape(value)}">
<title>{escape(label)}: {escape(value)}</title>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="5" fill="#070d1d" stroke="{color}" stroke-opacity=".6"/>
<rect x="{lw}" y=".5" width="{vw-.5}" height="{h-1}" rx="5" fill="{color}"/><rect x="{lw}" y=".5" width="8" height="{h-1}" fill="{color}"/>
{MONO.path(label.upper(), 11, 14, 24, "#c9d6f5", track=2.4)}
{MONO7.path(value.upper(), 12, lw + vw / 2, 24, "#04101c", "middle", track=1.6)}
</svg>
"""


# ---- animacao por estados (loop): todas as animacoes de um painel compartilham o mesmo relogio T
def seq_anim(attr, states, T, t0=0.06, t1=0.62, hold=0.95, discrete=False):
    """Percorre 'states' de t0 a t1 (fracao do ciclo), segura o ultimo ate 'hold' e volta ao primeiro."""
    n = len(states)
    ks, vs = [0.0], [states[0]]
    for i in range(n):
        ks.append(t0 + (t1 - t0) * i / max(n - 1, 1))
        vs.append(states[i])
    ks += [hold, 1.0]
    vs += [states[-1], states[0]]
    mode = ' calcMode="discrete"' if discrete else ""
    return (f'<animate attributeName="{attr}" values="{";".join(str(v) for v in vs)}" '
            f'keyTimes="{";".join(f"{k:.4f}" for k in ks)}" dur="{T}s" repeatCount="indefinite"{mode}/>')


def window_group(content, i, n, T, t0=0.06, t1=0.62, hold=0.95, times=None):
    """Mostra 'content' apenas no estado i de n (troca discreta). 'times' = instantes (fracao) de cada estado."""
    ts = times or [t0 + (t1 - t0) * k / max(n - 1, 1) for k in range(n)]
    a = ts[i]
    b = ts[i + 1] if i + 1 < n else hold
    if i == 0:
        ks, vs = [0, b, 1], [1, 0, 0]
    else:
        ks, vs = [0, a, b, 1], [0, 1, 0, 0]
    return (f'<g opacity="0"><animate attributeName="opacity" values="{";".join(str(v) for v in vs)}" '
            f'keyTimes="{";".join(f"{k:.4f}" for k in ks)}" dur="{T}s" repeatCount="indefinite" calcMode="discrete"/>{content}</g>')


def panel(w, h, title, sub, inner, uid, alt, out):
    head = [ORB9.path(title, 13, 24, 34, CY, track=2.4, max_w=w - 48), MONO.path(sub, 10, 24, 52, DIM, track=.6, max_w=w - 48)]
    (out / f"{uid}.svg").write_text(frame(w, h, alt, "\n".join(head + list(inner)), uid), encoding="utf-8")
    print("ok", f"{uid}.svg")
