#!/usr/bin/env python3
"""Builds the rockcatlabs.com site (GitHub Pages) into the repo root.

Each page is self-contained (its CSS is inlined), so it previews anywhere.
Edit the text here, then run:  python3 tools/build.py
Site version is in SITE_VERSION; bump it on every change.
"""
import math, os, html, json

SITE_VERSION = "1.5.1"
# Set True once rockcatlabs.com is bought and verified in GitHub: writes the CNAME file for the custom domain.
USE_DOMAIN = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL = "rockcatlabs@gmail.com"
# Web3Forms access key for the support form (public by design; messages go to EMAIL). Empty = the form opens the visitor's email app instead.
WEB3FORMS_KEY = ""
GITHUB = "https://github.com/RatsJelly/trail-dash"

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

DETECTOR = ('<svg class="scene" viewBox="0 -28 600 408" role="img" aria-label="The Trail Dash Detector case with its two antennas, picking up a tracker, a drone and a camera">'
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
  'detector': ic('<rect x="10" y="17" width="12" height="11" rx="2"/><path d="M13 17 V9 M19 17 V9"/><path d="M7 12 A9 9 0 0 1 25 12 M3 9 A14 14 0 0 1 29 9"/>'),
  'lock': ic('<rect x="7" y="14" width="18" height="13" rx="3"/><path d="M11 14 V10 A5 5 0 0 1 21 10 V14"/>'),
  'code': ic('<path d="M11 9 L4 16 L11 23 M21 9 L28 16 L21 23 M18 6 L14 26"/>'),
  'check': ic('<circle cx="16" cy="16" r="12"/><path d="M10 16.5 L14 20.5 L22 12"/>'),
  'mail': ic('<rect x="4" y="8" width="24" height="17" rx="3"/><path d="M5 10 L16 18 L27 10"/>'),
  'mesh': ic('<circle cx="7" cy="24" r="3"/><circle cx="25" cy="24" r="3"/><circle cx="16" cy="8" r="3"/><path d="M9 21.5 L14 10.5 M18 10.5 L23 21.5 M10 24 H22"/>'),
  'sos': ic('<circle cx="16" cy="16" r="12"/><path d="M16 9 V17 M16 22 V22.5"/>'),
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
.cform textarea{resize:vertical}.cform :focus-visible{outline:3px solid var(--accent);outline-offset:1px}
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
footer a{color:var(--nightink)}footer .brand{font-size:17px;margin-right:auto}footer .mark{width:28px;height:28px}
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
@media(prefers-reduced-motion:no-preference){.rise{animation:rise .4s ease-out both}@keyframes rise{from{transform:translateY(14px);opacity:0}}}
"""

PAGES = [("trail-dash.html", "Trail Dash"), ("detector.html", "Detector"), ("radios.html", "Radios"), ("support.html", "Support"), ("privacy.html", "Privacy")]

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
    nav = "".join('<a href="%s"%s>%s</a>' % (f, ' aria-current="page"' if f == fname else '', t) for f, t in PAGES)
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">%s<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title><meta name="description" content="%s"><meta name="theme-color" content="#141110"><meta name="color-scheme" content="light">
%s<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700&display=swap">
<style>%s</style>
<script>document.addEventListener('DOMContentLoaded',()=>{for(const c of document.querySelectorAll('.stack td')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}})</script>
</head><body>
<header class="top"><div class="wrap"><a class="brand" href="index.html">%s Rockcat Labs</a><nav aria-label="Main">%s</nav></div></header>
<div class="notice" role="note"><div class="wrap"><b>Coming soon.</b> Trail Dash and the Trail Dash Detector are not available yet. Trail Dash is headed to Google Play first.</div></div>
<main>%s</main>
<footer class="band"><div class="wrap"><a class="brand" href="index.html">%s Rockcat Labs</a>
<a href="mailto:%s">%s</a><a href="%s">GitHub</a><a href="privacy.html">Privacy</a><span>© 2026 Rockcat Labs</span></div></footer>
<script>{
for(const a of document.querySelectorAll('a[href^="mailto:"]')){a.addEventListener('click',()=>{const t=a.href.slice(7).split('?')[0];
 try{navigator.clipboard.writeText(t).then(()=>{let n=a.nextElementSibling;if(!n||!n.classList.contains('copied')){n=document.createElement('span');n.className='copied';a.after(n)}
  n.textContent='Address copied';clearTimeout(n._t);n._t=setTimeout(()=>n.remove(),2500)}).catch(()=>{})}catch(e){}})}
%s
}</script>
</body></html>
""" % (base, html.escape(title), html.escape(desc), meta(fname, title, desc), CSS, MARK, nav, body, MARK, EMAIL, EMAIL, GITHUB, extra_js)

def copyrow(cls=""):
    return '<div class="copyrow %s">%s<a href="mailto:%s">%s</a></div>' % (cls, ICONS['mail'], EMAIL, EMAIL)

def feats(items):
    return '<div class="grid">' + "".join('<div class="feat">%s<h3>%s</h3><p>%s</p></div>' % (ICONS[i], h, p) for i, h, p in items) + '</div>'

# ---------------------------------------------------------------- pages
TAGLINE = "Your one-stop vehicle dashboard for daily driving, off-roading, and camping."

home = ("""
<section class="band hero"><div class="wrap">
<div class="rise">
<h1>Vehicle software and hardware for people who drive beyond the pavement.</h1>
<p class="lead">We build Trail Dash, a dashboard app for daily driving, off-roading, and camping, and the Trail Dash Detector, a companion device that watches for wireless threats around the vehicle, your offline camp security.</p>
<div class="btns"><a class="btn solid" href="trail-dash.html">Trail Dash</a><a class="btn" href="detector.html">Trail Dash Detector</a></div></div>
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
<a class="product" href="trail-dash.html">%s<div><h3>Trail Dash</h3><p>%s Engine gauges, pitch and roll, radios, power systems, and trail maps on one screen, built for Android Auto beside Google Maps.</p>
<p><span class="pill">Android</span><span class="pill">Android Auto</span><span class="pill red">Coming soon to Google Play</span></p></div><span class="go">Product overview →</span></a>
<a class="product" href="detector.html">%s<div><h3>Trail Dash Detector</h3><p>A compact ESP32 device that detects trackers, drones, hidden cameras, and other wireless threats, and can relay alerts to a group over a Meshtastic mesh.</p>
<p><span class="pill">Heltec WiFi LoRa 32 V4</span><span class="pill red">Coming soon</span></p></div><span class="go">Product overview →</span></a>
</div></div></section>
<section class="band"><div class="wrap"><div class="eyebrow">Principles</div><h2>How we build</h2><div style="margin-top:32px">%s</div></div></section>
<section class="band paper"><div class="wrap split"><div><div class="eyebrow">Contact</div><h2>Talk to us</h2><p class="muted">Partnerships, press, support, or a radio report: one address reaches the developer.</p></div>
<div>%s<p class="small muted" style="margin-top:14px">Or open an issue on <a href="%s">GitHub</a>.</p></div></div></section>
""") % (PHONE, app_icon('appicon', 'h'), TAGLINE, ICONS['detector'],
       feats([('lock', 'Privacy first', 'No account, no ads, no analytics, and no tracking. User data stays on the phone and is never sold or shared.'),
              ('code', 'Open and checkable', 'The list of tested radios is public on GitHub, so anyone can see what has been confirmed.'),
              ('check', 'Verified before release', 'Radios and features stay marked Beta until owners confirm them.')]),
       copyrow(), GITHUB)

trail = ("""
<section class="band hero"><div class="wrap">
<div class="rise">%s<h1 style="margin-top:24px">Trail Dash</h1><p class="lead">%s</p>
<p><span class="pill">Android</span><span class="pill">Android Auto</span><span class="pill red">Coming soon to Google Play</span></p>
<p class="small">Not available yet. When it launches it will be a paid app with no ads, no account, and no subscriptions. An iPhone version is in the works.</p></div>
<div><div class="device">%s</div><p class="caption">Sample screen: Trail Dash on the right, Google Maps on the left, in Android Auto split screen.</p></div>
</div></section>
<section class="band paper"><div class="wrap"><h2>Everything on one dash</h2>%s</div></section>
<section class="band"><div class="wrap split">
<div><h2>Many vehicles, no fuss</h2><p>Add each vehicle you drive. Trail Dash opens on its own when your car's Bluetooth or your OBD2 adapter connects, and switches to that vehicle's gauges and records.</p>
<p>Your phone is always the gauge, so there's nothing else to mount or wire for the basics: plug in a Bluetooth OBD2 adapter and go.</p></div>
<div><h2>What's still Beta</h2><table class="stack"><thead><tr><th>Feature</th><th>Status</th></tr></thead><tbody>
<tr><td>Kenwood TH-D75 control and programming</td><td>Tested</td></tr>
<tr><td>Android Auto</td><td>Ready</td></tr>
<tr><td>Control of other radios</td><td>Beta until owners confirm</td></tr>
<tr><td>Programming untested radio models</td><td>Beta until owners confirm</td></tr>
<tr><td>Trail Dash Detector</td><td>Beta</td></tr></tbody></table>
<p class="small muted" style="margin-top:12px">Confirmed radios lose their Beta tag right away through the <a href="radios.html">tested-radios list</a>, no app update needed.</p></div>
</div></section>
<section class="band paper"><div class="wrap split"><div><h2>Private by design</h2><p>Trail Dash keeps your vehicles, tracks, documents, and radio logs on your phone. It only goes online for maps and public data, and rounds your position to about 1 km when a service needs to know where you are.</p>
<a class="btn" href="privacy.html">Read the privacy policy</a></div>
<div><h2>Questions?</h2><p>Write to us any time. The app's own "Report a problem" button fills in the details for you.</p>%s</div></div></section>
""") % (app_icon('appicon', 't'), TAGLINE, PHONE,
       feats([('gauge', 'Gauges and OBD2', 'Live engine readings from a Bluetooth OBD2 adapter, trouble codes with plain titles, trip and fuel records, for many makes.'),
              ('tilt', 'Pitch and roll', 'An inclinometer with warnings before things get steep, plus an optional rollover beacon with a 30-second countdown you can cancel.'),
              ('auto', 'Made for Android Auto', 'Sits next to Google Maps in split screen, and can show Maps\' next turn on the Dash.'),
              ('radio', 'Ham radio', 'Control and CHIRP-style programming over USB-C, APRS, Winlink email, and a map of the repeaters you can actually reach.'),
              ('power', 'Power and camp', 'Victron batteries and solar, Starlink Mini, up to 12 Switch-Pros switches, fridge, propane, and tire sensors, dash cams.'),
              ('map', 'Trails and conditions', 'Maps you can download, trails, public land and camping, weather alerts, fires, stream levels, aircraft overhead.'),
              ('glove', 'Glovebox', 'Encrypted documents and photos, emergency contacts, incident notes, and recall checks for your VIN.'),
              ('detector', 'Pairs with the Detector', 'Add the Trail Dash Detector and its warnings show up right on your dash.')]),
       copyrow())

detector = ("""
<section class="band hero"><div class="wrap">
<div class="rise"><div class="eyebrow">Companion hardware</div><h1>Trail Dash Detector</h1><p class="lead">A small ESP32 board that rides in your vehicle, listens to the wireless gear around you, and warns Trail Dash when something looks wrong.</p>
<p><span class="pill red">Coming soon</span><span class="pill">Heltec WiFi LoRa 32 V4</span><span class="pill">Meshtastic link</span></p>
<p class="small">Not available yet. The firmware and a browser installer will be published here when they are ready.</p></div>
<div class="device">%s</div></div></section>
<section class="band paper"><div class="wrap"><h2>What it watches for</h2>%s</div></section>
<section class="band"><div class="wrap split">
<div><h2>Alerts for your whole group</h2>%s</div>
<div><h2>Hardware</h2><table class="stack"><thead><tr><th>Part</th><th>Details</th></tr></thead><tbody>
<tr><td>Detector board</td><td>Heltec WiFi LoRa 32 V4, the standard version (ESP32-S3R2). The V4-R8 has a different pinout and isn't supported.</td></tr>
<tr><td>Mesh board (optional)</td><td>A second Heltec V4 running stock Meshtastic, joined by 4 wires.</td></tr>
<tr><td>GPS (optional)</td><td>A GPS module on the Meshtastic board; the Detector takes its position from there, with your phone as backup.</td></tr>
<tr><td>Power</td><td>One USB port runs both boards.</td></tr>
<tr><td>Screen</td><td>The board's own OLED shows status and alerts, and dims itself when nothing is happening.</td></tr></tbody></table></div>
</div></section>
<section class="band paper"><div class="wrap split"><div><h2>Credits</h2><p>The Detector's detection work builds on <a href="https://squachwatch.com/">SquachWatch</a>. Thank you.</p></div>
<div><h2>Availability</h2><p>The Trail Dash Detector is not available yet. Its firmware and a one-click browser installer will be published here when they are ready. Questions in the meantime:</p>%s</div></div></section>
""") % (DETECTOR,
       feats([('detector', 'Trackers that follow you', 'Bluetooth tags that keep showing up wherever you go, not just ones passing by.'),
              ('radio', 'Wi-Fi attacks and jamming', 'Signs that someone is knocking devices off Wi-Fi or faking networks, such as a WiFi Pineapple.'),
              ('map', 'Drones and hidden cameras', 'Drones overhead and wireless cameras nearby.'),
              ('lock', 'Card skimmers', 'Bluetooth (BLE) skimmers hidden in pumps and card readers.'),
              ('gauge', 'Police and surveillance gear', 'Known wireless signatures of patrol equipment and surveillance devices.'),
              ('check', 'Stays on your phone', 'Everything it sees goes to Trail Dash over Bluetooth and stays on your phone.')]),
       feats([('mesh', 'Meshtastic mesh', 'Wire it to a stock Meshtastic board and chosen alerts go out to your private group channel, no cell signal needed.'),
              ('sos', 'SOS button', 'Press SOS and the group gets an emergency message with your position.'),
              ('chip', 'Messages both ways', 'Read and send mesh messages from Trail Dash, with a link check that tells you in plain words if a wire is wrong.')]),
       copyrow())

support = ("""
<section class="band"><div class="wrap split">
<div><h1>Support</h1><p class="lead">Write to us with the form below or by email. Both reach the developer directly.</p>%s</div>
<div><h2>Radios</h2><p>Which radios are confirmed, how the Beta tag works, and how to report a radio are on the <a href="radios.html">Radios page</a>.</p></div>
</div></section>
<section class="band paper" id="contact"><div class="wrap split">
<div><h2>Send us a message</h2><p class="muted">Questions, bug reports, radio reports, partnerships or press. For an app problem, include your phone model, the Trail Dash version (Settings, About), and what you were doing.</p>
<p class="small muted">Messages go to %s. We only use what you send to answer you.</p></div>
<form class="cform" id="cform" novalidate>
<div class="row2"><label>Name<input name="name" autocomplete="name" required maxlength="100"></label>
<label>Email<input name="email" type="email" autocomplete="email" required maxlength="200"></label></div>
<label>Topic<select name="topic"><option>Question</option><option>Bug report</option><option>Radio report</option><option>Partnership or press</option><option>Other</option></select></label>
<label>Message<textarea name="message" rows="6" required maxlength="5000"></textarea></label>
<input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="btns" style="margin-top:6px"><button class="btn solid" type="submit" id="csend">Send message</button></div>
<p class="small" id="cstatus" role="status" aria-live="polite"></p>
</form>
</div></section>
<section class="band"><div class="wrap"><h2>Common questions</h2>
<details open><summary>Can I get Trail Dash now?</summary><p>Not yet. Trail Dash is coming soon to Google Play, and the Trail Dash Detector will follow. Email us to hear when they launch.</p></details>
<details><summary>Do I need an account?</summary><p>No. Trail Dash has no account, no sign-in, and no ads.</p></details>
<details><summary>Does it work without cell signal?</summary><p>Gauges, pitch and roll, radios, and the Detector all work offline. Maps, weather, and other online data need a connection, or map areas you downloaded before you left.</p></details>
<details><summary>Which OBD2 adapter should I use?</summary><p>Any Bluetooth OBD2 adapter built on the ELM327 chip. Search for <b>ELM327 Bluetooth OBD2</b> on Amazon or anywhere adapters are sold. Trail Dash works with both Bluetooth LE and classic Bluetooth ELM327 adapters, including OBDLink, Vgate, vLinker, and Konnwei. We drive with an OBDLink CX.</p></details>
<details><summary>What does the Beta tag mean?</summary><p>That feature or radio hasn't been confirmed in a real vehicle yet. It should work, and your report helps us remove the tag.</p></details>
<details><summary>How do I delete my data?</summary><p>Uninstalling Trail Dash removes everything it stored on your phone. The only thing we ever hold is email you chose to send; ask and we'll delete it.</p></details>
<details><summary>Is there an iPhone version?</summary><p>It's in the works. Trail Dash is on Android and Android Auto first.</p></details>
</div></section>
""") % (copyrow(), EMAIL)

support_js = """
const KEY=%s, TO=%s;
const f=document.getElementById('cform'), st=document.getElementById('cstatus'), send=document.getElementById('csend');
const val=()=>Object.fromEntries(new FormData(f));
const say=(t,c)=>{st.textContent=t;st.className='small '+(c||'')};
const mailto=d=>{const b=d.message+'\\n\\n'+d.name+(d.email?' ('+d.email+')':'');
 location.href='mailto:'+TO+'?subject='+encodeURIComponent('Rockcat Labs: '+(d.topic||'Message'))+'&body='+encodeURIComponent(b)};
if(!KEY)send.textContent='Open in my email app';
f.addEventListener('submit',async e=>{e.preventDefault();const d=val();
 if(!d.name.trim()||!d.message.trim()||!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(d.email)){say('Please fill in your name, a valid email and a message.','err');return}
 if(!KEY){mailto(d);return}
 if(d.botcheck)return;
 send.disabled=true;say('Sending…');
 try{const r=await fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},
   body:JSON.stringify({access_key:KEY,subject:'Rockcat Labs: '+d.topic,from_name:'rockcatlabs.com',name:d.name,email:d.email,replyto:d.email,topic:d.topic,message:d.message})});
  const j=await r.json().catch(()=>({}));
  if(r.ok&&j.success!==false){f.reset();say('Thanks, your message was sent. We will reply by email.','ok')}
  else throw new Error()}
 catch(e){say('Sending failed. Please try again, or email '+TO+'.','err')}
 finally{send.disabled=false}});
""" % (json.dumps(WEB3FORMS_KEY), json.dumps(EMAIL))

radios = ("""
<section class="band"><div class="wrap split">
<div><div class="eyebrow">Trail Dash</div><h1>Radios</h1><p class="lead">Trail Dash controls and programs ham radios. A radio keeps a Beta tag in the app until owners confirm it works.</p></div>
<div><h2>How the Beta tag works</h2><p>Radios that haven't been confirmed yet show a Beta tag. When owners confirm one, it goes on the tested list below. The app reads that list from GitHub once a day and drops the Beta tag, with no app update needed.</p></div>
</div></section>
<section class="band paper" id="list"><div class="wrap split">
<div><h2>Tested radios</h2><p>Radios on this list have been confirmed by owners and show no Beta tag in Trail Dash.</p>
<p class="small muted" id="radio-src">Showing the list as of this page's last update.</p>
<p class="small"><a href="%s">See the list on GitHub</a></p></div>
<div><h3>Radio control</h3><ul class="radios" id="r-control"><li>%s Kenwood TH-D75<small>control</small></li></ul>
<h3 style="margin-top:22px">Programming (CHIRP-style)</h3><ul class="radios" id="r-chirp"><li>%s Kenwood TH-D75<small>programming</small></li></ul></div>
</div></section>
<section class="band"><div class="wrap split">
<div><h2>Report a radio</h2><p>In Trail Dash, tap <b>Works on my radio</b> or <b>Report a problem</b>: your own email app opens a message with the radio model, how it was connected, and what the app said. Nothing is sent until you press Send, and you can edit anything first.</p></div>
<div><h2>Radio not listed?</h2><p>Tell us which radio you have and how you connect it. Use the <a href="support.html#contact">message form</a> (topic: Radio report) or write to us.</p>%s</div>
</div></section>
""") % (GITHUB + "/blob/HEAD/tested-radios.json", ICONS['check'], ICONS['check'], copyrow())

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
    rows = [("Maps", "OpenFreeMap, USGS The National Map, Mapzen terrain tiles (AWS)", "The map area you're viewing or downloading"),
            ("Weather and alerts", "weather.gov (U.S.), Environment Canada, MET Norway", "Your approximate location"),
            ("Trails, public land, camping", "U.S. Forest Service, BLM, USGS PAD-US, NIFC, NRCS SNOTEL, OpenStreetMap (Overpass)", "The map area around you"),
            ("Federal campgrounds", "Recreation.gov RIDB", "Your approximate location and your own free key"),
            ("Fire detections", "NASA FIRMS", "The map area around you and your own free key"),
            ("Stream levels", "USGS Water Data", "The map area around you"),
            ("Aircraft nearby", "adsb.lol", "Your approximate location"),
            ("Satellites", "CelesTrak, SatNOGS", "Nothing about you"),
            ("Repeaters and reflectors", "HearHam, Pi-Star", "Nothing about you (whole lists are downloaded)"),
            ("Public safety channels", "RadioReference", "Your own RadioReference login and your area"),
            ("Recalls, complaints, VIN", "NHTSA (api.nhtsa.gov, vPIC)", "The VIN, or the make, model, and year you look up"),
            ("Vehicle readings", "OBDb (GitHub)", "The make and model being downloaded"),
            ("APRS stations nearby", "APRS-IS (rotate.aprs2.net)", "Only if you turn it on: your area (about 1 km) and range; your call sign and beacons if you entered one (see below)"),
            ("Tested-radios list and radio profiles", "GitHub (raw.githubusercontent.com; api.github.com when you tap Refresh)", "Nothing about you (public lists, read once a day, or right away when you tap Refresh)")]
    perms = [("Location (while the app or its service is running)", "Speed, the map, your track, cell signal marks, the mesh position backup (only with a Meshtastic radio linked to the Detector), nearby conditions, and alerts on the move"),
             ("Nearby devices (Bluetooth)", "The OBD2 adapter, radios, the Detector, Victron, and other sensors"),
             ("Nearby Wi-Fi devices", "The dash cam's Wi-Fi and Starlink"),
             ("Camera", "Glovebox photos, document scans (Trail Dash's own scanner finds the edges and flattens the page on the phone; no picture is sent anywhere), and the hidden-camera finder"),
             ("Microphone", "Decoding radio audio (APRS, the waterfall, USB radio audio); nothing is recorded or sent"),
             ("Notifications", "Alerts and the running status"),
             ("Notification access (optional)", "Google Maps' next turn only"),
             ("Fingerprint or face", "Unlocking the Glovebox; handled by Android, the app never sees it"),
             ("Start at boot", "Restarting alerts after the phone restarts"),
             ("Internet", "The online services listed above")]
    t1 = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % tuple(map(html.escape, r)) for r in rows)
    t2 = "".join("<tr><td>%s</td><td>%s</td></tr>" % tuple(map(html.escape, r)) for r in perms)
    return """
<section class="band paper"><div class="wrap"><h1>Trail Dash Privacy Policy</h1><p class="lead">Effective November 28, 2026. Covers the Trail Dash app for Android and the Trail Dash Detector, by Rockcat Labs.</p>
<nav class="toc" aria-label="Sections"><a href="#summary">Summary</a><a href="#phone">On your phone</a><a href="#online">What goes online</a><a href="#public">Made public</a><a href="#devices">Devices</a><a href="#permissions">Permissions</a><a href="#contact">Contact</a></nav></div></section>
<section class="band policy"><div class="wrap">
<h2 id="summary">Summary</h2>
<p>Trail Dash keeps your data on your phone. It has no account, no ads, no analytics, and no tracking, and the developer, Rockcat Labs, never sells or shares your data. The developer only receives what you choose to email (see Radio reports).</p>
<p>The app only goes online to fetch maps and public data, such as weather alerts, trail conditions, and safety recalls, and, if you turn it on, to list nearby stations on the public APRS radio network. Those requests go straight from your phone to the public service named below, and some include your position rounded to about 1 km so the service can answer for where you are.</p>
<p>This policy covers the Trail Dash app for Android and the Trail Dash Detector by Rockcat Labs, who can be reached at <a href="mailto:%(e)s">%(e)s</a>.</p>
<h2 id="phone">What stays on your phone</h2>
<p>Everything you enter or the app records is stored only on your phone. That includes:</p>
<ul><li>Your vehicles, VINs, gauge readings, trip and fuel records, trouble-code history, and recall checks</li><li>Your GPS track, pins, saved trails, and imported GPX files</li>
<li>Glovebox documents and photos, incident notes, emergency contacts, and roadside shortcuts</li><li>Radio channels and backups, call signs, contact log, and scan history</li><li>Alerts, the event log, and the crash log</li></ul>
<p>Glovebox documents and their index are encrypted on the phone. Logins and keys you enter (RadioReference, NASA FIRMS, Recreation.gov) are encrypted with a key that never leaves the phone.</p>
<p>Android's cloud backup leaves out the Glovebox, VINs, incident details, emergency contacts, logins, and device keys. A direct phone-to-phone transfer can still copy them to your new phone. Uninstalling Trail Dash deletes all of its data.</p>
<h2 id="online">What goes online, and to whom</h2>
<p>Trail Dash talks directly to these public services. Each receives only what it needs to answer, along with your phone's IP address, as with any internet request. Where a service needs your position, Trail Dash rounds it to about 1 km (0.01°) before sending; all of these connections are encrypted (HTTPS) except APRS-IS, below. Their own privacy policies apply to what they receive.</p>
<table class="stack"><thead><tr><th>Feature</th><th>Service</th><th>What it receives</th></tr></thead><tbody>%(t1)s</tbody></table>
<p>None of these requests carry your name, account, contacts, or documents. Opening a trail in onX, Google Maps, or a website hands that place to that app or site, under its own policy.</p>
<p><b>Radio list from GitHub.</b> Once a day, and right away when you tap Refresh in Settings &gt; Radio &gt; Online commands, Trail Dash downloads two public files from the developer's GitHub repository: radios.json (radio model settings and the serial commands for radio families the app already supports) and tested-radios.json (which radios users have confirmed work). The daily download uses raw.githubusercontent.com; Refresh uses api.github.com so a fix shows up within a minute, and falls back to raw.githubusercontent.com. The request is a plain download: no account, name, location, radio, or device details are sent, only what any web request carries (your IP address), and GitHub's privacy policy applies to that. The files are data, not code: every command is checked against a built-in list before use (no transmit commands, no settings writes), and a radio that's been verified working keeps its tested settings whatever the files say. The last copy is kept on your phone so the app works offline.</p>
<h2 id="public">Things you choose to make public</h2>
<p>Some radio features exist to broadcast, so what they send is public by design. Sending anything needs your call sign, which Trail Dash only has if you enter it (and an amateur radio license to hold one); you can turn each of these off in Settings.</p>
<ul><li><b>APRS-IS (off unless you turn it on)</b> connects to the public APRS-IS network (rotate.aprs2.net) over the internet. That network is unencrypted by design, like the radio side of APRS. To list stations near you it sends the server your area, rounded to about 1 km, and the range you chose. With your call sign entered, your beacons and the packets your radio hears are also passed to APRS-IS and can be seen on sites like aprs.fi.</li>
<li><b>APRS beacons</b> send your call sign and position over the air.</li>
<li><b>APRS messages and Winlink email</b> go out under your call sign, as the amateur service requires.</li>
<li><b>The rollover beacon (on by default once APRS is set up)</b> sends an emergency APRS position with your call sign after a 30-second countdown you can cancel.</li>

<li><b>Mesh messages and alerts (only with a Detector wired to a Meshtastic radio):</b> messages you send, and the alert kinds you turn on, go out over the LoRa mesh radio (not the internet) to the channel you set. The Meshtastic radio also shares your position with that channel, as its own settings say (how often, and how precise). That position comes from the Meshtastic board's own GPS when it has a fix. While a Meshtastic radio is linked to the Detector, Trail Dash gives the Detector your phone's position (at most every 15 seconds, over Bluetooth or USB) as a backup; the Detector passes it to the Meshtastic radio only when the board has no GPS fix, or when you pick Phone as the position source. Alerts sent to the mesh include where they happened. Mesh positions are not rounded, so your group can find you. Anyone with that channel's key can read them, so use a private channel. In Settings &gt; Trail Dash Detector &gt; Mesh you can pick Meshtastic as the position source (your phone's position is then never passed on) and turn off alerts to the mesh; unplugging the Meshtastic radio stops all of it. Messages you receive are kept on your phone only.</li>
<li><b>Anything you transmit by radio</b> can be heard by anyone on that frequency.</li></ul>
<h2 id="devices">Devices you connect, and Google Maps turns</h2>
<p>Trail Dash talks directly to gear you pair or plug in: an OBD2 adapter, radios, the optional Detector, Victron devices, Starlink, dash cams, switch panels, and fridge, propane, and tire sensors. That happens over Bluetooth, Wi-Fi, or USB, between your phone and the device, and the readings stay on your phone.</p>
<p>The Detector and the Bluetooth search note nearby wireless devices, such as trackers, cameras, and drones, so they can warn you. That list stays on your phone.</p>
<p>If you allow notification access, Trail Dash reads only Google Maps' turn-by-turn notification, to show the next turn on the Dash and the trail map. It ignores every other app's notifications, and the turn text is shown live only. It is never saved or sent.</p>
<p><b>Radio reports.</b> Some radios show a Beta tag until users confirm they work. If you tap "Works on my radio" or "Report a problem", your own email app opens a message to the developer with the radio model, how it was connected, what the app said, the Trail Dash and Android versions, and your phone's model. Nothing is sent unless you press Send, and you can edit or delete anything first. Emails you send are kept only to fix problems and mark radios as tested.</p>
<h2 id="permissions">Permissions</h2>
<p>Android asks for each permission the first time a feature needs it, and you can change any of them in Android settings.</p>
<table class="stack"><thead><tr><th>Permission</th><th>Why Trail Dash asks</th></tr></thead><tbody>%(t2)s</tbody></table>
<p style="margin-top:16px">Trail Dash does not ask for "all the time" background location. It keeps working with the screen off through a visible foreground service, shown as a notification.</p>
<h2 id="contact">Children, changes and contact</h2>
<p>Trail Dash is not directed at children under 13 and does not knowingly collect anything from them.</p>
<p>If this policy changes, the new version will be posted at this address with a new effective date, and big changes will be noted in the app's release notes.</p>
<p>Trail Dash and the Trail Dash Detector are made by Rockcat Labs (rockcatlabs.com; code on GitHub: <a href="%(g)s">RatsJelly/trail-dash</a>). Questions or requests: <a href="mailto:%(e)s">%(e)s</a>. The developer holds nothing about you except emails you chose to send; ask and they will be deleted. Uninstalling the app removes everything it stored on your phone.</p>
<p class="small muted">This website itself sets no cookies and runs no analytics. The support form sends what you type to %(e)s through Web3Forms, a form service, only when you press Send. Its font (Inter) loads from Google Fonts.</p>
</div></section>""" % {'e': EMAIL, 'g': GITHUB, 't1': t1, 't2': t2}

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" rx="44" fill="#141110"/>'
           '<g transform="translate(100 106) scale(.8) translate(-100 -103)" fill="none" stroke="%s" stroke-width="14" '
           'stroke-linecap="round" stroke-linejoin="round">%s</g></svg>') % (TAN, MARK_PATHS)

NOT_FOUND = """<section class="band" style="min-height:50vh"><div class="wrap"><h1>Off the map</h1>
<p class="lead">That page isn't here. Try the <a href="index.html">home page</a> or <a href="support.html">support</a>.</p></div></section>"""

def build():
    out = {
        "index.html": shell("index.html", "Rockcat Labs", "Rockcat Labs makes Trail Dash, a vehicle dashboard for daily driving, off-roading, and camping, and the Trail Dash Detector.", home),
        "trail-dash.html": shell("trail-dash.html", "Trail Dash · Rockcat Labs", TAGLINE, trail),
        "detector.html": shell("detector.html", "Trail Dash Detector · Rockcat Labs", "An ESP32 board that warns Trail Dash about trackers, drones, hidden cameras and more.", detector),
        "radios.html": shell("radios.html", "Radios · Trail Dash", "Ham radios confirmed to work with Trail Dash, and how to report yours.", radios, radios_js),
        "support.html": shell("support.html", "Support · Rockcat Labs", "Help and contact for Trail Dash and the Trail Dash Detector.", support, support_js),
        "privacy.html": shell("privacy.html", "Privacy Policy · Trail Dash", "The Trail Dash privacy policy.", policy()),
        "404.html": shell("404.html", "Not found · Rockcat Labs", "Page not found.", NOT_FOUND, base='<base href="/">'),
        "favicon.svg": FAVICON,
        ".nojekyll": "",
    }
    if USE_DOMAIN:
        out["CNAME"] = "rockcatlabs.com\n"
    for name, text in out.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print("built site v%s: %d files" % (SITE_VERSION, len(out)))

if __name__ == "__main__":
    build()
