"""Version history page for rockcatlabs.com (Trail Dash for Android).

Data: tools/versions.json, a list of [version, date, type, summary], oldest first.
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
.vtools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:28px 0 12px}
.vtools input{font:16px Inter,system-ui,sans-serif;padding:10px 14px;border:1px solid #CFC6B8;border-radius:10px;min-height:44px;flex:1 1 240px;max-width:360px;background:#fff;color:var(--ink)}
.vtools input:focus-visible,.vchip:focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.vchip{font:600 14px Inter,system-ui,sans-serif;padding:8px 14px;min-height:40px;border-radius:99px;border:1px solid var(--line);background:#fff;color:var(--muted);cursor:pointer}
.vchip[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.vcount{font-size:14px;color:var(--muted);margin-left:auto}
.sheet{max-height:min(68vh,720px);overflow:auto;border:1px solid var(--line);border-radius:12px;background:#fff}
.sheet table{font-size:15px}
.sheet thead th{position:sticky;top:0;z-index:1;background:#F4F0EA;color:var(--ink);border-bottom:1px solid #DCD3C6;padding:10px 14px}
.sheet td{padding:9px 14px;border-bottom:1px solid #EEE8DF}
.sheet tbody tr:nth-child(even){background:#FBF9F6}
.sheet tbody tr:hover{background:#F6EFE3}
.sheet td.v{font:600 14px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:nowrap}
.sheet td.d{white-space:nowrap;color:var(--muted)}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:2px 9px;border-radius:99px;white-space:nowrap}
.t-Feature{background:#E7F0E4;color:#2F5B2A}.t-Design{background:#EAE6F3;color:#4A3D78}.t-Fix{background:#F7E3DD;color:#8A3420}
.t-Release{background:#F3E6CF;color:#6B4A12}.t-Build{background:#ECE9E4;color:#5E574E}.t-Wording,.t-Improvement,.t-Removal{background:#E3EDF3;color:#2D5470}
.story{max-width:68ch}.story p{font-size:17px;color:#3A332D;margin:0 0 18px}
@media(max-width:600px){.sheet table{font-size:14px}.sheet td,.sheet thead th{padding:8px 10px}.sheet td.d,.sheet th.d{display:none}.vcount{margin-left:0;width:100%}}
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

    body_rows = "\n".join(
        '<tr data-t="%s"><td class="v">%s</td><td class="d">%s</td><td><span class="tag t-%s">%s</span></td><td>%s</td></tr>'
        % (r[2], html.escape(r[0]), nice_date(r[1]), r[2], r[2], html.escape(r[3]))
        for r in reversed(rows))
    chips = "".join('<button type="button" class="vchip" data-f="%s" aria-pressed="%s">%s</button>' % (t, "true" if t == "All" else "false", lbl)
                    for t, lbl in [("All", "All"), ("Feature", "Features"), ("Design", "Design"), ("Fix", "Fixes"), ("Release", "Releases")])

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

        "Trail Dash is now at %s and getting ready for Google Play. The table above is the full record, newest "
        "first, and it will keep growing as testing continues." % last[0],
    ]

    body = """
<section class="band"><div class="wrap">
<div class="eyebrow">Trail Dash for Android</div><h1>Version history</h1>
<p class="lead">Every Trail Dash version, newest first, from the first design to today.</p>
<div class="vstats">
<div><b>%s</b><span>versions</span></div>
<div><b>%d</b><span>days, %s to %s</span></div>
<div><b>%d</b><span>new features</span></div>
<div><b>%d</b><span>design refinements</span></div>
<div><b>%d</b><span>fixes</span></div>
</div>
<div class="vtools" role="search"><input id="vq" type="search" placeholder="Search versions" aria-label="Search versions">%s<span class="vcount" id="vn" aria-live="polite">%s versions</span></div>
<div class="sheet"><table><thead><tr><th>Version</th><th class="d">Date</th><th>Type</th><th>What changed</th></tr></thead>
<tbody id="vrows">
%s
</tbody></table></div>
</div></section>
<section class="band paper"><div class="wrap"><div class="story">
<h2>The story so far</h2>
%s
</div></div></section>
""" % ("{:,}".format(n), span, nice_date(first[1]), nice_date(last[1]), types["Feature"], types["Design"], types["Fix"],
       chips, "{:,}".format(n), body_rows, "\n".join("<p>%s</p>" % html.escape(p) for p in story))

    js = """
const q=document.getElementById('vq'),rows=[...document.querySelectorAll('#vrows tr')],n=document.getElementById('vn'),chips=[...document.querySelectorAll('.vchip')];
let f='All';
const run=()=>{const s=q.value.trim().toLowerCase();let c=0;
 for(const r of rows){const ok=(f==='All'||r.dataset.t===f)&&(!s||r.textContent.toLowerCase().includes(s));r.hidden=!ok;if(ok)c++}
 n.textContent=c.toLocaleString()+(c===1?' version':' versions')};
q.addEventListener('input',run);
for(const b of chips)b.addEventListener('click',()=>{f=b.dataset.f;for(const x of chips)x.setAttribute('aria-pressed',x===b);run()});
"""
    return body, CSS, js, n
