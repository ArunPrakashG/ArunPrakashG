#!/usr/bin/env python3
"""Draw assets/banner.svg. The letters become outlines, because GitHub does not load fonts for pictures.

uv run --with fonttools --with brotli python scripts/build_static.py <path to Mona Sans variable font>
"""
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

LIME, PAPER, INK = "#dcff3d", "#ece9e2", "#0b0b0c"
OUT = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"


def outline(text, x, base, cap=None, size=None, wght=400, wdth=100, track=0):
    """Path data for the text with its left edge on x, and where it ends."""
    font = TTFont(sys.argv[1])
    axes = {a.axisTag: (a.minValue, a.maxValue) for a in font["fvar"].axes}
    want = {"wght": wght, "wdth": wdth}
    font = instantiateVariableFont(font, {t: min(max(want.get(t, lo), lo), hi) for t, (lo, hi) in axes.items()})
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    box = BoundsPen(glyphs)
    glyphs[cmap[ord("H")]].draw(box)
    scale = cap / box.bounds[3] if cap else size / font["head"].unitsPerEm
    first = BoundsPen(glyphs)
    glyphs[cmap[ord(text[0])]].draw(first)
    x -= first.bounds[0] * scale
    pen, end = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x
    for ch in text:
        g = glyphs[cmap[ord(ch)]]
        b = BoundsPen(glyphs)
        g.draw(b)
        g.draw(TransformPen(pen, (scale, 0, 0, -scale, x, base)))
        if b.bounds:
            end = x + b.bounds[2] * scale
        x += g.width * scale + track
    return pen.getCommands(), end


BASE, CAP = 206, 100
arun, end = outline("ARUN", 48, BASE, cap=CAP, wght=900, wdth=75)
prakash, right = outline("PRAKASH", end + 22, BASE, cap=CAP * 0.86, wght=200, wdth=125)
role, _ = outline("Product engineer in Kerala, India", 48, 258, size=22, wght=500)
curious, _ = outline("Still curious.", 0, 258, size=22, wght=500)
R = 34
ball = right - 42
rest = BASE - CAP * 0.86 - R
_, w = outline("Still curious.", 0, 0, size=22, wght=500)

OUT.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" width="1000" height="300" role="img" aria-labelledby="t d">
<title id="t">Arun Prakash</title>
<desc id="d">Product engineer in Kerala, India. Still curious.</desc>
<defs>
<clipPath id="card"><rect width="1000" height="300" rx="18"/></clipPath>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{ball:.0f}" cy="{rest:.0f}" r="420"><stop offset="0" stop-color="{LIME}" stop-opacity=".2"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<radialGradient id="lit" gradientUnits="userSpaceOnUse" cx="{ball:.0f}" cy="{rest:.0f}" r="900"><stop offset="0" stop-color="#fbf9f0"/><stop offset=".45" stop-color="{PAPER}"/><stop offset="1" stop-color="#8d887d"/></radialGradient>
</defs>
<style>
.ball{{animation:drop 1.7s linear both}}
@keyframes drop{{
0%{{transform:translateY(-{rest + R:.0f}px);animation-timing-function:cubic-bezier(.5,0,1,.6)}}
34%{{transform:translateY(0);animation-timing-function:cubic-bezier(0,.4,.5,1)}}
54%{{transform:translateY(-34px);animation-timing-function:cubic-bezier(.5,0,1,.6)}}
74%{{transform:translateY(0);animation-timing-function:cubic-bezier(0,.4,.5,1)}}
87%{{transform:translateY(-9px);animation-timing-function:cubic-bezier(.5,0,1,.6)}}
100%{{transform:translateY(0)}}}}
@media (prefers-reduced-motion:reduce){{.ball{{animation:none}}}}
</style>
<g clip-path="url(#card)">
<rect width="1000" height="300" fill="{INK}"/><rect width="1000" height="300" fill="url(#glow)"/>
<path fill="url(#lit)" d="{arun}{prakash}"/>
<path fill="{PAPER}" d="{role}"/>
<path fill="#a5a198" transform="translate({right - w:.1f} 0)" d="{curious}"/>
<circle class="ball" cx="{ball:.1f}" cy="{rest:.1f}" r="{R}" fill="{LIME}"/>
</g>
</svg>
""", encoding="utf-8")
print("right edge", round(right), "bytes", OUT.stat().st_size)
