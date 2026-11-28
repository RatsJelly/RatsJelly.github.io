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
files = {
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
print("logo files:", sorted(os.listdir(OUT)))
