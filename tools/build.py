#!/usr/bin/env python3
"""Builds the rockcatlabs.com site (GitHub Pages) into the repo root.

Each page is self-contained (its CSS is inlined), so it previews anywhere.
Edit the text here, then run:  python3 tools/build.py
Site version is in SITE_VERSION; bump it on every change. Beta numbering from 0.0.1b (owner, 2026-12-03):
the last number rolls over at 99 (0.0.99b -> 0.1.0b). Every site version before that is alpha (v1.12.9a and older).
"""
import math, os, html, json
import versions_page

SITE_VERSION = "0.0.2b"
# Set True once rockcatlabs.com is bought and verified in GitHub: writes the CNAME file for the custom domain.
USE_DOMAIN = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL = "support@rockcatlabs.com"
# Web3Forms access key for the support form (public by design; messages go to EMAIL). Empty = the form opens the visitor's email app instead.
WEB3FORMS_KEY = ""
GITHUB = "https://github.com/RatsJelly/trail-dash"
FLASHER = "https://rockcatlabs.com/trail-dash/"
CHIRP = "https://www.chirpmyradio.com/"  # Dash Detector web installer (web-flasher branch, /docs)

# ---------------------------------------------------------------- drawings
def topo(cx, cy, n, r0, step, seed, stroke, op, sx=1.0, sy=0.62):
    """Irregular contour rings, like a topo map."""
    out = []
    for k in range(n):
        R = r0 + k * step
        pts = []
        for i in range(73):
            t = i / 72 * 2 * math.pi
            r = R * (1 + .07 * math.sin(3 * t + seed + k * .35) + .05 * math.sin(5 * t + 2 * seed - k * .2))
            pts.append("%.1f,%.1f" % (cx + r * math.cos(t) * sx, cy + r * math.sin(t) * sy))
        out.append('<path d="M%sZ" fill="none" stroke="%s" stroke-opacity="%.2f" stroke-width="1"/>' % (" L".join(pts), stroke, op))
    return "".join(out)

# Rockcat Labs mark (owner's pick 2026-11-28, option C5): a rock outline shaped like a cat's head, slanted line eyes,
# one solid tan line. Source of truth for every logo file (tools/logo.py writes them from MARK_PATHS).
TAN = "#E8D0A6"
MARK_PATHS = ('<path d="M22,170 L40,104 L56,36 L88,76 L112,76 L144,36 L160,104 L178,170 Z"/>'
              '<path d="M70,114 L90,120 M130,114 L110,120"/>')
MARK = ('<svg class="mark" viewBox="0 0 200 200" aria-hidden="true" fill="none" stroke="%s" stroke-width="10" '
        'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (TAN, MARK_PATHS)

# Trail Dash app icon, from claude/app-icon-source.md (same paths and colours).
CREAM = '#F3E6CF'
GR = {'tan': ('lin', (0, 31, 0, 75), [(0, '#E8D0A6'), (1, '#B7966A')]),
      'red': ('lin', (0, 48, 0, 74), [(0, '#F07A52'), (1, '#C2462A')]),
      'mt': ('lin', (0, 64, 0, 79), [(0, '#BFA175'), (1, '#5A4833')]),
      'hub': ('rad', (52.2, 56.0, 7.4), [(0, '#F4906C'), (1, '#BF4527')])}
EL = [('s', 'M30.62,71.5 A27,27 0 1 1 77.38,71.5', '#FFFFFF', 5.5, .08),
      ('s', 'M30.62,71.5 A27,27 0 1 1 80.2,51.47', 'tan', 5.5, 1),
      ('s', 'M80.74,54.24 A27,27 0 0 1 77.38,71.5', 'red', 5.5, 1),
      ('s', 'M26.76,50.70 A28.2,28.2 0 0 1 75.60,39.87', '#FFFFFF', .9, .28),
      ('s', 'M63.95,56.95 A10,10 0 0 1 62.83,62.69', 'red', 3.2, 1),
      ('s', 'M72.40,56.07 A18.5,18.5 0 0 1 70.33,66.69', 'red', 4.2, 1),
      ('f', 'M37,79 L46.5,68.5 L50.5,72 L57.5,64 L71,79 Z', 'mt', 0, 1),
      ('f', 'M57.5,64 L71,79 L61.5,79 Z', '#000000', 0, .22),
      ('f', 'M46.5,68.5 L50.5,72 L48.6,79 L45.2,79 Z', '#000000', 0, .16),
      ('f', 'M57.5,64 L62,69 L60.2,68.2 L58.6,69.8 L56.8,68.1 L55,69.3 L53.1,69 Z', CREAM, 0, 1),
      ('f', 'M57.5,64 L62,69 L60.2,68.2 L59.4,69 Z', '#000000', 0, .12),
      ('f', 'M46.5,68.5 L49.9,71.5 L48.5,71 L47.3,72.2 L46,71.1 L44.9,71.9 L43.8,71.5 Z', CREAM, 0, 1),
      ('f', 'M55.69,59.41 L69.43,39.62 L54,58 Z', '#D9C6A4', 0, 1),
      ('f', 'M52.31,56.59 L69.43,39.62 L54,58 Z', CREAM, 0, 1),
      ('f', 'M48.4,58 a5.6,5.6 0 1,0 11.2,0 a5.6,5.6 0 1,0 -11.2,0', 'hub', 0, 1),
      ('f', 'M51.9,58 a2.1,2.1 0 1,0 4.2,0 a2.1,2.1 0 1,0 -4.2,0', '#2A231E', 0, 1),
      ('f', 'M50.4,55.6 a1.5,0.9 -35 1,0 3.0,0 a1.5,0.9 -35 1,0 -3.0,0', '#FFFFFF', 0, .35)]

def app_icon(cls, uid):
    d = ''
    for k, (t, c, st) in GR.items():
        s = ''.join('<stop offset="%s" stop-color="%s"/>' % (o, col) for o, col in st)
        if t == 'lin':
            d += '<linearGradient id="%s%s" x1="%s" y1="%s" x2="%s" y2="%s" gradientUnits="userSpaceOnUse">%s</linearGradient>' % (uid, k, *c, s)
        else:
            d += '<radialGradient id="%s%s" cx="%s" cy="%s" r="%s" gradientUnits="userSpaceOnUse">%s</radialGradient>' % (uid, k, *c, s)
    d += ('<radialGradient id="%sbg" cx="54" cy="41" r="76" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3A3029"/>'
          '<stop offset="1" stop-color="#141110"/></radialGradient><clipPath id="%ssq"><rect x="18" y="18" width="72" height="72" rx="17"/></clipPath>') % (uid, uid)
    b = ''
    for k, p, paint, w, op in EL:
        paint = 'url(#%s%s)' % (uid, paint) if paint in GR else paint
        if k == 's':
            b += '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-opacity="%s"/>' % (p, paint, w, op)
        else:
            b += '<path d="%s" fill="%s" fill-opacity="%s"/>' % (p, paint, op)
    return ('<svg class="%s" viewBox="18 18 72 72" role="img" aria-label="Trail Dash app icon"><defs>%s</defs><g clip-path="url(#%ssq)">'
            '<rect width="108" height="108" fill="url(#%sbg)"/><g transform="translate(54 56) scale(1.06) translate(-54 -56)">%s</g></g></svg>') % (cls, d, uid, uid, b)

def mountains(w, base, peaks, fill, snow=True):
    """A ridge from (x, height) peaks, with a shaded far face and snow caps."""
    pts = ["0,%d" % base]
    for x, h in peaks:
        pts.append("%d,%d" % (x, base - h))
    pts.append("%d,%d" % (w, base))
    s = '<path d="M%sZ" fill="%s"/>' % (" L".join(pts), fill)
    if snow:
        for x, h in peaks:
            if h > 120:
                y = base - h
                s += '<path d="M%d,%d L%d,%d L%d,%d L%d,%d L%d,%d Z" fill="#F3E6CF" fill-opacity=".92"/>' % (
                    x, y, x + 30, y + 34, x + 12, y + 28, x - 4, y + 38, x - 26, y + 30)
                s += '<path d="M%d,%d L%d,%d L%d,%d Z" fill="#000" fill-opacity=".18"/>' % (x, y, x + 120, base, x + 40, base)
    return s

HOME_SCENE = ('<svg class="scene" viewBox="0 0 1200 560" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
  '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141110"/><stop offset="1" stop-color="#3A3029"/></linearGradient>'
  '<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#141110" stop-opacity=".85"/><stop offset=".5" stop-color="#141110" stop-opacity="0"/></linearGradient><linearGradient id="gtan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8D0A6"/><stop offset="1" stop-color="#B7966A"/></linearGradient>'
  '<linearGradient id="gred" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F07A52"/><stop offset="1" stop-color="#C2462A"/></linearGradient></defs>'
  '<rect width="1200" height="560" fill="url(#sky)"/>'
  + topo(900, 180, 9, 40, 34, 1.3, '#E8D0A6', .10) +
  # the gauge, rising over the range like a moon
  '<g transform="translate(860 360)"><path d="M-205,118 A236,236 0 1 1 205,118" fill="none" stroke="#fff" stroke-opacity=".06" stroke-width="40" stroke-linecap="round"/>'
  '<path d="M-205,118 A236,236 0 1 1 228,-62" fill="none" stroke="url(#gtan)" stroke-width="40" stroke-linecap="round"/>'
  '<path d="M232,-38 A236,236 0 0 1 205,118" fill="none" stroke="url(#gred)" stroke-width="40" stroke-linecap="round"/>'
  '<path d="M96,-6 A100,100 0 0 1 84,52" fill="none" stroke="#F07A52" stroke-width="16" stroke-linecap="round"/>'
  '<path d="M168,-10 A172,172 0 0 1 150,84" fill="none" stroke="#F07A52" stroke-width="20" stroke-linecap="round" stroke-opacity=".85"/>'
  '<path d="M-18,8 L150,-170 L10,-14 Z" fill="#F3E6CF"/><circle r="34" fill="url(#gred)"/><circle r="12" fill="#2A231E"/></g>'
  + mountains(1200, 470, [(90, 80), (250, 110), (430, 95), (610, 250), (760, 160), (980, 230), (1150, 140)], '#5A4833')
  + mountains(1200, 560, [(60, 50), (300, 70), (520, 90), (720, 190), (940, 110), (1120, 160)], '#2E251E', snow=False) +
  '<rect width="1200" height="560" fill="url(#fade)"/>'
  '<path d="M560,560 C600,520 520,500 590,470 S700,440 660,410" fill="none" stroke="#F3E6CF" stroke-width="4" stroke-dasharray="10 12" stroke-opacity=".55"/>'
  '</svg>')

# Android Auto split screen: the map on the left, Trail Dash on the right.
def gauge(cx, cy, r, frac, label, val):
    a0, a1 = math.radians(210), math.radians(-30)
    a = a0 + (a1 - a0) * frac
    x0, y0 = cx + r * math.cos(a0), cy - r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy - r * math.sin(a1)
    xa, ya = cx + r * math.cos(a), cy - r * math.sin(a)
    xr, yr = cx + r * math.cos(math.radians(10)), cy - r * math.sin(math.radians(10))
    return ('<path d="M%.1f,%.1f A%d,%d 0 1 1 %.1f,%.1f" fill="none" stroke="#3A3029" stroke-width="7" stroke-linecap="round"/>'
            '<path d="M%.1f,%.1f A%d,%d 0 %d 1 %.1f,%.1f" fill="none" stroke="#E8D0A6" stroke-width="7" stroke-linecap="round"/>'
            '<path d="M%.1f,%.1f A%d,%d 0 0 1 %.1f,%.1f" fill="none" stroke="#F07A52" stroke-width="7" stroke-linecap="round"/>'
            '<text x="%d" y="%d" class="gv">%s</text><text x="%d" y="%d" class="gl">%s</text>') % (
        x0, y0, r, r, x1, y1, x0, y0, r, r, 1 if frac > .75 else 0, xa, ya, xr, yr, r, r, x1, y1,
        cx, cy + 8, val, cx, cy + r * .62 + 10, label)

PHONE = ('<svg class="scene phone" viewBox="0 0 660 340" role="img" aria-label="Trail Dash beside Google Maps on an Android Auto screen">'
  '<rect x="4" y="4" width="652" height="332" rx="26" fill="#0B0908" stroke="#5A4833" stroke-width="2"/>'
  '<rect x="18" y="18" width="624" height="304" rx="14" fill="#1C1612"/>'
  '<clipPath id="mapc"><rect x="18" y="18" width="330" height="304" rx="14"/></clipPath><g clip-path="url(#mapc)">'
  '<rect x="18" y="18" width="340" height="304" fill="#2A231E"/>' + topo(180, 170, 10, 18, 20, .6, '#BFA175', .35, 1, .8) +
  '<path d="M60,330 C90,260 160,270 170,210 S240,150 230,90 S300,40 330,20" fill="none" stroke="#F3E6CF" stroke-width="6" stroke-linecap="round"/>'
  '<circle cx="170" cy="210" r="9" fill="#F07A52" stroke="#F3E6CF" stroke-width="3"/>'
  '<rect x="32" y="32" width="190" height="48" rx="10" fill="#141110" fill-opacity=".92"/>'
  '<path d="M48,66 V50 H60 M54,44 L60,50 L54,56" fill="none" stroke="#F3E6CF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
  '<text x="74" y="52" class="t1">0.4 mi</text><text x="74" y="70" class="t2">Turn right onto the forest road</text></g>'
  '<g>' + gauge(420, 108, 46, .38, 'pitch', '4°') + gauge(548, 108, 46, .22, 'roll', '2°') +
  '<text x="372" y="208" class="gl" text-anchor="start">speed</text><text x="372" y="236" class="big">23<tspan class="gl"> mph</tspan></text>'
  '<text x="478" y="208" class="gl" text-anchor="start">coolant</text><text x="478" y="236" class="big">196<tspan class="gl">°F</tspan></text>'
  '<text x="572" y="208" class="gl" text-anchor="start">battery</text><text x="572" y="236" class="big">14.1<tspan class="gl">V</tspan></text>'
  + ''.join('<rect x="%d" y="262" width="38" height="38" rx="9" fill="%s"/><circle cx="%d" cy="281" r="6" fill="none" stroke="%s" stroke-width="2.5"/>' % (
      372 + i * 44, '#F07A52' if i in (0, 3) else '#2E251E', 391 + i * 44, '#141110' if i in (0, 3) else '#BFA175') for i in range(6)) +
  '</g></svg>')

DETECTOR = ('<svg class="scene" viewBox="0 -28 600 408" role="img" aria-label="The Dash Detector case with its two antennas, picking up a tracker, a drone and a camera">'
  + topo(300, 210, 7, 40, 30, 2.1, '#E8D0A6', .12, 1.3, .8) +
  # radio waves
  ''.join('<path d="M%d,150 A%d,%d 0 0 1 %d,150" fill="none" stroke="#F07A52" stroke-opacity="%.2f" stroke-width="5" stroke-linecap="round"/>' % (
      300 - r, r, r, 300 + r, .9 - i * .25) for i, r in enumerate((70, 112, 154))) +
  # antennas
  '<rect x="234" y="70" width="12" height="104" rx="6" fill="#3A3029"/><rect x="354" y="70" width="12" height="104" rx="6" fill="#3A3029"/>'
  '<rect x="230" y="160" width="20" height="18" rx="3" fill="#BFA175"/><rect x="350" y="160" width="20" height="18" rx="3" fill="#BFA175"/>'
  # case: top, front, side
  '<path d="M196,178 L404,178 L432,160 L224,160 Z" fill="#7A6247"/>'
  '<rect x="196" y="178" width="208" height="118" rx="10" fill="#5A4833"/>'
  '<path d="M404,178 L432,160 L432,272 L404,296 Z" fill="#3A2E22"/>'
  '<rect x="214" y="196" width="122" height="60" rx="6" fill="#0B0908"/>'
  '<text x="226" y="218" class="oled">TRAIL DASH</text><text x="226" y="236" class="oled">2 alerts</text><text x="226" y="250" class="oled dim">mesh ok</text>'
  '<circle cx="372" cy="226" r="14" fill="#C2462A"/><text x="372" y="230" class="sos">SOS</text>'
  '<path d="M206,284 H394" stroke="#000" stroke-opacity=".25" stroke-width="2"/>'
  # tracker tag
  '<g transform="translate(80 120)"><rect x="-26" y="-26" width="52" height="52" rx="16" fill="#E8D0A6"/><circle r="9" fill="none" stroke="#2A231E" stroke-width="4"/>'
  '<text y="52" class="lab">tracker</text></g>'
  # drone
  '<g transform="translate(520 92)" fill="none" stroke="#E8D0A6" stroke-width="4"><path d="M-20,-14 L20,14 M20,-14 L-20,14"/><circle cx="-22" cy="-16" r="10"/>'
  '<circle cx="22" cy="-16" r="10"/><circle cx="-22" cy="16" r="10"/><circle cx="22" cy="16" r="10"/><rect x="-8" y="-6" width="16" height="12" rx="3" fill="#E8D0A6"/>'
  '<text y="50" class="lab" stroke="none" fill="#E8D0A6">drone</text></g>'
  # camera
  '<g transform="translate(518 272)"><rect x="-30" y="-20" width="48" height="40" rx="8" fill="#E8D0A6"/><path d="M18,-10 L34,-20 V20 L18,10 Z" fill="#E8D0A6"/>'
  '<circle cx="-6" r="10" fill="#2A231E"/><text y="46" class="lab">camera</text></g>'
  # mesh link
  '<g transform="translate(78 300)"><path d="M48,-6 C110,-30 140,-10 190,-30" fill="none" stroke="#F3E6CF" stroke-width="3" stroke-dasharray="6 8" stroke-opacity=".6"/>'
  '<rect x="-24" y="-22" width="48" height="44" rx="8" fill="#3A3029" stroke="#BFA175" stroke-width="2"/><path d="M-10,-8 L0,4 L10,-8" fill="none" stroke="#F07A52" stroke-width="4" stroke-linecap="round"/>'
  '<text y="44" class="lab">mesh</text></g>'
  '</svg>')

def ic(paths):
    return '<svg class="ic" viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % paths

ICONS = {
  'gauge': ic('<path d="M5 22 A11 11 0 1 1 27 22"/><path d="M16 20 L22 11"/><circle cx="16" cy="20" r="2.4"/>'),
  'tilt': ic('<path d="M4 23 L28 15"/><rect x="9" y="9" width="13" height="7" rx="2" transform="rotate(-18 15 12)"/><path d="M4 27 H28" stroke-dasharray="2 3"/>'),
  'auto': ic('<rect x="3" y="7" width="26" height="17" rx="3"/><path d="M15 7 V24"/><path d="M7 19 C9 15 11 16 12 12"/><path d="M19 18 A3 3 0 0 1 25 18"/>'),
  'radio': ic('<rect x="9" y="10" width="12" height="19" rx="2"/><path d="M12 10 V3"/><path d="M12 16 H18 M12 20 H18"/><path d="M24 8 A6 6 0 0 1 24 16 M27 5 A10 10 0 0 1 27 19"/>'),
  'power': ic('<rect x="4" y="9" width="21" height="15" rx="2"/><path d="M25 14 H28 V19 H25"/><path d="M15 11 L11 17 H16 L13 22"/>'),
  'map': ic('<path d="M3 26 L11 12 L16 19 L20 13 L29 26 Z"/><path d="M20 3 A4 4 0 0 1 24 7 C24 10 20 13 20 13 C20 13 16 10 16 7 A4 4 0 0 1 20 3"/>'),
  'glove': ic('<rect x="4" y="9" width="24" height="18" rx="3"/><path d="M4 15 H28"/><rect x="13" y="13" width="6" height="5" rx="1"/><path d="M11 9 V6 H21 V9"/>'),
  'detector': ic('<path d="M16 4 L26 8 V15 C26 22 21 26.5 16 28.5 C11 26.5 6 22 6 15 V8 Z"/><path d="M11 15 C13.5 12.5 18.5 12.5 21 15"/><path d="M13.5 18 C15 16.8 17 16.8 18.5 18"/><path d="M16 21 V21.01"/>'),
  'lock': ic('<rect x="7" y="14" width="18" height="13" rx="3"/><path d="M11 14 V10 A5 5 0 0 1 21 10 V14"/>'),
  'phone': ic('<rect x="9" y="3" width="14" height="26" rx="3"/><path d="M14 25 H18"/><path d="M13 12 L15.5 14.5 L20 10"/>'),
  'bell': ic('<path d="M8 22 V15 A8 8 0 0 1 24 15 V22 L26 24 H6 Z"/><path d="M13.5 27 A2.5 2.5 0 0 0 18.5 27"/><path d="M16 4 V7"/>'),
  'shield': ic('<path d="M16 4 L26 8 V15 C26 22 21 26.5 16 28.5 C11 26.5 6 22 6 15 V8 Z"/><path d="M11.5 16 L14.5 19 L20.5 12.5"/>'),
  'code': ic('<path d="M11 9 L4 16 L11 23 M21 9 L28 16 L21 23 M18 6 L14 26"/>'),
  'check': ic('<circle cx="16" cy="16" r="12"/><path d="M10 16.5 L14 20.5 L22 12"/>'),
  'mail': ic('<rect x="4" y="8" width="24" height="17" rx="3"/><path d="M5 10 L16 18 L27 10"/>'),
  'mesh': ic('<circle cx="7" cy="24" r="3"/><circle cx="25" cy="24" r="3"/><circle cx="16" cy="8" r="3"/><path d="M9 21.5 L14 10.5 M18 10.5 L23 21.5 M10 24 H22"/>'),
  'sos': ic('<circle cx="16" cy="16" r="12"/><path d="M16 9 V17 M16 22 V22.5"/>'),
  'wifijam': ic('<path d="M1.06 13.47 L1.03 12.79 L1.06 12.14 L1.17 11.54 L1.39 11.02 L1.72 10.61 L2.15 10.31 L2.69 10.13 L3.29 10.06 L3.95 10.09 L4.62 10.17 L5.28 10.27 L5.90 10.36 L6.46 10.40 L6.96 10.35 L7.39 10.19 L7.75 9.92 L8.07 9.52 L8.34 9.03 L8.61 8.46 L8.88 7.85 L9.17 7.24 L9.51 6.68 L9.89 6.21 L10.33 5.86 L10.82 5.65 L11.34 5.60 L11.90 5.70 L12.46 5.93 L13.02 6.26 L13.58 6.65 L14.10 7.06 L14.61 7.43 L15.09 7.74 L15.55 7.93 L16.00 8.00 L16.45 7.93 L16.91 7.74 L17.39 7.43 L17.90 7.06 L18.42 6.65 L18.98 6.26 L19.54 5.93 L20.10 5.70 L20.66 5.60 L21.18 5.65 L21.67 5.86 L22.11 6.21 L22.49 6.68 L22.83 7.24 L23.12 7.85 L23.39 8.46 L23.66 9.03 L23.93 9.52 L24.25 9.92 L24.61 10.19 L25.04 10.35 L25.54 10.40 L26.10 10.36 L26.72 10.27 L27.38 10.17 L28.05 10.09 L28.71 10.06 L29.31 10.13 L29.85 10.31 L30.28 10.61 L30.61 11.02 L30.83 11.54 L30.94 12.14 L30.97 12.79 L30.94 13.47"/><path d="M5.66 17.32 L5.66 16.88 L5.69 16.43 L5.76 16.01 L5.86 15.61 L6.02 15.25 L6.23 14.93 L6.49 14.66 L6.79 14.45 L7.14 14.31 L7.53 14.21 L7.94 14.18 L8.37 14.19 L8.81 14.23 L9.25 14.31 L9.68 14.40 L10.10 14.49 L10.49 14.57 L10.87 14.62 L11.21 14.64 L11.53 14.61 L11.83 14.54 L12.10 14.40 L12.37 14.22 L12.62 13.98 L12.87 13.70 L13.12 13.39 L13.38 13.05 L13.66 12.71 L13.94 12.36 L14.25 12.05 L14.58 11.76 L14.92 11.52 L15.27 11.35 L15.63 11.24 L16.00 11.20 L16.37 11.24 L16.73 11.35 L17.08 11.52 L17.42 11.76 L17.75 12.05 L18.06 12.36 L18.34 12.71 L18.62 13.05 L18.88 13.39 L19.13 13.70 L19.38 13.98 L19.63 14.22 L19.90 14.40 L20.17 14.54 L20.47 14.61 L20.79 14.64 L21.13 14.62 L21.51 14.57 L21.90 14.49 L22.32 14.40 L22.75 14.31 L23.19 14.23 L23.63 14.19 L24.06 14.18 L24.47 14.21 L24.86 14.31 L25.21 14.45 L25.51 14.66 L25.77 14.93 L25.98 15.25 L26.14 15.61 L26.24 16.01 L26.31 16.43 L26.34 16.88 L26.34 17.32"/><path d="M10.25 21.18 L10.27 20.94 L10.29 20.70 L10.32 20.46 L10.37 20.23 L10.43 20.00 L10.51 19.78 L10.61 19.57 L10.72 19.38 L10.85 19.20 L11.00 19.04 L11.16 18.90 L11.33 18.78 L11.52 18.68 L11.73 18.60 L11.94 18.54 L12.16 18.51 L12.39 18.50 L12.62 18.50 L12.85 18.53 L13.09 18.57 L13.32 18.63 L13.55 18.70 L13.77 18.79 L14.00 18.88 L14.21 18.97 L14.42 19.06 L14.62 19.16 L14.81 19.25 L15.00 19.34 L15.17 19.41 L15.35 19.48 L15.52 19.53 L15.68 19.57 L15.84 19.59 L16.00 19.60 L16.16 19.59 L16.32 19.57 L16.48 19.53 L16.65 19.48 L16.83 19.41 L17.00 19.34 L17.19 19.25 L17.38 19.16 L17.58 19.06 L17.79 18.97 L18.00 18.88 L18.23 18.79 L18.45 18.70 L18.68 18.63 L18.91 18.57 L19.15 18.53 L19.38 18.50 L19.61 18.50 L19.84 18.51 L20.06 18.54 L20.27 18.60 L20.48 18.68 L20.67 18.78 L20.84 18.90 L21.00 19.04 L21.15 19.20 L21.28 19.38 L21.39 19.57 L21.49 19.78 L21.57 20.00 L21.63 20.23 L21.68 20.46 L21.71 20.70 L21.73 20.94 L21.75 21.18"/><circle cx="16" cy="26" r="1.7" fill="currentColor"/>'),
  'cardsig': ic('<rect x="3" y="8" width="20" height="14" rx="2"/><path d="M3 12 H23"/><path d="M7 18 H12"/><path d="M26 10 C28 12 28 16 26 18"/><path d="M29 7 C32 11 32 17 29 21"/>'),
  'camsig': ic('<path d="M4 9 L22 9 L24 15 L6 15 Z"/><path d="M8 15 L8 20 L4 22"/><path d="M4 26 V18"/><circle cx="20" cy="12" r="1.2" fill="currentColor"/><path d="M26 6 C28 8 28 11 27 13"/><path d="M28.5 3.5 C31.5 7 31.5 12 29.5 15"/>'),
  'pin': ic('<path d="M16 29 C16 29 7 20 7 13 A9 9 0 0 1 25 13 C25 20 16 29 16 29 Z"/><path d="M16 8.5 V14"/><path d="M16 18 V18.01"/><path d="M4 6 L7 8 M28 6 L25 8"/>'),
  'chat2': ic('<path d="M3 5 H17 A2 2 0 0 1 19 7 V14 A2 2 0 0 1 17 16 H9 L5 19 V16 H5 A2 2 0 0 1 3 14 V7 A2 2 0 0 1 5 5 Z"/><path d="M29 13 H15 A2 2 0 0 0 13 15 V22 A2 2 0 0 0 15 24 H23 L27 27 V24 A2 2 0 0 0 29 22 V15 A2 2 0 0 0 27 13 Z"/>'),
  'people': ic('<circle cx="12" cy="10" r="4"/><path d="M4 27 C4 20 8 17 12 17 C16 17 20 20 20 27"/><circle cx="23" cy="12" r="3"/><path d="M20 18.5 C21 18 22 18 23 18 C26 18 28 21 28 26"/>'),
  'scan': ic('<path d="M4 26 H28"/><path d="M7 22 V18 M11 22 V12 M15 22 V6 M19 22 V14 M23 22 V9 M27 22 V19"/>'),
  'sat': ic('<rect x="12" y="12" width="8" height="8" rx="1" transform="rotate(45 16 16)"/><path d="M10 10 L5 5 M8.5 4 L4 8.5 M22 22 L27 27 M23.5 28 L28 23.5"/><path d="M21 4 A7 7 0 0 1 28 11"/>'),
  'tower': ic('<path d="M16 9 L11 29 M16 9 L21 29 M13 21 H19 M12 25 H20"/><circle cx="16" cy="7" r="1.6"/><path d="M12.6 4.2 A4.4 4.4 0 0 0 12.6 9.8 M19.4 4.2 A4.4 4.4 0 0 1 19.4 9.8 M9.3 1.8 A8.4 8.4 0 0 0 9.3 12.2 M22.7 1.8 A8.4 8.4 0 0 1 22.7 12.2"/>'),
  'aprs': ic('<g stroke-width="2.2"><g transform="translate(-1.6 -6.4) scale(1.3)" stroke-width="1.7"><path d="M5 27.36 C5 27.36 1.6 23.79 1.6 20.9 A3.4 3.4 0 0 1 8.4 20.9 C8.4 23.79 5 27.36 5 27.36 Z"/><circle cx="5" cy="20.9" r="1.12" fill="currentColor" stroke="none"/></g><g transform="translate(10.8 1.2) scale(0.95)" stroke-width="2.2"><path d="M12 9.5 L12 21"/><path d="M10.4 7.3a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0 -3.2 0Z" fill="currentColor" stroke="none"/><path d="M8.6 4.3a4.7 4.7 0 0 0 0 6"/><path d="M15.4 4.3a4.7 4.7 0 0 1 0 6"/><path d="M5.6 2a8.6 8.6 0 0 0 0 10.6"/><path d="M18.4 2a8.6 8.6 0 0 1 0 10.6"/></g><path d="M4.9 14.4 C5.6 10.6 9.4 8.6 14.6 8.4" stroke-width="2" stroke-dasharray="0.1 2.25"/></g>'),
  'trigger': ic('<circle cx="7" cy="17" r="3.8" stroke-width="2"/><path d="M10.8 17 H17.8 L23 6.5 M26.8 13.5 L21.4 24.5" stroke-width="2"/>'),
  'campwatch': ic('<path d="M12.5 5 L27 28.2 M19.5 5 L5 28.2 M3 28.8 H29" stroke-width="2.2"/><path d="M16 17.8 L18.5 18.8 V22.2 C18.5 24.4 17.5 25.9 16 26.8 C14.5 25.9 13.5 24.4 13.5 22.2 V18.8 Z" stroke-width="1.5"/><path d="M3.6 10.5 A9 9 0 0 0 3.6 20.5 M6.6 12.7 A5 5 0 0 0 6.6 18.3 M28.4 10.5 A9 9 0 0 1 28.4 20.5 M25.4 12.7 A5 5 0 0 1 25.4 18.3" stroke-width="2"/>'),
  'chip': ic('<rect x="8" y="8" width="16" height="16" rx="2"/><path d="M12 4 V8 M16 4 V8 M20 4 V8 M12 24 V28 M16 24 V28 M20 24 V28 M4 12 H8 M4 20 H8 M24 12 H28 M24 20 H28"/>'),
}

# ---------------------------------------------------------------- page shell
CSS = """
/* VOICE  calm, corporate, boardroom-ready; facts over flourish
   IDEA   an annual-report page: white paper, one rule line, a dark masthead carrying the tan mark
   PICTURE product drawings set in dark device panels, like product photography
   COLOUR white and warm stone, charcoal ink, brand tan for the mark, bronze for links and icons
   TYPE   Inter throughout, tight headings, generous measure */
:root{color-scheme:light;--bg:#FFFFFF;--paper:#F5F2ED;--ink:#1A1714;--muted:#5C5348;--line:#E3DDD3;--accent:#8A6A43;--tan:#E8D0A6;--night:#141110;--nightink:#F3E6CF;--nightmuted:#BFB3A2}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:80px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Inter,"Segoe UI",system-ui,sans-serif;overflow-x:clip;-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:Inter,"Segoe UI",system-ui,sans-serif;font-weight:650;letter-spacing:-.02em;line-height:1.12;text-wrap:balance;margin:0 0 14px}
h1{font-size:clamp(38px,5vw,56px)}h2{font-size:clamp(28px,3vw,36px)}h3{font-size:19px;letter-spacing:-.01em;margin-bottom:6px}
p{margin:0 0 14px;max-width:64ch}a{color:var(--accent);text-underline-offset:3px}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:3px;border-radius:6px}
.wrap{max-width:1180px;margin:0 auto}
.band{padding:clamp(48px,7vw,104px) max(5vw,20px)}
.paper{background:var(--paper)}
.night{background:var(--night);color:var(--nightink)}.night p,.night .muted{color:var(--nightmuted)}.night a{color:var(--tan)}
.muted{color:var(--muted)}.small{font-size:14px}
.notice{background:#F3E6CF;color:#3A2E22;font-size:15px;padding:11px max(5vw,20px);border-bottom:1px solid #E3D3B5}.notice b{font-weight:650}
.lead{font-size:clamp(18px,1.8vw,21px);color:var(--muted);max-width:56ch}
.eyebrow{font-size:14px;font-weight:600;color:var(--accent);margin-bottom:12px}
header.top{position:sticky;top:0;z-index:9;background:var(--night);color:var(--nightink);padding:0 max(5vw,20px)}
header.top .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:6px 28px;padding:14px 0}
.brand{display:flex;align-items:center;gap:12px;font-size:20px;font-weight:650;letter-spacing:-.01em;color:var(--nightink);text-decoration:none;margin-right:auto}
.mark{width:36px;height:36px}
nav{display:flex;flex-wrap:wrap;gap:2px 4px}nav a{color:var(--nightmuted);text-decoration:none;padding:10px 12px;border-radius:8px;font-size:15px;font-weight:500}
nav a:hover{color:var(--nightink)}nav a[aria-current]{color:var(--nightink);box-shadow:inset 0 -2px 0 var(--tan);border-radius:0}
.hero .wrap.plain{display:block}.hero .wrap{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:center}
.device{background:var(--night);border-radius:20px;padding:clamp(18px,3vw,34px);box-shadow:0 24px 60px -30px rgba(20,17,16,.55)}
.scene{display:block;width:100%;height:auto}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:10px;font:600 16px Inter,system-ui,sans-serif;text-decoration:none;border:1.5px solid var(--ink);color:var(--ink);cursor:pointer;background:none}
.btn.solid{background:var(--ink);color:#fff}.btn:hover{opacity:.88}
.night .btn{border-color:var(--tan);color:var(--tan)}.night .btn.solid{background:var(--tan);color:var(--night)}
.pill{display:inline-block;font-size:13px;font-weight:600;padding:5px 11px;border-radius:99px;border:1px solid var(--line);background:#fff;color:var(--muted);margin:0 6px 8px 0}
.pill.red{color:var(--accent);border-color:#D8C6AA}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));border-top:1px solid var(--line);margin-top:clamp(40px,5vw,64px)}
.facts div{padding:22px 24px 4px 0}.facts b{display:block;font-size:15px;font-weight:600;margin-bottom:4px}.facts span{color:var(--muted);font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:clamp(28px,3vw,44px) clamp(28px,4vw,56px)}
.feat{display:grid;grid-template-columns:40px minmax(0,1fr);gap:2px 16px;align-content:start}
.feat .ic{grid-row:span 2;width:28px;height:28px;color:var(--accent);margin-top:2px}.feat p{margin:0;color:var(--muted);font-size:16px}
.ic{width:28px;height:28px;flex:none}
.products{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:clamp(20px,3vw,32px)}
.product{display:flex;flex-direction:column;gap:18px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:clamp(24px,3vw,36px);text-decoration:none;color:inherit;transition:border-color .2s}
.product:hover{border-color:var(--accent)}.product p{color:var(--muted)}
.product .appicon,.product .ic{width:72px;height:72px;border-radius:16px}
.product .ic{background:var(--night);color:var(--tan);padding:16px;stroke-width:2}
.product .go{color:var(--accent);font-weight:600;margin-top:auto}
.appicon{width:88px;height:88px;border-radius:20px;box-shadow:0 10px 24px -12px rgba(0,0,0,.45)}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:start}
.copyrow{display:flex;flex-wrap:wrap;align-items:center;gap:12px;font-size:clamp(19px,2.2vw,24px);font-weight:600}
.copyrow .ic{color:var(--accent)}.night .copyrow .ic{color:var(--tan)}
.copied{font-size:13px;font-weight:500;color:var(--muted);margin-left:10px}footer .copied{color:var(--nightmuted)}
table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;padding:12px 14px 12px 0;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:14px;font-weight:600;color:var(--muted)}
.cform{display:grid;gap:16px}.cform label{display:grid;gap:6px;font-size:15px;font-weight:600}
.cform input,.cform select,.cform textarea{font:16px/1.5 Inter,system-ui,sans-serif;padding:11px 14px;border:1px solid #CFC6B8;border-radius:10px;background:#fff;color:var(--ink);min-height:46px;width:100%}
.cform textarea{resize:vertical}.cform ::placeholder{color:#9A9085;opacity:1}.cform :focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.row2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:16px}.hp{position:absolute;left:-9999px}
#cstatus{min-height:22px;margin:0}#cstatus.ok{color:#2F6B3A}#cstatus.err{color:#A3361F}
.radios{list-style:none;padding:0;margin:0 0 8px;display:grid;gap:10px}
.radios li{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px}.radios .ic{color:var(--accent);width:22px;height:22px}
.radios small{color:var(--muted);margin-left:auto;white-space:nowrap}
details{border-bottom:1px solid var(--line);padding:6px 0}summary{cursor:pointer;font-weight:600;min-height:48px;display:flex;align-items:center;font-size:17px}
details p{margin:2px 0 14px;color:var(--muted)}
.policy h2{margin-top:44px;font-size:26px}.policy li{margin-bottom:8px;max-width:64ch}
.toc{display:flex;gap:8px;overflow-x:auto;padding:4px 0 6px}.toc a{flex:none;padding:8px 14px;border-radius:99px;border:1px solid var(--line);background:#fff;text-decoration:none;color:var(--ink);font-size:14px}
footer{background:var(--night);color:var(--nightmuted);font-size:15px}footer .wrap{display:flex;flex-wrap:wrap;gap:10px 28px;align-items:center}
footer a{color:var(--nightink)}footer .brand{font-size:17px;margin-right:auto}footer .tm{flex-basis:100%;margin:6px 0 0;font-size:12px;opacity:.75;max-width:none}footer .mark{width:28px;height:28px}
.phone text{font-family:Inter,sans-serif}.t1{fill:#F3E6CF;font-size:16px;font-weight:600}.t2{fill:#BFAE95;font-size:11px}
.gv{fill:#F3E6CF;font-size:24px;font-weight:600;text-anchor:middle}.gl{fill:#BFAE95;font-size:13px;text-anchor:middle}
.big{fill:#F3E6CF;font-size:28px;font-weight:600}
.oled{fill:#9FD3FF;font:600 13px monospace}.oled.dim{fill-opacity:.6}.sos{fill:#F3E6CF;font:700 10px Inter,sans-serif;text-anchor:middle}
.lab{fill:#E8D0A6;font:600 15px Inter,sans-serif;text-anchor:middle}
.caption{font-size:13px;color:var(--muted);margin-top:12px}
@media(max-width:860px){.hero .wrap,.split{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){nav a{padding:10px 8px;font-size:14px}
table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em}
.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;font-weight:600}.stack td:empty{display:none}}
/* Tighter spacing, matched to the Dash Detector installer page (owner, 2026-12-01 5:18 AM: less empty space) */
.band{padding:clamp(36px,4.5vw,64px) max(5vw,20px)}
.band.hero{padding-top:clamp(32px,4.5vw,60px);padding-bottom:clamp(32px,4.5vw,60px)}
.hero .wrap{gap:clamp(24px,4vw,56px)}
h2{margin-bottom:10px}.eyebrow{margin-bottom:8px}.lead{margin-bottom:10px}
.grid{gap:clamp(18px,2vw,26px) clamp(20px,3vw,36px)}
.split{gap:clamp(24px,4vw,56px)}
.feat p{font-size:15px;line-height:1.55}
.facts{margin-top:clamp(24px,3vw,40px)}.facts div{padding:16px 20px 2px 0}
.products{gap:16px}.product{gap:12px;padding:clamp(20px,2.4vw,28px)}
.product .appicon,.product .ic{width:60px;height:60px;border-radius:14px}.product .ic{padding:13px}
.caption{margin-top:8px}
/* Supported radios dropdown, same pill-button style as the installer's What it finds */
.rlist,.rlist[open]{grid-column:2;margin:10px 0 0;padding:0;border:0;background:none;position:relative}
.rlist summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:34px;box-sizing:border-box;color:#3A2E22;font-size:14px;font-weight:600;padding:5px 14px;border:1.5px solid var(--accent);border-radius:99px;background:#FAF3E6;transition:background .15s,color .15s}
.rlist summary::-webkit-details-marker{display:none}
.rlist summary::after{content:"";width:7px;height:7px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:rotate(45deg) translateY(-2px)}
.rlist summary:hover{background:#F3E6CF}.rlist summary,.rlist[open] summary{opacity:1;margin:0}.rlist[open] summary{background:#3A2E22;border-color:#3A2E22;color:#fff}.rlist[open] summary::after{transform:rotate(-135deg) translateY(-1px)}
.rlist summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.rl-body{position:absolute;left:0;top:100%;z-index:20;width:min(340px,86vw);margin-top:6px;background:#fff;border:1px solid #D8C6AA;border-radius:12px;padding:12px 16px;box-shadow:0 10px 28px rgba(20,17,16,.14)}
.rl-body ul{list-style:none;margin:0;padding:0}.rl-body li{font-size:14.5px;line-height:1.4;padding:2px 0;margin:0;color:var(--ink);display:flex;align-items:center}
.rl-h{margin:8px 0 4px;font-size:12.5px;font-weight:600;letter-spacing:.03em;text-transform:uppercase;color:var(--accent)}.rl-h:first-child{margin-top:0}
.rl-note{margin:10px 0 0;font-size:13px;line-height:1.45;color:var(--muted)}
.rl-body .pill{margin:0 0 0 8px}
@media(max-width:600px){.rl-body{position:static;width:auto;box-shadow:none}}
.pill.ok{font-size:11.5px;padding:1px 8px;margin-left:6px;background:#E7F0E4;border-color:#C9DCC3;color:#2F5A2A}
/* Recommended setups (owner, 2026-12-01 9:35 AM) */
.picks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}@media(max-width:560px){.picks{grid-template-columns:1fr}}
.pick{display:flex;flex-direction:column;align-items:flex-start;gap:6px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px}
.pick h3{font-size:18px;margin:0}.pick p{margin:0;color:var(--muted);font-size:15px;line-height:1.5}
.pk-l{font-size:12.5px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--accent)}
.pick .pk-p{color:var(--ink);font-size:14px}.pick .pill{margin:0 6px 0 0}.pick .pills{margin-top:auto;padding-top:6px;display:flex;flex-wrap:wrap;gap:6px}
.pick:first-child{border-color:#D8C6AA}
.need{margin:0;color:var(--muted);max-width:72ch}.need .avoid{display:block;margin-top:6px;color:var(--ink);font-weight:600}.need span{display:block;margin-top:4px;font-size:15px}
.setups-note{margin:0 0 16px;color:var(--muted);max-width:72ch}.setups-note b{color:var(--ink)}
.pick .pk-new{color:var(--muted)}
/* What it finds on the setup cards, same look as the installer */
.pick .pills{margin-top:auto}
.pick .frow{display:flex;align-items:center;gap:10px;position:relative;align-self:stretch;margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}
.finds,.finds[open]{border:0;padding:0;margin:0;position:static}
.finds summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:34px;box-sizing:border-box;color:#3A2E22;font-size:14px;font-weight:600;padding:5px 14px;border:1.5px solid var(--accent);border-radius:99px;background:#FAF3E6;transition:background .15s,color .15s}
.finds summary::-webkit-details-marker{display:none}
.finds summary::after{content:"";width:7px;height:7px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:rotate(45deg) translateY(-2px)}
.finds summary:hover{background:#F3E6CF}.finds[open] summary{background:#3A2E22;border-color:#3A2E22;color:#fff}.finds[open] summary::after{transform:rotate(-135deg) translateY(-1px)}
.finds summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.fbody{position:absolute;left:-21px;right:-21px;top:100%;z-index:20;margin-top:6px;background:#fff;border:1px solid #D8C6AA;border-radius:12px;padding:12px 14px 14px;box-shadow:0 10px 28px rgba(20,17,16,.14)}
.fbody .flbl{margin:8px 0 6px;font-size:12px;line-height:1.3;max-width:none;font-weight:600;letter-spacing:.02em;color:var(--muted)}.fbody .flbl:first-child{margin-top:0}
.fchips{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.fchips li{font-size:12.5px;line-height:1.35;padding:4px 9px;border-radius:99px}
.f-all li{border:1px solid var(--line);color:var(--muted);background:#fff}.f-lora li{background:#F3E6CF;color:#3A2E22;font-weight:600}.f-sub li{background:#E3EBDD;color:#2F3A2A;font-weight:600}
.fdots{display:inline-flex;gap:5px;align-items:center}
.fdots i,.legend i{width:14px;height:14px;border-radius:99px;display:inline-block;border:1px solid #D9D4CC;background:#fff}
.fdots .d-lora,.legend .d-lora{background:#F3E6CF;border-color:#D8C6AA}.fdots .d-sub,.legend .d-sub{background:#E3EBDD;border-color:#BFCFB5}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 0 16px;font-size:13.5px;color:var(--muted)}.legend span{display:inline-flex;align-items:center;gap:6px}
.pick:has(details[open]){position:relative;z-index:20}
@media(max-width:600px){.fbody{position:static;box-shadow:none}}
/* Alternative toggle on Recommended setup cards */
.alt,.alt[open]{align-self:stretch;margin:6px 0 0;padding:0;border:1px solid var(--line);border-radius:10px;background:#FBFAF8}
.alt summary{cursor:pointer;list-style:none;display:grid;grid-template-columns:1fr auto;align-items:center;column-gap:10px;min-height:40px;padding:8px 12px;font-size:14.5px;font-weight:600;color:var(--ink)}.alt-l{grid-column:1}.alt-n{grid-column:1}
.alt summary::-webkit-details-marker{display:none}
.alt summary::after{content:"";grid-column:2;grid-row:1/span 2;width:7px;height:7px;border-right:1.6px solid var(--accent);border-bottom:1.6px solid var(--accent);transform:rotate(45deg) translateY(-2px);transition:transform .15s}
.alt[open] summary::after{transform:rotate(-135deg) translateY(-1px)}
.alt summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:10px}
.alt-l{font-size:11.5px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--accent)}
.alt-b{padding:0 12px 12px}.alt-b ul{margin:0 0 8px;padding-left:18px;color:var(--muted);font-size:14px;line-height:1.5}
.alt-b .alt-g{margin:0 0 8px;font-size:13.5px;color:var(--ink)}.alt-b .alt-s{margin:0;display:flex;align-items:center;gap:10px;flex-wrap:wrap}.alt-b .alt-s .pill{margin:0}
@media(prefers-reduced-motion:reduce){.alt summary::after{transition:none}}
@media(prefers-reduced-motion:no-preference){.rise{animation:rise .4s ease-out both}@keyframes rise{from{transform:translateY(14px);opacity:0}}}
"""
# Back-to-top button on every page (owner's reviewer, 2026-12-03: an easy way back inside long pages like Privacy)
CSS += (".totop{position:fixed;right:20px;bottom:20px;z-index:50;display:inline-flex;align-items:center;gap:6px;padding:10px 16px;"
        "border-radius:999px;background:#141110;color:#f5f2ed;font-size:14px;font-weight:600;text-decoration:none;"
        "box-shadow:0 4px 14px rgba(0,0,0,.18);opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s,transform .2s}"
        ".totop.show{opacity:1;pointer-events:auto;transform:none}.totop:hover{background:#8A6A43;color:#fff}"
        "@media print{.totop{display:none}}"
        "@media(max-width:600px){header.top nav{display:flex;flex-wrap:nowrap;overflow-x:auto;width:100%;margin:0 -8px;scrollbar-width:none;-webkit-overflow-scrolling:touch;-webkit-mask-image:linear-gradient(90deg,#000 82%,transparent);mask-image:linear-gradient(90deg,#000 82%,transparent)}header.top nav::-webkit-scrollbar{display:none}header.top nav a{white-space:nowrap;flex:none}}")


NOTICE = '<div class="notice" role="note"><div class="wrap"><b>Coming soon.</b> Trail Dash and the Dash Detector are not yet available.</div></div>'

# OFFLINE: the owner took the site offline (Nov 29 2026). Every page shows a
# "coming soon" placeholder except privacy.html, which Google Play needs.
# Set to False and rebuild to bring the full site back.
OFFLINE = True
# PRIVACY_OFFLINE (owner, Dec 1 2026 5:37 PM): privacy.html also shows the placeholder until a firmer
# Google Play release; Play doesn't need it yet. Only applies while OFFLINE.
PRIVACY_OFFLINE = True
OFFLINE_BODY = """<section class="band"><div class="wrap" style="text-align:center;padding:88px 0 96px">
<h1>Rockcat Labs</h1>
<p class="lead" style="margin:14px auto 0;max-width:560px">Trail Dash and the Dash Detector are coming soon. The full website will return closer to launch.</p>
<p style="margin:22px auto 0">Questions? <a href="mailto:%s">%s</a></p>
%s
</div></section>"""
PRIVACY_BTN = '<div class="btns" style="justify-content:center;margin-top:24px"><a class="btn" href="privacy.html">Privacy policy</a></div>'

PAGES = [("trail-dash.html", "Trail Dash"), ("detector.html", "Dash Detector"), ("radios.html", "Radios"), ("support.html", "Support"), ("privacy.html", "Privacy"), ("versions.html", "About")]

SITE = "https://rockcatlabs.com/"
def meta(fname, title, desc):
    url = SITE + ("" if fname == "index.html" else fname)
    t, d = html.escape(title), html.escape(desc)
    tags = '' if fname == "404.html" else '<link rel="canonical" href="%s">' % url
    return tags + ('<meta property="og:type" content="website"><meta property="og:site_name" content="Rockcat Labs">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta property="og:image" content="%slogo/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image">') % (t, d, url, SITE)

def shell(fname, title, desc, body, extra_js="", base=""):
    pages = ([] if PRIVACY_OFFLINE else [("privacy.html", "Privacy")]) if OFFLINE else PAGES
    nav = "".join('<a href="%s"%s>%s</a>' % (f, ' aria-current="page"' if f == fname else '', t) for f, t in pages)
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">%s<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title><meta name="description" content="%s"><meta name="theme-color" content="#141110"><meta name="color-scheme" content="light">
%s<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700&display=swap">
<style>%s</style>
<script>document.addEventListener('DOMContentLoaded',()=>{for(const c of document.querySelectorAll('.stack td')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}})</script>
</head><body id="top">
<header class="top"><div class="wrap"><a class="brand" href="index.html">%s Rockcat Labs</a><nav aria-label="Main">%s</nav></div></header>
%s
<main>%s</main>
<footer class="band"><div class="wrap"><a class="brand" href="index.html">%s Rockcat Labs</a>
<a href="mailto:%s">%s</a><a href="%s">GitHub</a>%s<span>© 2026 Rockcat Labs</span><p class="tm">Meshtastic® is a registered trademark of Meshtastic LLC. Rockcat Labs is not affiliated with or endorsed by Meshtastic.</p></div></footer>
<a href="#top" class="totop" id="totop" aria-label="Back to top">&uarr; Top</a>
<script>{
{const t=document.getElementById('totop');const f=()=>t.classList.toggle('show',scrollY>700);addEventListener('scroll',f,{passive:true});f();
 t.addEventListener('click',e=>{e.preventDefault();scrollTo({top:0,behavior:'smooth'});document.querySelector('header .brand')?.focus({preventScroll:true})})}
for(const a of document.querySelectorAll('a[href^="mailto:"]')){a.addEventListener('click',()=>{const t=a.href.slice(7).split('?')[0];
 try{navigator.clipboard.writeText(t).then(()=>{let n=a.nextElementSibling;if(!n||!n.classList.contains('copied')){n=document.createElement('span');n.className='copied';a.after(n)}
  n.textContent='Address copied';clearTimeout(n._t);n._t=setTimeout(()=>n.remove(),2500)}).catch(()=>{})}catch(e){}})}
%s
}</script>
</body></html>
""" % (base, html.escape(title), html.escape(desc), meta(fname, title, desc), CSS, MARK, nav, "" if (OFFLINE and (PRIVACY_OFFLINE or fname != "privacy.html")) else NOTICE, body, MARK, EMAIL, EMAIL, GITHUB, "" if (OFFLINE and PRIVACY_OFFLINE) else '<a href="privacy.html">Privacy</a>', extra_js)

def copyrow(cls=""):
    return '<div class="copyrow %s">%s<a href="mailto:%s">%s</a></div>' % (cls, ICONS['mail'], EMAIL, EMAIL)

def feats(items):
    # an item may carry a 4th part: extra HTML under the text (e.g. a Supported radios dropdown)
    return '<div class="grid">' + "".join('<div class="feat">%s<h3>%s</h3><p>%s</p>%s</div>' % (ICONS[t[0]], t[1], t[2], t[3] if len(t) > 3 else "") for t in items) + '</div>'

def radio_list(groups, note=""):
    """'Supported radios' dropdown (owner, 2026-12-01 9:26 AM). groups: [(heading or None, [(name, tested), ...])].
    Lists come from the app's RigModels (v2.4.40): Cap.SCAN for the scanner, the control head for control."""
    body = ""
    for head, radios in groups:
        if head: body += '<p class="rl-h">%s</p>' % head
        body += '<ul>' + "".join('<li>%s%s</li>' % (n, ' <span class="pill ok">Tested</span>' if t else '') for n, t in radios) + '</ul>'
    return ('<details class="rlist"><summary>Supported radios</summary><div class="rl-body">%s'
            '%s</div></details>' % (body, ('<p class="rl-note">%s</p>' % note) if note else ""))

FINDS_ALL = ["Trackers that follow you", "Drones and hidden cameras", "Wi-Fi attacks and jamming", "Card skimmers", "Police and surveillance gear", "Camp watch", "SOS and off-grid messages via Meshtastic", "Updates from your phone"]
FINDS_LORA = ["Mesh radios", "LoRa trackers", "900 MHz jamming", "Built-in Meshtastic messaging (Beta)"]
FINDS_SUB = ["Key fobs", "Tire and 433 MHz sensors", "Tripwires on door and window sensors", "315 / 433 / 900 MHz activity and jamming"]

def setup_alt(name, facts, get, status, lora, sub, label="Alternative"):
    """'Alternative' toggle on a Recommended setup card: a down arrow opens what that unit has."""
    dots = '<span class="fdots" aria-hidden="true"><i class="d-all"></i>%s%s</span>' % ('<i class="d-lora"></i>' if lora else "", '<i class="d-sub"></i>' if sub else "")
    return ('<details class="alt"><summary><span class="alt-l">%s</span><span class="alt-n">%s</span></summary><div class="alt-b"><ul>%s</ul>'
            '<p class="alt-g">%s</p><p class="alt-s"><span class="pill%s">%s</span>%s</p></div></details>') % (label, name, "".join("<li>%s</li>" % f for f in facts), get, " ok" if status == "Tested" else "", status, dots)

def setup_finds(lora, sub):
    """'What it finds' button with colour dots for a Recommended setup card (owner, 2026-12-01 9:42 AM); same lists and colours as the installer."""
    chips = lambda items, c: '<ul class="fchips %s">%s</ul>' % (c, "".join("<li>%s</li>" % x for x in items))
    body = '<p class="flbl">Every board</p>' + chips(FINDS_ALL, "f-all")
    if lora: body += '<p class="flbl">LoRa radio adds</p>' + chips(FINDS_LORA, "f-lora")
    if sub: body += '<p class="flbl">Sub-GHz radio adds</p>' + chips(FINDS_SUB, "f-sub")
    label = "Every board's finds" + (" plus LoRa" if lora else "") + (" plus sub-GHz" if sub else "")
    dots = '<span class="fdots" role="img" aria-label="%s"><i class="d-all"></i>%s%s</span>' % (label, '<i class="d-lora"></i>' if lora else "", '<i class="d-sub"></i>' if sub else "")
    return '<div class="frow"><details class="finds"><summary>What it finds</summary><div class="fbody">%s</div></details>%s</div>' % (body, dots)

SCAN_RADIOS = [(None, [("Kenwood TH-D75A/E", True), ("Kenwood TH-D74A/E", False), ("Kenwood TH-D72A/E", False), ("Kenwood TM-D710G/GA", False),
    ("Kenwood TM-V71A", False), ("Icom ID-52A Plus", False), ("Icom ID-51A Plus2", False), ("Icom ID-50A", False), ("Icom ID-5100A", False),
    ("Icom IC-705", False), ("Icom IC-9700", False), ("Yaesu FT-991A", False), ("Elecraft KX2 / KX3 / K3", False)])]
# v2.4.42 RigModels: Cap.APRS / Cap.WINLINK (radios with a built-in TNC, or a KISS TNC); satellites use Cap.SCAN like the scanner
APRS_RADIOS = [(None, [("Kenwood TH-D75A/E", True), ("Kenwood TH-D74A/E", False), ("Kenwood TH-D72A/E", False), ("Kenwood TM-D710G/GA", False),
    ("KISS TNC (Mobilinkd TNC3 or other)", False)])]
WINLINK_RADIOS = [(None, [("Kenwood TH-D75A/E", True), ("Kenwood TH-D74A/E", False), ("Kenwood TM-D710G/GA", False),
    ("KISS TNC (Mobilinkd TNC3 or other)", False)])]
CONTROL_RADIOS = [("Full control head", [("Kenwood TH-D75A/E", True), ("Kenwood TH-D74A/E", False)]),
    ("Basic control", [("Kenwood TH-D72A/E", False), ("Kenwood TM-D710G/GA", False), ("Kenwood TM-V71A", False), ("Kenwood TS-590SG / TS-480", False),
    ("Kenwood TS-890S", False), ("Icom ID-52A Plus", False), ("Icom ID-51A Plus2", False), ("Icom ID-50A", False), ("Icom ID-5100A", False),
    ("Icom IC-705", False), ("Icom IC-9700", False), ("Icom IC-7300", False), ("Yaesu FT-991A", False), ("Yaesu FT-891", False), ("Yaesu FTDX10", False),
    ("Elecraft KX2 / KX3 / K3", False), ("Xiegu G90", False)])]

# ---------------------------------------------------------------- pages
TAGLINE = "One vehicle dashboard for daily driving, off-roading, and camping. It also has triggers: when a reading, a radio call, or your gear changes, Trail Dash alerts you or takes action."

home = ("""
<section class="band hero"><div class="wrap">
<div class="rise">
<h1>Vehicle software and hardware for people who drive beyond the pavement.</h1>
<p class="lead">We build Trail Dash, a dashboard app for daily driving, off-roading, and camping, and the Dash Detector, a companion device that watches for wireless threats around the vehicle and serves as your offline camp security.</p>
<div class="btns"><a class="btn solid" href="trail-dash.html">Trail Dash</a><a class="btn" href="detector.html">Dash Detector</a></div></div>
<div class="device">%s</div>
</div>
<div class="wrap plain"><div class="facts">
<div><b>Availability</b><span>Coming soon; not available yet</span></div>
<div><b>Platforms</b><span>Android and Android Auto first; iPhone in development</span></div>
<div><b>Business model</b><span>Paid app, no ads, no accounts, no subscriptions</span></div>
<div><b>Data</b><span>Stays on the user's phone; nothing sold or shared</span></div>
</div></div></section>
<section class="band paper"><div class="wrap">
<div class="eyebrow">Products</div><h2>Two products, one dashboard</h2>
<div class="products" style="margin-top:28px">
<a class="product" href="trail-dash.html">%s<div><h3>Trail Dash</h3><p>Engine gauges, pitch and roll, radios, power, and trail maps on one screen, built for Android Auto beside Google Maps.</p>
<p><span class="pill">Android</span><span class="pill">Android Auto</span><span class="pill red">Coming soon to Google Play</span></p></div><span class="go">Product overview →</span></a>
<a class="product" href="detector.html">%s<div><h3>Dash Detector <span class="pill" style="margin:0 0 0 6px;vertical-align:middle">DIY Add-on</span></h3><p>A compact device that detects trackers, drones, hidden cameras, and other wireless threats, and texts over Meshtastic with no cell signal.</p>
<p><span class="pill">ESP32-S3 boards</span><span class="pill red">Coming soon</span></p></div><span class="go">Product overview →</span></a>
</div></div></section>
<section class="band"><div class="wrap"><div class="eyebrow">Principles</div><h2>How we build</h2><div style="margin-top:32px">%s</div></div></section>
<section class="band paper"><div class="wrap split"><div><div class="eyebrow">Contact</div><h2>Talk to us</h2><p class="muted">Partnerships, press, support, or a radio report: one address reaches the developer.</p></div>
<div>%s<p class="small muted" style="margin-top:14px">Or open an issue on <a href="%s">GitHub</a>.</p></div></div></section>
""") % (PHONE, app_icon('appicon', 'h'), ICONS['detector'],
       feats([('lock', 'Privacy first', 'No account, no ads, no analytics, and no tracking. User data stays on the phone and is never sold or shared.'),
              ('code', 'Open and checkable', 'The list of tested radios is public on GitHub, so anyone can see what has been confirmed.'),
              ('check', 'Verified before release', 'Radios and features stay marked Beta until users confirm them.')]),
       copyrow(), GITHUB)

trail = ("""
<section class="band hero"><div class="wrap">
<div class="rise">%s<h1 style="margin-top:24px">Trail Dash</h1><p class="lead">%s</p>
<p><span class="pill">Android</span><span class="pill">Android Auto</span><span class="pill red">Coming soon to Google Play</span></p>
<p class="small">Not yet available. A paid app with no ads, accounts, or subscriptions. iPhone version in development.</p></div>
<div><div class="device">%s</div><p class="caption">Sample screen: Trail Dash on the right, Google Maps on the left, in Android Auto split screen.</p></div>
</div></section>
<section class="band paper"><div class="wrap"><h2>Everything on one dash</h2>%s</div></section>
<section class="band"><div class="wrap"><h2>Built for real trips</h2><p class="lead">A few of the moments Trail Dash is made for.</p>@@EXAMPLES@@</div></section>
<section class="band"><div class="wrap split">
<div><h2>Multiple vehicles</h2><p>Set up each of your vehicles once. From then on, Trail Dash recognizes which one you're in when its Bluetooth or OBD2 adapter connects, and switches to that vehicle's gauges, trips, and records.</p>
<p>No screens to mount and no wiring: just your phone and a small Bluetooth OBD2 adapter. Most ELM327-based adapters work.</p>
<p class="small muted">Works with most cars and light trucks: US 1996+, Canada 1998+, Europe 2001+ (gas) or 2004+ (diesel).</p></div>
<div><h2>What's still Beta</h2><table class="stack"><thead><tr><th>Feature</th><th>Status</th></tr></thead><tbody>
<tr><td>Android Auto</td><td>Ready</td></tr>
<tr><td>Control of other radios</td><td>Beta until owners confirm</td></tr>
<tr><td>Programming untested radio models</td><td>Beta until owners confirm</td></tr>
<tr><td>Dash Detector</td><td>Beta</td></tr></tbody></table>
<p class="small muted" style="margin-top:12px">Confirmed radios drop their Beta tag through the <a href="radios.html">tested-radios list</a>, with no app update.</p></div>
</div></section>
<section class="band paper"><div class="wrap split"><div><h2>Private by design</h2><p>Your vehicles, tracks, documents, and radio logs stay on your phone. Online services receive your location rounded to about 1 km.</p>
<a class="btn" href="privacy.html">Read the privacy policy</a></div>
<div><h2>Questions?</h2><p>Write to us any time, or use Report a problem in the app.</p>%s</div></div></section>
""") % (app_icon('appicon', 't'), TAGLINE, PHONE,
       feats([('gauge', 'Gauges and OBD2', 'Live engine data from a Bluetooth OBD2 adapter, plain-language trouble codes, and trip and fuel records.'),
              ('tilt', 'Pitch and roll', 'Tilt warnings before things get steep, plus an optional rollover beacon you can cancel.'),
              ('auto', 'Made for Android Auto', 'Runs beside Google Maps in split screen and can show its next turn.'),
              ('radio', 'Ham and GMRS radio', 'Full radio control and programming over USB-C or Bluetooth, APRS, Winlink email, mesh messaging, and a map of reachable repeaters.'),
              ('trigger', 'Triggers and automation', 'Choose a reading, a radio call, or a Bluetooth or Wi-Fi device, and what should happen: an alert, a switch, or a Tasker task. Example: an ice warning near freezing.'),
              ('power', 'Power and camp', 'Victron power, Starlink Mini, Switch-Pros switches, dash cams, and fridge, propane, and tire sensors.'),
              ('map', 'Trails and conditions', 'Offline maps, trails, public land, campsites, weather alerts, fires, stream levels, road conditions and cameras, and aircraft overhead.'),
              ('glove', 'Glovebox', 'Encrypted documents and photos, emergency contacts, incident notes, and recall checks for your VIN.'),
              ('detector', 'Pairs with the Dash Detector', 'Add the Dash Detector for wireless threat alerts on your dash and Meshtastic messaging with no cell signal.')]),
       copyrow())
trail = trail.replace("@@EXAMPLES@@", feats([
    ('trigger', 'An icy morning', 'The outside temperature drops near freezing on your way over the pass. Your trigger fires and Trail Dash warns you about ice before the road gets slick.'),
    ('chat2', 'No cell signal', 'Your group splits up past the last bar of service. Offline maps keep working, and with a Dash Detector you can still text each other over Meshtastic.'),
    ('campwatch', 'A night at camp', 'You turn in for the night. Camp watch on the Dash Detector alerts you if a new phone or tracker shows up near your site.'),
    ('tilt', 'A steep, loaded climb', 'Coolant, battery voltage, and pitch and roll sit on one screen, with a warning before the angle gets uncomfortable.'),
    ('auto', 'The daily drive', 'Trail Dash runs beside Google Maps in Android Auto, so your gauges and next turn share the same screen on the way to work.'),
    ('glove', 'A recall notice', 'Trail Dash checks your VIN for safety recalls and keeps your registration, insurance, and emergency contacts in the encrypted Glovebox.')]))

detector = ("""
<section class="band hero"><div class="wrap">
<div class="rise"><div class="eyebrow">Companion hardware for Trail Dash</div><h1>Dash Detector</h1><p class="lead">The Dash Detector is a compact device that monitors wireless signals around your vehicle and alerts you to threats in Trail Dash. Build one from an off-the-shelf board.</p>
<p><span class="pill red">Coming soon</span><span class="pill">DIY Add-on</span><span class="pill">ESP32-S3 boards</span><span class="pill">Built-in Meshtastic</span></p>
<div class="btns"><a class="btn solid" href="%s">Install the firmware</a></div>
<p class="small" style="margin-top:12px">One click in Chrome or Edge on a computer, with the board plugged in by USB.</p></div>
<div class="device">%s</div></div></section>
<section class="band paper"><div class="wrap"><h2>What it watches for</h2>%s<p class="small muted" style="margin-top:28px">Everything it sees goes to Trail Dash over Bluetooth and stays on your phone.</p></div></section>
@@DETAPP@@
<section class="band paper" id="setups"><div class="wrap"><h2>Recommended setups</h2>
<p class="setups-note"><b>Dash Detectors work together.</b> Pair more than one and Trail Dash shares the work between them, so you can mix boards for more coverage. Every LoRa board also speaks Meshtastic; add a second board running stock Meshtastic if you want a dedicated node.</p>
<div class="legend" aria-hidden="true"><span><i class="d-all"></i>Every board</span><span><i class="d-lora"></i>Added by LoRa boards</span><span><i class="d-sub"></i>Added by sub-GHz boards</span></div>
<div class="picks">
<div class="pick"><div class="pk-l">Best unit with a screen</div><h3>Heltec WiFi LoRa 32 V4 Expansion Kit</h3>
<p>Ready-built: the V4 in Heltec&rsquo;s case with a 2.8&Prime; touch screen. Every core find plus the LoRa finds and offline texting.</p>
<p class="pk-p">Get the 863–928&nbsp;MHz kit with the standard V4 (not the V4-R8 Gen&nbsp;2) and the L76K GNSS option.</p>@@ALT_1@@<div class="pills"><span class="pill ok">Tested</span></div>@@FINDS_1@@</div>
<div class="pick"><div class="pk-l">Best DIY build</div><h3>Heltec WiFi LoRa 32 V4 + GNSS module</h3>
<p>Our tested board and the cheapest full-feature build: the bare V4 with Heltec&rsquo;s plug-in L76K GNSS module, in a printed case: <a href="https://rockcatlabs.com/trail-dash/cases/DashDetector-V4-case-gps-coil-snapfit-v1.23a.3mf" download>download the 3MF file</a>.</p>
<p class="pk-p">Get the 863–928&nbsp;MHz standard V4 (not the V4-R8).</p>@@ALT_2@@<div class="pills"><span class="pill ok">Tested</span></div>@@FINDS_2@@</div>
<div class="pick"><div class="pk-l">Best off-the-shelf combo</div><h3>LilyGO T-Embed CC1101 + LilyGO T-Lora Pager</h3>
<p>Nothing to wire. The T-Embed adds tire sensors, key fobs and 433&nbsp;MHz; the Pager is a handheld with keyboard, GPS and LoRa for offline texting.</p>
<p class="pk-p">Get the 915&nbsp;MHz SX1262 Pager (not the CC1101 or LR1121).</p>@@ALT_3@@<div class="pills"><span class="pill">Beta</span></div>@@FINDS_3@@</div>
<div class="pick"><div class="pk-l">Best combo (most coverage)</div><h3>Heltec V4 + GNSS (DIY) + LilyGO T-Embed CC1101</h3>
<p>LoRa and sub-GHz finds together, offline texting from the V4, and Trail Dash shares the work between both detectors.</p>
<p class="pk-p">Get the 863–928&nbsp;MHz standard V4 and the L76K GNSS module.</p>@@ALT_4@@<div class="pills"><span class="pill">Most coverage</span></div>@@FINDS_4@@</div>
</div></div></section>
<section class="band" id="need"><div class="wrap split"><div><h2>What you need</h2><p class="need">A supported ESP32-S3 board, any USB power, and your phone, which supplies position. The Heltec V4 (standard, not the V4-R8) is our tested pick; LilyGO, Freenove, and other Heltec boards are supported too (<a href="@@BOARDS@@">see all boards</a>). <b class="avoid">Avoid other ESP32 types (plain ESP32, C3, C5, C6): only ESP32-S3 works.</b> <span>Optional: a Meshtastic or MeshCore radio for private channels.</span><span>Other DIY boards: the Seeed XIAO ESP32S3 &amp; Wio-SX1262 kit should work but isn't supported yet (<a href="mailto:support@rockcatlabs.com?subject=Board%%20support%%3A%%20Seeed%%20XIAO%%20ESP32S3%%20%%26%%20Wio-SX1262">ask us to add it</a>).</span></p>
</div>
<div><h2>Install</h2><p>Install the firmware from your browser in one click: use Chrome or Edge on a computer, with the board plugged in by USB. After that, Trail Dash handles updates.</p><div class="btns"><a class="btn solid" href="%s">Open the installer</a></div><p style="margin-top:22px">Questions:</p>%s<p class="small muted" style="margin-top:18px">The Dash Detector&rsquo;s detection work builds on <a href="https://squachwatch.com/">SquachWatch</a>. Thank you.</p></div></div></section>
""") % (FLASHER, DETECTOR,
       feats([('pin', 'Trackers that follow you', 'Bluetooth tags that keep showing up wherever you go, not just ones passing by.'),
              ('wifijam', 'Wi-Fi attacks and jamming', 'Signs that someone is knocking devices off Wi-Fi or faking networks, such as a WiFi Pineapple.'),
              ('map', 'Drones and hidden cameras', 'Drones overhead and wireless cameras nearby.'),
              ('cardsig', 'Card skimmers', 'Bluetooth (BLE) skimmers hidden in pumps and card readers.'),
              ('camsig', 'Police and surveillance gear', 'Known wireless signatures of patrol equipment and surveillance devices.'),
              ('campwatch', 'Camp watch', 'Alerts you when a phone or other device that isn\'t part of your group comes near camp.')]),
       FLASHER, copyrow())

BETA = '<span class="pill" style="margin:0 0 0 8px;vertical-align:middle;font-size:11px">Beta</span>'
detector = detector.replace("@@BOARDS@@", FLASHER + "#boards")
detector = (detector
  .replace("@@ALT_1@@", setup_alt("LilyGO T&#8209;Beam Supreme",
    ["Built-in GPS and LoRa radio: no add-on module", "1.3&Prime; OLED screen", "LoRa finds and offline texting"],
    "Get the 915&nbsp;MHz version (SX1262).", "Beta", True, False))
  .replace("@@ALT_2@@", setup_alt("Heltec Wireless Tracker",
    ["GPS built in: no module to fit", "0.96&Prime; color screen", "LoRa finds and offline texting"],
    "Get the 863–928&nbsp;MHz version (Heltec labels it &ldquo;HF&rdquo;).", "Beta", True, False))
  .replace("@@ALT_3@@", setup_alt("Swap the Pager for a LilyGO T&#8209;Deck Plus",
    ["Ready-made handheld with keyboard, GPS and LoRa", "2.8&Prime; touch screen", "LoRa finds and offline texting"],
    "Get the 915&nbsp;MHz version.", "Beta", True, False))
  .replace("@@ALT_4@@", setup_alt("Swap the V4 for the Expansion Kit",
    ["Same coverage, ready-built", "2.8&Prime; touch screen in Heltec&rsquo;s case", "Add the L76K GNSS option"],
    "Get the 863–928&nbsp;MHz kit with the standard V4.", "Tested", True, False))
  .replace("@@FINDS_1@@", setup_finds(True, False)).replace("@@FINDS_2@@", setup_finds(True, False))
  .replace("@@FINDS_3@@", setup_finds(True, True)).replace("@@FINDS_4@@", setup_finds(True, True)))
detector = detector.replace("@@DETAPP@@", """<section class="band" id="app"><div class="wrap"><h2>In the Trail Dash app</h2>
<p class="lead" style="margin-bottom:26px">Arriving with the app. Features marked Beta are still being tested.</p>%s</div></section>
<section class="band paper" id="use"><div class="wrap"><h2>Using the Dash Detector</h2>
<p class="lead" style="margin-bottom:26px">Pair it once, then leave it on USB power in your vehicle. It listens in the background and alerts you in Trail Dash.</p>%s</div></section>""" % (
    feats([('chat2', 'Built-in Meshtastic' + BETA, 'The Dash Detector&rsquo;s own LoRa radio speaks Meshtastic: channels, encrypted direct messages, nearby nodes, waypoints, and traceroute, with no cell signal and no extra radio. Owner and guest phones chat through it. The internet bridge (MQTT) is off by default.'),
           ('mesh', 'Meshtastic and MeshCore radios' + BETA, 'Pair either kind of radio with Trail Dash over Bluetooth for private channels, direct messages, and alerts to your group. Your position is shared only if you turn it on, and each send asks Exact or Approximate.'),
           ('sos', 'SOS', 'Send an emergency message with your position. It repeats every five minutes until you cancel it.'),
           ('people', 'Guest phone' + BETA, 'Approve a second phone. Guests see finds and messages but can\'t change settings.'),
           ('scan', 'Nearby signals' + BETA, 'Lists nearby Wi-Fi networks and Bluetooth devices, flags suspicious ones first (attack tools, evil twins, look-alikes), and shows how busy 900&nbsp;MHz and each Wi-Fi channel are.'),
           ('chip', 'Built-in flasher' + BETA, 'Install Dash Detector firmware on a board from your phone over USB.'),
           ('lock', 'Signed updates' + BETA, 'The app tells you when a detector needs an update. Update by Bluetooth or USB; updates are signed, and a failed one keeps the old version.'),
           ('detector', 'More than one Dash Detector', 'Pair several and the app shares the work between them.'),
           ('shield', 'Detector Fleet' + BETA, 'Your own Dash Detectors check in with each other over encrypted LoRa, relay SOS and camp watch alerts, and take commands from your phone. Off by default. Heltec V4 only for now.'),
           ('sat', 'Starlink gateway' + BETA, 'A Dash Detector left at your vehicle passes encrypted alerts and texts to your phone over the vehicle&rsquo;s Starlink Wi-Fi. Off until you set it up. Heltec V4 only for now.'),
           ('map', 'Wardrive map', 'Maps the Wi-Fi networks and LoRa coverage you pass. Off by default, kept on your phone, and exportable as CSV or KML.'),
           ('mesh', 'Full MeshCore', 'Channels, direct messages, contacts and adverts with your own MeshCore radio.'),
           ('people', 'Guest permissions', 'Choose what each guest phone can do on your Dash Detector.'),
           ('pin', 'Share my location', 'One master switch, off by default, stops every automatic position send. Send with location and SOS still include it.'),
           ('chip', 'Firmware card', 'The Detector tab shows each Dash Detector&rsquo;s firmware, updates it, and can flash stock Meshtastic in one tap.')]),
    feats([('phone', 'Pair in a minute', 'In Trail Dash, open &#8942; Settings &rarr; Dash Detector (or the welcome step Have a Dash Detector?) and tap it under Your detectors. The first phone to pair owns it and reconnects by itself. After that it has its own Detector tab.'),
           ('bell', 'When it finds something', 'Your phone alerts you and the find appears in Heard nearby and on the map. With no phone connected, the Dash Detector&rsquo;s screen wakes instead.'),
           ('gauge', 'Screen', 'Shows status, recent finds, and messages. It stays dark while your phone is connected, since the app is the display.'),
           ('power', 'One button', 'Press for the next page or to wake it. Hold 1 second for screen off, 3 seconds to turn it off. Hold 5 seconds in the first minute after power-up to forget paired phones.'),
           ('scan', 'Near and far', 'Each find is rated from very close to very far. It is a guide, not a distance: walls and pockets weaken signals.'),
           ('pin', 'Trackers', '&ldquo;Owner not nearby&rdquo; means a tracker is away from its owner. If one keeps following you, take it seriously. Mark your own as known and they show as &ldquo;My&hellip;&rdquo;.'),
           ('campwatch', 'Camp watch' + BETA, 'Alerts you when a new phone shows up near camp. Turn it on from the Detector tab, or let it start by itself after you have been parked for 10 minutes.'),
           ('shield', 'Your location stays private', 'It sends your messages, encrypted status between your own Dash Detectors, and your position only when you choose. Full Meshtastic node mode, off by default, lets it relay and announce like any Meshtastic node.')])))

support = ("""
<section class="band"><div class="wrap">
<h1>Support</h1><p class="lead">Use the form below or email us.</p>%s
</div></section>
<section class="band paper" id="contact"><div class="wrap split">
<div><h2>Send us a message</h2><p class="muted">Choose a topic and the part of the app; the message box shows which details help most.</p>
<p class="small muted">Messages go to %s. We only use what you send to answer you.</p></div>
<form class="cform" id="cform" novalidate>
<div class="row2"><label>Name<input name="name" autocomplete="name" required maxlength="100"></label>
<label>Email<input name="email" type="email" autocomplete="email" required maxlength="200"></label></div>
<div class="row2"><label>Topic<select name="topic"><option>Question</option><option>Bug report</option><option>Radio report</option><option>Partnership or press</option><option>Other</option></select></label>
<label>Part of the app<select name="area"><optgroup label="Trail Dash"><option>Trail Dash (general)</option><option>Dash and gauges</option><option>Vehicle and OBD2</option><option>Trail map</option><option>Radio</option><option>Messages and mesh</option><option>Alerts</option><option>Glovebox</option><option>Camp and gear</option><option>Automation triggers</option><option>Android Auto</option></optgroup><optgroup label="Dash Detector"><option>Dash Detector (general)</option><option>Dash Detector install and updates</option><option>Dash Detector pairing</option></optgroup><optgroup label="Other"><option>Website</option><option>Not sure</option></optgroup></select></label></div>
<label>Message<textarea name="message" id="cmsg" rows="10" required maxlength="5000"></textarea></label>
<input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="btns" style="margin-top:6px"><button class="btn solid" type="submit" id="csend">Send message</button></div>
<p class="small" id="cstatus" role="status" aria-live="polite"></p>
</form>
</div></section>
<section class="band"><div class="wrap"><h2>Common questions</h2>
<details open><summary>Can I get Trail Dash now?</summary><p>Not yet. Trail Dash launches on Google Play first, followed by the Dash Detector.</p></details>
<details><summary>Do I need an account?</summary><p>No. Trail Dash has no accounts, sign-ins, or ads.</p></details>
<details><summary>Does it work without cell signal?</summary><p>Gauges, pitch and roll, radios, and the Dash Detector work offline. Maps and weather need a connection or areas downloaded in advance.</p></details>
<details><summary>Which OBD2 adapter should I use?</summary><p>Any Bluetooth OBD2 adapter with the ELM327 chip; search <b>ELM327 Bluetooth OBD2</b> on Amazon. Bluetooth LE and classic adapters both work, including OBDLink, Vgate, vLinker, and Konnwei.</p></details>
<details><summary>How do I delete my data?</summary><p>Uninstall Trail Dash to remove everything it stored. We only hold emails you send us, and delete them on request.</p></details>
<details><summary>Is there an iPhone version?</summary><p>In development. Android and Android Auto come first.</p></details>
</div></section>
""") % (copyrow(), EMAIL)

support_js = """
const KEY=%s, TO=%s;
const f=document.getElementById('cform'), st=document.getElementById('cstatus'), send=document.getElementById('csend');
const val=()=>Object.fromEntries(new FormData(f));
const say=(t,c)=>{st.textContent=t;st.className='small '+(c||'')};
const mailto=d=>{const b=d.message+'\\n\\n'+d.name+(d.email?' ('+d.email+')':'');
 location.href='mailto:'+TO+'?subject='+encodeURIComponent('Rockcat Labs: '+(d.topic||'Message')+(d.area?' · '+d.area:''))+'&body='+encodeURIComponent(b)};
if(!KEY)send.textContent='Open in my email app';
const HINTS={
 'Question':'Trail Dash version (Settings > About):\\nDevice model and Android version:\\nRadio make and model (if applicable):\\nSteps taken:\\nObserved behavior:\\nExpected behavior:\\nQuestion:',
 'Bug report':'Summary:\\nSteps to reproduce:\\nExpected result:\\nActual result:\\nError message (if any):\\nDevice model and Android version:\\nTrail Dash version (Settings > About):',
 'Radio report':'Radio make and model:\\nRadio firmware version:\\nConnection type (USB-C, Bluetooth, or programming cable):\\nFunction used (control, programming, scanning, or APRS):\\nExpected result:\\nActual result:\\nError message (if any):\\nDevice model and Android version:\\nTrail Dash version (Settings > About):',
 'Partnership or press':'Organization:\\nNature of your inquiry:\\nTimeline (if any):',
 'Other':'Trail Dash version (Settings > About):\\nDevice model and Android version:\\nRadio make and model (if applicable):\\nSteps taken:\\nObserved behavior:\\nExpected behavior:\\nDetails:'};
const msg=document.getElementById('cmsg'), topic=f.elements.topic;
const hint=()=>{msg.placeholder=HINTS[topic.value]||''};topic.addEventListener('change',hint);hint();
f.addEventListener('submit',async e=>{e.preventDefault();const d=val();
 if(!d.name.trim()||!d.message.trim()||!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(d.email)){say('Please fill in your name, a valid email, and a message.','err');return}
 if(!KEY){mailto(d);return}
 if(d.botcheck)return;
 send.disabled=true;say('Sending…');
 try{const r=await fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},
   body:JSON.stringify({access_key:KEY,subject:'Rockcat Labs: '+d.topic+' · '+d.area,from_name:'rockcatlabs.com',name:d.name,email:d.email,replyto:d.email,topic:d.topic,area:d.area,message:d.message})});
  const j=await r.json().catch(()=>({}));
  if(r.ok&&j.success!==false){f.reset();say('Thanks, your message was sent. We will reply by email.','ok')}
  else throw new Error()}
 catch(e){say('Sending failed. Please try again, or email '+TO+'.','err')}
 finally{send.disabled=false}});
""" % (json.dumps(WEB3FORMS_KEY), json.dumps(EMAIL))

RADIO_BODY = """Radio make and model:
Radio firmware version:
Connection type (USB-C, Bluetooth, or programming cable):
Function used (control, programming, scanning, or APRS):
Expected result:
Actual result:
Error message (if any):
Device model and Android version:
Trail Dash version (Settings > About):
"""
from urllib.parse import quote
RADIO_MAILTO = "mailto:%s?subject=%s&body=%s" % (EMAIL, quote("Problem with my radio: "), quote(RADIO_BODY))

radios = ("""
<section class="band"><div class="wrap">
<div class="eyebrow">Trail Dash</div><h1>Radios</h1>
<p class="lead">Trail Dash controls and programs ham and GMRS radios through an Android port of <a href="https://www.chirpmyradio.com/">CHIRP</a>, and its full digital radio interface is built into the Trail Map. Radios show a Beta tag in the app until an owner confirms they work.</p>
</div></section>
<section class="band paper"><div class="wrap"><h2>What it does</h2>%s</div></section>
<section class="band" id="list"><div class="wrap split">
<div><h2>Tested radios</h2><p>Confirmed by users. Once a radio is confirmed to work, it appears here and its Beta tag clears within a day, with no app update needed.</p>
<p class="small muted" id="radio-src">List as of this page&rsquo;s last update.</p>
<p class="small"><a href="%s">See the list on GitHub</a></p></div>
<div><h3>Radio control</h3><ul class="radios" id="r-control"><li>%s Kenwood TH-D75<small>control</small></li></ul>
<h3 style="margin-top:22px">Programming (CHIRP)</h3><ul class="radios" id="r-chirp"><li>%s Kenwood TH-D75<small>programming</small></li><li>%s Baofeng BF-F8HP-PRO<small>programming</small></li></ul></div>
</div></section>
<section class="band paper" id="report"><div class="wrap split">
<div><h2>Report from the app</h2><p>In Trail Dash, tap <b>Works on my radio</b> or <b>Report a problem</b>. Your email app opens a pre-filled message; nothing is sent until you press Send.</p></div>
<div><h2>Report by email</h2><p>Radio not working, or not listed? <a href="%s">Email us</a> with the radio model, connection type, what happened, and any error message. Radio fixes go out with the next app update.</p>%s</div>
</div></section>
<section class="band"><div class="wrap"><h2>Credits</h2><p>Radio programming in Trail Dash is an Android port of <a href="https://www.chirpmyradio.com/">CHIRP</a>, the free, open-source radio programming tool built by its volunteer community and used under the GNU General Public License v3. Thank you to the CHIRP project and everyone who has added support for so many radios.</p></div></section>
""") % (feats([
    ('radio', 'Radio control', 'Tune, switch bands, and run dual-receive radios from the phone over USB-C or Bluetooth. Works with select radios.', radio_list(CONTROL_RADIOS, 'Hold to talk from the app works on all of these except the TH-D72.')),
    ('chip', 'Programming (CHIRP)', 'Read and write channel lists with an Android port of CHIRP, with no laptop needed.'),
    ('scan', 'Live scanner', 'A heat-map waterfall shows activity as it happens, including local fire, police, and EMS channels. Tap a busy channel to tune it. Works with select radios.', radio_list(SCAN_RADIOS)),
    ('aprs', 'APRS', 'Send and receive positions through the built-in sound modem or a KISS TNC, plus SmartBeaconing and a digipeater. Works with select radios.', radio_list(APRS_RADIOS)),
    ('mail', 'Winlink email', 'Email with attachments over radio, with no cell signal needed. Works with select radios.', radio_list(WINLINK_RADIOS)),
    ('tower', 'Repeaters and coverage', 'Nearby repeaters on the Trail Map, a coverage map built from what you hear, and a line-of-sight view.'),
    ('sat', 'Satellites', 'Pass tracking on the Trail Map, with satellite backup for emergency APRS. Works with select radios.', radio_list(SCAN_RADIOS)),
    ('trigger', 'Radio triggers', 'Turn radio traffic into alerts and automations, including emergency triggers.'),
]), GITHUB + "/blob/HEAD/tested-radios.json", ICONS['check'], ICONS['check'], ICONS['check'], html.escape(RADIO_MAILTO), copyrow())

radios_js = """
const CHECK=%s;
const NAMES={thd75:'Kenwood TH-D75'};
const tidy=x=>String(x).replace(/[_-]+/g,' ').toUpperCase();
const fill=(id,items,kind)=>{const ul=document.getElementById(id);ul.textContent='';
 if(!items.length){const li=document.createElement('li');li.textContent='None confirmed yet';ul.append(li);return}
 for(const name of items){const li=document.createElement('li');li.insertAdjacentHTML('afterbegin',CHECK);
  li.append(document.createTextNode(' '+name));const s=document.createElement('small');s.textContent=kind;li.append(s);ul.append(li)}};
fetch('https://raw.githubusercontent.com/RatsJelly/trail-dash/HEAD/tested-radios.json',{cache:'no-store'}).then(r=>r.ok?r.json():Promise.reject())
.then(async j=>{
 try{const r=await fetch('https://raw.githubusercontent.com/RatsJelly/trail-dash/HEAD/radios.json',{cache:'no-store'});
  if(r.ok){const m=(await r.json()).models;for(const e of (Array.isArray(m)?m:Object.values(m||{})))if(e&&e.id&&e.name&&!NAMES[e.id])NAMES[String(e.id)]=String(e.name)}}catch(e){}
 const c=(j.control||[]).map(x=>NAMES[String(x)]||tidy(x));
 const p=(j.chirp||[]).map(x=>{const a=String(x).split('|');return [a[1],a[2],a[3]].filter(Boolean).join(' ')||a[0]});
 fill('r-control',c,'control');fill('r-chirp',p,'programming');
 document.getElementById('radio-src').textContent='Live from GitHub just now.'}).catch(()=>{});
""" % repr(ICONS['check'])

def policy():
    rows = [("Maps", "OpenFreeMap, USGS, Mapzen terrain (AWS)", "The map area"),
            ("Weather, trails, public land, fires, streams, aircraft", "weather.gov, Environment Canada, MET Norway, U.S. Forest Service, BLM, USGS, NIFC, NRCS, OpenStreetMap, NASA FIRMS, adsb.lol", "Your area (about 1 km)"),
            ("Campgrounds, public-safety channels", "Recreation.gov, RadioReference", "Your area and your own key or login"),
            ("Satellites, repeaters", "CelesTrak, SatNOGS, HearHam, Pi-Star", "Nothing about you"),
            ("Recalls and VIN", "NHTSA", "The VIN or vehicle you look up"),
            ("Live road cameras", "Caltrans (cwwp2.dot.ca.gov)", "Nothing about you; no position is sent"),
            ("Balloons and gliders map layers (off by default)", "SondeHub, Open Glider Network", "Nothing about you; no position is sent (nearby ones are picked on your phone)"),
            ("Road conditions", "Caltrans; the 511 services for Idaho, Nevada, Utah, Alaska, Wisconsin and Georgia (only with your own key)", "Nothing about you; your key goes only to that state"),
            ("Fuel economy, investigations, space weather, flight restrictions, glider IDs", "FuelEconomy.gov, NHTSA, NOAA, FAA, OGN device database", "Nothing about you (FuelEconomy.gov gets the year, make and model)"),
            ("Aircraft details (route; US make and model)", "adsb.lol (api.adsb.lol); FAA aircraft registry (registry.faa.gov), a one-time download you start", "Nothing about you: the plane's call sign and its position rounded to about 10 km. The FAA file is saved on your phone, without owner names"),
            ("Line-of-sight terrain", "AWS open data", "The general area (about 20 km tiles) for about 100 km around you, every 10 minutes and after 30 km of travel"),
            ("Vehicle readings", "OBDb (GitHub)", "The make and model"),
            ("Radio lists", "GitHub (public RatsJelly/trail-dash repository)", "Nothing about you (once a day, and when you tap Refresh)"),
            ("Nearby APRS stations (off by default)", "APRS-IS", "Your area (about 1 km); your call sign and beacons if you entered one")]
    perms = [("Location", "Speed, maps, track, alerts, and mesh position backup; only while the app is running"),
             ("Bluetooth and nearby Wi-Fi", "Your OBD2 adapter, radios, the Dash Detector, sensors, dash cam, and Starlink"),
             ("Camera", "Glovebox photos and document scans, processed on the phone"),
             ("Microphone", "Decoding radio audio; nothing is recorded or sent"),
             ("Notifications", "Alerts, and (optional) Google Maps' next turn, shown live and never saved"),
             ("Fingerprint or face", "Unlocking the Glovebox; handled by Android"),
             ("Start at boot, Internet", "Restarting alerts, and the services above")]
    t1 = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % tuple(map(html.escape, r)) for r in rows)
    t2 = "".join("<tr><td>%s</td><td>%s</td></tr>" % tuple(map(html.escape, r)) for r in perms)
    return """
<section class="band paper"><div class="wrap"><h1>Privacy Policy</h1><p class="lead">Trail Dash and the Dash Detector, by Rockcat Labs. Effective December 2, 2026.</p>
<nav class="toc" aria-label="Sections"><a href="#summary">Short version</a><a href="#phone">On your phone</a><a href="#online">What goes online</a><a href="#public">What you send</a><a href="#permissions">Permissions</a><a href="#contact">Contact</a></nav></div></section>
<section class="band policy"><div class="wrap">
<h2 id="summary">The short version</h2>
<ul><li>No account, no ads, no analytics, and no tracking. We never sell or share your data.</li>
<li>Everything you enter stays on your phone. Uninstalling Trail Dash deletes it.</li>
<li>The app goes online for maps and public data, and for the optional internet bridge and Starlink gateway when you turn them on. When a service needs your location, it gets it rounded to about 1 km.</li>
<li>Radio and mesh features send what you choose to send, and only after you set them up.</li>
<li>The app sends us nothing; we only hear from you when you choose to email us.</li></ul>
<h2 id="phone">What stays on your phone</h2>
<p>Vehicles, VINs, trips, tracks, Glovebox documents, emergency contacts, radio settings, and alerts. Glovebox documents and saved logins are encrypted, and sensitive items are excluded from Android cloud backup. What the Dash Detector hears stays on your phone too: nearby devices, Meshtastic and MeshCore nodes (names and the positions they broadcast), LoRa tags, and phones' Wi-Fi searches (network names are hashed on the Dash Detector, never shown or logged). So do the Nearby Wi-Fi and Bluetooth lists, band activity, and each device's sightings log with the places it was seen. Saved Meshtastic channels and their keys are stored encrypted on your phone and never leave it. The wardrive map (off by default: Wi-Fi networks with their security type, and LoRa coverage), the sightings log and the radio contact log stay on your phone too, until you share or save them as a CSV, KML or ADIF file.</p>
<h2 id="online">What goes online</h2>
<p>Trail Dash connects directly to these public services, all over HTTPS except APRS-IS, the Open Glider Network and the internet bridge on Meshtastic's public server. Each sees your IP address, like any web request.</p>
<table class="stack"><thead><tr><th>For</th><th>Service</th><th>What it gets</th></tr></thead><tbody>%(t1)s</tbody></table>
<p style="margin-top:16px">The radio lists are public data files, checked before use. Confirmed radios keep their tested settings. Refresh this area on the map asks the same services about the area the map is showing. Two optional features also go online once you turn them on: the internet bridge and the Starlink gateway (see What you send on purpose).</p>
<h2 id="public">What you send on purpose</h2>
<ul><li><b>APRS and Winlink.</b> With a call sign entered, your call sign and position are broadcast over the air and to APRS-IS (visible on sites like aprs.fi), including the cancelable rollover beacon. Each can be turned off in Settings.</li>
<li><b>Mesh</b> (through the Dash Detector). Your messages and chosen alerts go over LoRa radio, not the internet, to your private Meshtastic channel. They are encrypted with the channel key, reach only people on that channel, and never come to us. Your position goes with them only if you choose to share it, as Exact or Approximate (about 1 mile); an SOS always includes it so your group can find you. Turn alerts off in Settings &gt; Dash Detector &gt; Mesh, and stop position sharing with Share my location.</li>
<li><b>Share my location.</b> One switch, off by default, stops every automatic position send: the Dash Detector's timed position and nearby-radio reports, the phone's position to a Meshtastic radio, APRS automatic beacons, places in automatic alert texts, map pins sent through the internet bridge, and a MeshCore radio's advert. Send with location (when you tap it) and an SOS still include your position.</li>
<li><b>Your own Meshtastic radio.</b> When you pair your own Meshtastic radio over Bluetooth, the app sends it your phone's position every 30 seconds only if you turn on Share the phone's position (off by default), as Exact or Approximate (about 1 mile); the radio shares it on the mesh as its own, your mesh messages and, only if Post alerts to the mesh is on, the Dash Detector's tracker, attack, jamming and police alerts. They go out on the channel set on your radio. On a stock radio's default public channel the key is widely known, so anyone on that channel can read them; a private channel keeps them to its members. Nothing comes to us.</li>
<li><b>Internet bridge (MQTT).</b> Off by default. When you turn it on, your texts on your channels go to Meshtastic's public server (mqtt.meshtastic.org, plain MQTT on port 1883) or to a server you choose (TLS optional), encrypted with the channel key; on the public channel that key is widely known, so anyone can read them. Map pins in them are Approximate by default, or Exact, or removed. Your radio's node number goes with them. Only if you also turn on Uplink texts I hear from others do other people's public-channel texts go too. Texts from the internet show in Messages, and are re-sent over LoRa only if you turn that on. Logins for your own server are kept encrypted on your phone. Nothing comes to us.</li>
<li><b>Detector texts.</b> With a Dash Detector on a LoRa board, your texts, the name you choose and, only when you press the pin button, your GPS position go out over LoRa radio. On Meshtastic's public channel anyone nearby with a Meshtastic radio can read them; a private channel uses its own key (kept encrypted on your phone), and direct messages are end-to-end encrypted. Names and positions other people share stay on your phone, and nothing comes to us. If you turn on Full Meshtastic node (off by default), the Dash Detector also relays other people's messages, announces its name every 3 hours and its battery level every 30 minutes, and sends your position only if you pick a schedule (every 15, 30 or 60 minutes), Exact or Approximate (Approximate by default). It can also report which radios it hears nearby every 3 hours, and hold the last 30 texts for radios that were out of range (private channels only, by default). A waypoint you send has its own Exact or Approximate choice.</li>
<li><b>MeshCore.</b> When you pair your own MeshCore radio, the app sends it your direct and channel messages and, only if you turn it on, the Dash Detector's alerts to a MeshCore channel. Your radio's advert carries your position only if you turn that on (Approximate or Exact), and Send with location adds it to a single message. Contacts' names and shared positions stay on your phone, and nothing comes to us.</li>
<li><b>Several Dash Detectors and guest phones.</b> The app tells each connected Dash Detector whether your phone has a GPS fix, without sending the position, and sends your position every minute to a T-Deck Plus Dash Detector, which keeps it in memory and shares it only when you press Send. Your Dash Detectors always relay each other's finds over LoRa, protected by a shared key. Another phone joins your Dash Detector as a guest only after you tap Allow; its messages pass through the Dash Detector. None of this reaches us.</li>
<li><b>Detector Fleet.</b> Off by default. Your own Dash Detectors send each other camp watch, tracker and attack alerts, status and positions over LoRa, encrypted and authenticated with keys made from your fleet key; other Meshtastic radios pass them on without being able to read them. Nothing comes to us.</li>
<li><b>Starlink gateway.</b> Off until you set it up. A Dash Detector left at your vehicle joins its Starlink Wi-Fi (the Wi-Fi name and password you enter go to that Dash Detector over your paired link and are kept there) and passes alerts, status, commands and texts through a private, randomly named topic on ntfy.sh, which your phone checks every minute. Everything on that topic is encrypted and authenticated with your fleet key before it leaves your phone or Dash Detector, so ntfy.sh sees only the topic name and your IP address. If you choose, the gateway Dash Detector also sends your private-channel texts to Meshtastic's server over TLS. Nothing comes to us.</li>
<li><b>Radio reports.</b> "Works on my radio" and "Report a problem" open your own email app. Nothing is sent until you press Send.</li></ul>
<p>Paired gear (OBD2 adapter, radios, the Dash Detector, sensors) talks only to your phone, and the Dash Detector's device list stays there. So does what the Dash Detector's add-on radios pick up (key fobs, tire pressure sensors, including other vehicles', NFC tags and IR signals) and your phone's own paired Bluetooth devices: shown and kept only on your phone.</p>
<h2 id="permissions">Permissions</h2>
<p>Android asks the first time a feature needs each one, and you can change them any time.</p>
<table class="stack"><thead><tr><th>Permission</th><th>Why</th></tr></thead><tbody>%(t2)s</tbody></table>
<h2 id="contact">Changes and contact</h2>
<p>Changes will be posted here with a new date. Questions or deletion requests: <a href="mailto:%(e)s">%(e)s</a>.</p>
<p class="small muted">Trail Dash is made for drivers and is not intended for children.</p>
<p class="small muted">This website uses no cookies or analytics. The support form %(form)s. Fonts load from Google Fonts.</p>
</div></section>""" % {'e': EMAIL, 't1': t1, 't2': t2, 'form': ("sends your message to %s via Web3Forms" % EMAIL) if WEB3FORMS_KEY else ("opens your email app with a message to %s; nothing is sent until you press Send" % EMAIL)}

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" rx="44" fill="#141110"/>'
           '<g transform="translate(100 106) scale(.8) translate(-100 -103)" fill="none" stroke="%s" stroke-width="14" '
           'stroke-linecap="round" stroke-linejoin="round">%s</g></svg>') % (TAN, MARK_PATHS)

NOT_FOUND = """<section class="band" style="min-height:50vh"><div class="wrap"><h1>Off the map</h1>
<p class="lead">That page isn't here. Try the <a href="index.html">home page</a> or <a href="support.html">support</a>.</p></div></section>"""

def build():
    vbody, vcss, vjs, vn = versions_page.page()
    vbody = "<style>%s</style>" % vcss + vbody
    out = {
        "index.html": shell("index.html", "Rockcat Labs", "Rockcat Labs makes Trail Dash, a vehicle dashboard for daily driving, off-roading, and camping, and the Dash Detector.", home),
        "trail-dash.html": shell("trail-dash.html", "Trail Dash · Rockcat Labs", TAGLINE, trail),
        "detector.html": shell("detector.html", "Dash Detector · Rockcat Labs", "A DIY add-on that warns Trail Dash about trackers, drones, hidden cameras, devices near camp, and more.", detector),
        "radios.html": shell("radios.html", "Radios · Trail Dash", "Ham and GMRS radios confirmed to work with Trail Dash, and how to report yours.", radios, radios_js),
        "support.html": shell("support.html", "Support · Rockcat Labs", "Help and contact for Trail Dash and the Dash Detector.", support, support_js),
        "privacy.html": shell("privacy.html", "Privacy Policy · Trail Dash", "The Trail Dash privacy policy.", policy()),
        "versions.html": shell("versions.html", "About · Rockcat Labs", "The story so far: how Trail Dash was built, version by version.", vbody, vjs),
        "404.html": shell("404.html", "Not found · Rockcat Labs", "Page not found.", NOT_FOUND, base='<base href="/">'),
        "favicon.svg": FAVICON,
        ".nojekyll": "",
        "sitemap.xml": '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join("  <url><loc>https://rockcatlabs.com/%s</loc></url>\n" % ("" if n == "index.html" else n)
                      for n in ["index.html"] + [p for p, _ in PAGES])
            + "</urlset>\n",
        "robots.txt": "User-agent: *\nAllow: /\n\nSitemap: https://rockcatlabs.com/sitemap.xml\n",
    }
    if OFFLINE:
        ph = OFFLINE_BODY % (EMAIL, EMAIL, "" if PRIVACY_OFFLINE else PRIVACY_BTN)
        for n in ["index.html", "trail-dash.html", "detector.html", "radios.html", "support.html", "versions.html"] + (["privacy.html"] if PRIVACY_OFFLINE else []):
            page = shell(n, "Rockcat Labs", "Trail Dash and the Dash Detector are coming soon.", ph)
            if n != "index.html":
                page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex">', 1)
            out[n] = page
        out["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            "  <url><loc>https://rockcatlabs.com/</loc></url>\n" + ("" if PRIVACY_OFFLINE else "  <url><loc>https://rockcatlabs.com/privacy.html</loc></url>\n") + "</urlset>\n")
    if USE_DOMAIN:
        out["CNAME"] = "rockcatlabs.com\n"
    for name, text in out.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print("built site v%s: %d files" % (SITE_VERSION, len(out)))

if __name__ == "__main__":
    build()
