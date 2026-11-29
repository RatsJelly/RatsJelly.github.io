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
.story p{font-size:18px;line-height:1.7;color:#3A332D;margin:0 0 20px;max-width:62ch}
.oss-h{font-size:20px;margin:32px 0 12px}.oss{margin:0;padding:0 0 0 20px;max-width:62ch}.oss li{font-size:17px;line-height:1.6;color:#3A332D;margin-bottom:10px;padding-left:4px}.oss li::marker{color:var(--accent)}
.story-grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:start}
.miles{background:#fff;border:1px solid var(--line);border-radius:16px;padding:24px 26px;position:sticky;top:96px}
.miles h2{font-size:20px;margin:0 0 16px}
.miles ol{list-style:none;margin:0;padding:0;position:relative}
.miles ol::before{content:"";position:absolute;left:5px;top:8px;bottom:8px;width:2px;background:var(--line)}
.miles li{position:relative;padding:0 0 18px 26px}.miles li:last-child{padding-bottom:0}
.miles li::before{content:"";position:absolute;left:0;top:6px;width:12px;height:12px;border-radius:50%;background:#fff;border:2px solid var(--accent)}
.miles time{display:block;font-size:13px;font-weight:600;color:var(--accent);letter-spacing:.02em}
.miles b{display:block;font-size:16px;font-weight:600;color:var(--ink)}
.miles span{font-size:14px;color:var(--muted)}
@media(max-width:860px){.story-grid{grid-template-columns:minmax(0,1fr)}.miles{position:static}}
@media(max-width:600px){.vstats{grid-template-columns:1fr 1fr}.vstats div:first-child{grid-column:1/-1}.story p{font-size:17px}}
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

        "Many changes came straight from the road: a screenshot from the trail, a radio that wouldn't answer, "
        "a label too small to read. Some ideas were built, tried, and removed because they didn't earn their place.",

    ]

    def period(start, end, title, desc):
        vs = [r for r in rows if start <= r[1] <= end]
        a, z = vs[0], vs[-1]
        when = nice_date(a[1]) if a[1] == z[1] else "%s to %s" % (nice_date(a[1]), nice_date(z[1]).split(" ")[-1] if a[1][:7] == z[1][:7] else nice_date(z[1]))
        return '<li><time datetime="%s">%s · %s to %s</time><b>%s</b><span>%s</span></li>' % (
            a[1], when, html.escape(a[0]), html.escape(z[0]), html.escape(title), html.escape(desc))
    miles_html = "".join([
        period("2026-11-14", "2026-11-14", "The first day",
               "First design, first code, an Android Auto trail map, the Glovebox scanner, and version 1.0"),
        period("2026-11-15", "2026-11-16", "The Glovebox",
               "Documents, safety recalls, an accident checklist, roadside help, and groundwork for iPhone"),
        period("2026-11-17", "2026-11-20", "Radios",
               "Radio programming, APRS, and Winlink email; the phone becomes the gauge"),
        period("2026-11-21", "2026-11-25", "Trail Dash, version 2",
               "A new name, a live-waterfall radio scanner, satellites, convoy tracking, and the first Detector firmware"),
        period("2026-11-26", last[1], "Detector and release prep",
               "Trail map layers, Meshtastic messaging, our own document scanner, and getting ready for Google Play"),
    ])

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
<section class="band paper"><div class="wrap story-grid"><div class="story">
%s
<h3 class="oss-h">Open source</h3>
<ul class="oss">
<li>Trail Dash is built on open-source projects, including CHIRP for radio programming, SquachWatch-CYD for the Detector firmware, OBDb for vehicle data, and MapLibre for maps.</li>
<li>Following suit, Trail Dash is open source under the GNU GPL 3, and its source code will be available on <a href="https://github.com/RatsJelly/trail-dash">GitHub</a>.</li>
<li>Every version is logged, built, and checked, then gets an independent code review before the next one begins.</li>
</ul>
</div>
<aside class="miles" aria-label="Milestones"><h2>Milestones</h2><ol>%s</ol></aside>
</div></section>
""" % ("{:,}".format(n), span, nice_date(first[1]), nice_date(last[1]), types["Feature"], types["Design"], types["Fix"],
       "\n".join("<p>%s</p>" % html.escape(p) for p in story), miles_html)

    js = ""
    return body, CSS, js, n
