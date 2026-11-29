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

    day = lambda d: d.strftime("%B ") + str(d.day)
    bday = datetime.date.fromisoformat(busiest)
    story = [
        "Trail Dash began on %s as a one-page design: OBD2 engine gauges, pitch and roll, Victron power, "
        "and alerts you can read at a glance. By midnight it had its first code, a trail map in Android Auto, "
        "a Glovebox document scanner, and version 1.0: %d versions on its first day."
        % (day(d0), days[first[1]]),

        "In %d days it reached %s versions, about %d a day: %d new features, %d design refinements, and %d fixes, "
        "plus releases and the build work that keeps everything compiling. The busiest day, %s, brought %d "
        "versions, radio programming, and the jump from version 1.5 to 1.8."
        % (span, "{:,}".format(n), round(n / span), types["Feature"], types["Design"], types["Fix"], day(bday), bcount),

        "The app grew in layers. The Glovebox came first, with documents, safety recalls, and an accident "
        "checklist. Radios followed: programming for more than 560 models, APRS, Winlink email, a live-waterfall "
        "scanner, satellites, and convoy tracking. The phone itself became the gauge, so there is nothing extra "
        "to mount. On November 23 the app became Trail Dash, and version 2 followed the same day. The last week "
        "added the Trail Dash Detector, Meshtastic messaging, home-screen widgets, and our own document scanner, "
        "so nothing leaves the phone.",

        "Every version is logged, built, and checked before the next one begins, and each build gets an "
        "independent code review; more than 500 review notes have been answered so far. Many changes came "
        "straight from the road: a screenshot from the trail, a radio that wouldn't answer, a label too small "
        "to read. Some ideas were built, tried, and removed because they didn't earn their place.",

        "Trail Dash is now at %s and getting ready for Google Play." % last[0],
    ]

    body = """
<section class="band"><div class="wrap">
<div class="eyebrow">About</div><h1>The story so far</h1>
<p class="lead">If you want it, build it.</p>
<div class="vstats">
<div><b>%s</b><span>versions</span></div>
<div><b>%d</b><span>days, %s to %s</span></div>
<div><b>%d</b><span>new features</span></div>
<div><b>%d</b><span>design refinements</span></div>
<div><b>%d</b><span>fixes</span></div>
</div>
</div></section>
<section class="band paper"><div class="wrap"><div class="story">
%s
</div></div></section>
""" % ("{:,}".format(n), span, nice_date(first[1]), nice_date(last[1]), types["Feature"], types["Design"], types["Fix"],
       "\n".join("<p>%s</p>" % html.escape(p) for p in story))

    js = ""
    return body, CSS, js, n
