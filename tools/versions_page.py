"""Version history page for rockcatlabs.com (Trail Dash for Android).

Data: tools/versions.json, a list of [version, date, type, summary], oldest first.
The page shows totals and the story; the per-version rows stay in the JSON for the counts.
Rewritten in plain language from the internal Version Log (Android app rows only).
"""
import json, os, html, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    with open(os.path.join(HERE, "versions.json"), encoding="utf-8") as f:
        return json.load(f)

def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return dt.strftime("%b ") + str(dt.day)

CSS = """
.vstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:12px;margin:28px 0 8px}
.vstats div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.vstats b{display:block;font-size:clamp(24px,3vw,30px);font-weight:650;letter-spacing:-.01em;color:var(--ink)}
.vstats span{font-size:14px;color:var(--muted)}
.story{max-width:68ch}.story p{font-size:17px;color:#3A332D;margin:0 0 18px}
"""

def page():
    rows = load()
    n = len(rows)
    types = collections.Counter(r[2] for r in rows)
    days = collections.Counter(r[1] for r in rows)
    first, last = rows[0], rows[-1]
    d0 = datetime.date.fromisoformat(first[1]); d1 = datetime.date.fromisoformat(last[1])
    span = (d1 - d0).days + 1
    busiest, bcount = max(days.items(), key=lambda kv: kv[1])
    build_fixes = sum(1 for r in rows if r[3].startswith("Build fix"))
    housekeeping = types["Build"] - build_fixes
    small = types["Wording"] + types["Improvement"] + types["Removal"]

    story = [
        "Trail Dash started on %s as a one-page design: engine gauges from an OBD2 adapter, pitch and roll, "
        "Victron power readings, and alerts you could read at a glance. By the end of that first day it had its "
        "first code, a trail map in Android Auto, a document scanner for the Glovebox, and version 1.0. Twenty-five "
        "versions shipped before midnight, and the pace never really let up." % (d0.strftime("%B ") + str(d0.day)),

        "In the %d days from %s to %s, Trail Dash for Android went through %s versions, about %d a day. "
        "Of those, %d added something new, %d refined how the app looks and feels, and %d fixed a problem. "
        "The rest were releases, wording, and the unglamorous work of keeping every build compiling. The busiest "
        "day was %s, with %d versions: radio programming arrived, and the app went from version 1.5 "
        "to 1.8 in a single day."
        % (span, d0.strftime("%B ") + str(d0.day), d1.strftime("%B ") + str(d1.day), "{:,}".format(n), round(n / span),
           types["Feature"], types["Design"], types["Fix"],
           datetime.date.fromisoformat(busiest).strftime("%B ") + str(datetime.date.fromisoformat(busiest).day), bcount),

        "The app grew in layers. The Glovebox came first, with documents, safety recalls, and an accident "
        "checklist. Then came radios: programming for more than 560 models over USB and Bluetooth, followed by "
        "APRS, Winlink email, a scanner with a live waterfall, satellites, and convoy tracking. Along the way "
        "the phone itself became the gauge, so there's no extra screen to mount. On November 23 the app took "
        "the name Trail Dash, and version 2 followed the same day. The last week brought the Trail Dash "
        "Detector, Meshtastic messaging, home-screen widgets, and our own document scanner, so nothing leaves "
        "the phone.",

        "Every one of those versions is logged, built, and checked before the next one starts. Each build "
        "goes through an independent code review, and more than 500 review notes have been answered so far. "
        "Many changes came straight from the road: a screenshot taken on a trail, a radio that wouldn't "
        "answer, a label too small to read at a glance. Some ideas were built, tried, and taken out again "
        "because they didn't earn their place. That's part of the work too.",

        "Trail Dash is now at %s and getting ready for Google Play, and the count keeps growing as testing "
        "continues." % last[0],
    ]

    body = """
<section class="band"><div class="wrap">
<div class="eyebrow">Trail Dash for Android</div><h1>Version history</h1>
<p class="lead">How Trail Dash for Android got here, from the first design to today.</p>
<div class="vstats">
<div><b>%s</b><span>versions</span></div>
<div><b>%d</b><span>days, %s to %s</span></div>
<div><b>%d</b><span>new features</span></div>
<div><b>%d</b><span>design refinements</span></div>
<div><b>%d</b><span>fixes</span></div>
</div>
</div></section>
<section class="band paper"><div class="wrap"><div class="story">
<h2>The story so far</h2>
%s
</div></div></section>
""" % ("{:,}".format(n), span, nice_date(first[1]), nice_date(last[1]), types["Feature"], types["Design"], types["Fix"],
       "\n".join("<p>%s</p>" % html.escape(p) for p in story))

    js = ""
    return body, CSS, js, n
