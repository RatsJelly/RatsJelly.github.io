"""Version history page for rockcatlabs.com (Trail Dash for Android).

Data: tools/versions.json, a list of [version, date, type, summary], oldest first.
The page shows totals and the story; the per-version rows stay in the JSON for the counts.
The About text (heading, tagline, paragraphs, milestones) lives in tools/about.txt.
Rewritten in plain language from the internal Version Log (Android app rows only).
"""
import json, os, re, html, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    with open(os.path.join(HERE, "versions.json"), encoding="utf-8") as f:
        return json.load(f)

def about():
    """Read tools/about.txt into {section key: text}; keys like 'paragraph 1', 'milestones'."""
    out, key, buf = {}, None, []
    for line in open(os.path.join(HERE, "about.txt"), encoding="utf-8").read().splitlines():
        if line.startswith("== "):
            if key: out[key] = "\n".join(buf).strip()
            key = re.sub(r"\s*\(.*\)\s*$", "", line[3:]).strip().lower(); buf = []
        elif key and not line.startswith("#"):
            buf.append(line)
    if key: out[key] = "\n".join(buf).strip()
    for k in list(out):
        if k != "milestones": out[k] = " ".join(out[k].split())
    return out

def support_resolved():
    """Support tickets resolved (tools/support.json, written by tools/update_support.py); None if missing."""
    try:
        with open(os.path.join(HERE, "support.json"), encoding="utf-8") as f:
            return int(json.load(f)["resolved"])
    except (OSError, ValueError, KeyError):
        return None

def nice_date(d):
    dt = datetime.date.fromisoformat(d)
    return dt.strftime("%b ") + str(dt.day)

CSS = """
.vstats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:12px;margin:28px 0 8px}
.vstats div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.vstats b{display:block;font-size:clamp(24px,3vw,30px);font-weight:650;letter-spacing:-.01em;color:var(--ink)}
.vstats span{font-size:14px;color:var(--muted)}
.story p{font-size:18px;line-height:1.7;color:#3A332D;margin:0 0 20px;max-width:62ch}
.story-grid{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:start}
.miles{background:#fff;border:1px solid var(--line);border-radius:16px;padding:24px 26px;position:sticky;top:96px}
.miles h2{font-size:20px;margin:0 0 16px}
.miles ol{list-style:none;margin:0;padding:0;position:relative}
.miles ol::before{content:"";position:absolute;left:5px;top:8px;bottom:8px;width:2px;background:var(--line)}
.miles li{position:relative;padding:0 0 18px 26px}.miles li:last-child{padding-bottom:0}
.miles li::before{content:"";position:absolute;left:0;top:6px;width:12px;height:12px;border-radius:50%;background:#fff;border:2px solid var(--accent)}
.miles .when{display:block;font-size:13px;font-weight:600;color:var(--accent);letter-spacing:.02em}
.miles b{display:block;font-size:16px;font-weight:600;color:var(--ink)}
.miles span{font-size:14px;color:var(--muted)}
@media(max-width:860px){.story-grid{grid-template-columns:minmax(0,1fr)}.miles{position:static}}
@media(max-width:600px){.vstats{grid-template-columns:1fr 1fr}.vstats div:nth-child(odd):last-child{grid-column:1/-1}.story p{font-size:17px}}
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
    fill = {"versions": "{:,}".format(n), "days": span, "per_day": round(n / span),
            "features": types["Feature"], "design": types["Design"], "fixes": types["Fix"],
            "first_date": day(d0), "latest_date": day(d1), "first_day": days[first[1]],
            "latest": last[0], "busiest_date": day(bday), "busiest_count": bcount}
    st = support_resolved() or 0
    fill.update(support_tickets="{:,} support ticket{}".format(st, "" if st == 1 else "s"), support_verb="has" if st == 1 else "have")
    sec = about()
    def render(text):
        out = html.escape(text.format(**fill))
        return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)
    paras = [render(sec[k]) for k in sorted(sec) if k.startswith("paragraph")]

    def period(start, end, title, desc):
        end = last[1] if end == "latest" else end
        vs = [r for r in rows if start <= r[1] <= end]
        if not vs:
            return ""
        da = (datetime.date.fromisoformat(vs[0][1]) - d0).days + 1
        dz = (datetime.date.fromisoformat(vs[-1][1]) - d0).days + 1
        when = "Day %d" % da if da == dz else "Days %d to %d" % (da, dz)
        return '<li><b>%s</b><span>%s</span></li>' % (html.escape(title), html.escape(desc))
    miles_html = "".join(period(*[x.strip() for x in line.split("|", 3)])
                         for line in sec["milestones"].splitlines() if line.count("|") >= 3)

    body = """
<section class="band"><div class="wrap">
<div class="eyebrow">About</div><h1>%s</h1>
<p class="lead">%s</p>
<div class="vstats">
<div><b>%s</b><span>versions</span></div>
<div><b>%d</b><span>new features</span></div>
<div><b>%d</b><span>design refinements</span></div>
<div><b>%d</b><span>fixes</span></div>%s
</div>
</div></section>
<section class="band paper"><div class="wrap story-grid"><div class="story">
%s
</div>
<aside class="miles" aria-label="Milestones"><h2>Milestones</h2><ol>%s</ol></aside>
</div></section>
""" % (html.escape(sec["heading"]), html.escape(sec["tagline"]), "{:,}".format(n), types["Feature"], types["Design"], types["Fix"],
       "" if support_resolved() is None else '\n<div><b>%d</b><span>support tickets resolved</span></div>' % support_resolved(),
       "\n".join("<p>%s</p>" % p for p in paras), miles_html)

    js = ""
    return body, CSS, js, n
