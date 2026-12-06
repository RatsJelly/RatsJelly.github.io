"""Add new Trail Dash Android versions to tools/versions.json from the Version Log.

Usage: python3 tools/update_versions.py <version-log.json>
  <version-log.json> is the Sheets values for 'Version Log'!A6:F (header row first):
  either the raw get_values result ({"values": [...]}) or just the list of rows.
Versions are alpha ("v2.6.24a", everything before Dec 3 2026), beta ("v0.0.1b" on), then app letter versions
("A0.01" on, from Dec 6 2026, newest stage; written without "v") (no letter is read as alpha until releases exist);
stage counts first, so beta rows are newer than every alpha row. Only rows newer than the last version
already in versions.json are added; iPhone-only,
detector-only and BACKUP rows are skipped. Prints how many were added (0 = nothing to do).
The page only shows counts, so each new row gets its log Type mapped to the page's types
and a short summary from the log's first clause.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VJ = os.path.join(HERE, "versions.json")

def vkey(v):
    """Stage first, then the numbers (owner, 2026-12-03): alpha ("...a", every version before Dec 3 2026)
    < beta ("...b", from 0.0.1b) < release (no letter). So 0.0.1b is newer than 2.6.24a."""
    v = v.strip()
    # No letter counts as alpha too: the old log rows may not carry the "a" yet. Add a release stage
    # (no letter, after beta) here when the first release ships.
    # Letter versions (A0.01, owner Dec 6 2026) are newer than every beta; the letter itself is not counted.
    if re.match(r"^v?[A-Z]\d", v):
        return (2,) + tuple(int(x) for x in re.findall(r"\d+", v))
    stage = {"b": 1}.get(v[-1:], 0)
    return (stage,) + tuple(int(x) for x in re.findall(r"\d+", v))

def typ(t, summary):
    t = re.sub(r"\s*\(.*?\)", "", t or "").strip()
    s = summary or ""
    if re.search(r"build fix", s, re.I) or t.lower().startswith("build"):
        return "Build"
    if re.match(r"^version number only", s, re.I):
        return "Build"
    if t in ("UI", "UX", "UI / Text", "UI / Fix", "Branding"):
        return "Design"
    if t in ("Text", "Copy"):
        return "Wording"
    if t == "Removal":
        return "Removal"
    if t == "Release":
        return "Release"
    if "fix" in t.lower():
        return "Fix"
    if "feature" in t.lower() or t in ("Spec", "Code"):
        return "Feature"
    return "Improvement"

def short(s):
    s = re.sub(r"^\s*ANDROID ZIP[^.]*\.\s*", "", s or "")
    s = re.sub(r"\b(Gemini|Claude)\b[^:;.]*[:;]?\s*", "", s)
    s = re.sub(r"\(?owner[^)]*\)?:?\s*", "", s, flags=re.I)
    s = re.split(r"(?<=[a-z0-9)])\.\s|;\s", s.strip())[0].strip(" .:")
    return (s[:120].rsplit(" ", 1)[0] + "…") if len(s) > 120 else s

def main(path):
    raw = json.load(open(path))
    rows = raw["values"] if isinstance(raw, dict) else raw
    hdr = [h.strip().lower() for h in rows[0]]
    if hdr[:2] != ["version", "date"]:
        sys.exit("unexpected header: %r" % rows[0])
    have = json.load(open(VJ, encoding="utf-8"))
    last = vkey(have[-1][0])
    known = {r[0] for r in have}
    added = 0
    for r in rows[1:]:
        r = (r + [""] * 6)[:6]
        v, d, _, t, summ, comp = [x.strip() if isinstance(x, str) else str(x) for x in r]
        if re.match(r"^v?A\d+\.\d+$", v):
            v = v.lstrip("v")   # app letter version (A0.01), with or without a leading "v"
        elif re.match(r"^v[\d.]+$", v):
            v += "a"   # alpha written the new way (rows from before Dec 3 2026 may lack the "a")
        if not re.match(r"^(v\d|A\d)", v) or v in known or not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            continue
        if comp in ("iPhone app", "Detector firmware"):
            continue
        if vkey(v) <= last:
            continue
        ty = typ(t, summ)
        if re.match(r"^v\d+\.\d+(\.0)?[ab]?$", v) and re.search(r"\bversion\b", summ, re.I):
            ty = "Release"
        have.append([v, d, ty, short(summ)])
        known.add(v)
        added += 1
    have.sort(key=lambda x: vkey(x[0]))
    if added:
        with open(VJ, "w", encoding="utf-8") as f:
            json.dump(have, f, ensure_ascii=False, indent=0)
    print(added)

if __name__ == "__main__":
    main(sys.argv[1])
