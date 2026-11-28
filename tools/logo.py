#!/usr/bin/env python3
"""Writes the Rockcat Labs logo files into logo/ from the mark in tools/build.py. Needs rsvg-convert."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from build import MARK_PATHS, TAN
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "logo"); os.makedirs(OUT, exist_ok=True)
G = 'fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"'
def mark(color, w=10, bg=None):
    r = '<rect width="200" height="200" rx="44" fill="%s"/>' % bg if bg else ''
    inner = '<g transform="translate(100 106) scale(.8) translate(-100 -103)" %s>%s</g>' % (G % (color, w + 4), MARK_PATHS) if bg else '<g %s>%s</g>' % (G % (color, w), MARK_PATHS)
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">%s%s</svg>' % (r, inner)
def lockup(color, text):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 200"><g %s>%s</g>'
            '<text x="226" y="132" font-family="Barlow Condensed, Arial Narrow, sans-serif" font-weight="700" font-size="112" fill="%s">Rockcat Labs</text></svg>') % (G % (color, 10), MARK_PATHS, text)
OG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#141110"/>'
      '<g transform="translate(110 175) scale(1.4)" %s>%s</g>'
      '<text x="460" y="300" font-family="Inter, Segoe UI, sans-serif" font-weight="700" font-size="92" fill="#F3E6CF" letter-spacing="-2">Rockcat Labs</text>'
      '<text x="464" y="370" font-family="Inter, Segoe UI, sans-serif" font-size="34" fill="#BFB3A2">Trail Dash and the Trail Dash Detector</text>'
      '<text x="464" y="420" font-family="Inter, Segoe UI, sans-serif" font-size="30" fill="#E8D0A6">Coming soon</text></svg>') % (G % (TAN, 10), MARK_PATHS)
files = {
  "og-image.svg": OG,
  "rockcat-mark-tan.svg": mark(TAN),
  "rockcat-mark-dark.svg": mark("#231B15"),
  "rockcat-icon.svg": mark(TAN, bg="#141110"),
  "rockcat-lockup-on-dark.svg": lockup(TAN, "#F3E6CF"),
  "rockcat-lockup-on-light.svg": lockup("#7A6247", "#231B15"),
}
for n, s in files.items():
    open(os.path.join(OUT, n), "w").write(s)
for src, sizes in (("rockcat-mark-tan.svg", (512, 1024)), ("rockcat-icon.svg", (180, 512, 1024))):
    for px in sizes:
        subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), os.path.join(OUT, src), "-o",
                        os.path.join(OUT, src.replace(".svg", "-%d.png" % px))], check=True)
subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", os.path.join(OUT, "og-image.svg"), "-o", os.path.join(OUT, "og-image.png")], check=True)
print("logo files:", sorted(os.listdir(OUT)))
