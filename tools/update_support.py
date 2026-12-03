"""Update tools/support.json (the About page's "support tickets resolved" counter) from the Support Log.

Usage: python3 tools/update_support.py <support-log.json>
  <support-log.json> is the Sheets values for 'Support Log'!A1:M (header row first), either the raw
  get_values result ({"values": [...]}) or just the list of rows.
A ticket counts as resolved when its Status column is "Completed" and its Action column is not
"None" (so empty test emails and "nothing to do" rows are left out). Only the count is stored:
no names, addresses or message text leave the sheet. Prints the old and new count.
"""
import json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SJ = os.path.join(HERE, "support.json")

def count(rows):
    head = [h.strip().lower() for h in rows[0]]
    si, ai = head.index("status"), head.index("action")
    n = 0
    for r in rows[1:]:
        r = r + [""] * (len(head) - len(r))
        if r[si].strip().lower() == "completed" and r[ai].strip().lower() not in ("", "none"):
            n += 1
    return n

def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    rows = data.get("values", data) if isinstance(data, dict) else data
    old = json.load(open(SJ, encoding="utf-8")).get("resolved", 0) if os.path.exists(SJ) else 0
    new = count(rows)
    if new != old:
        json.dump({"resolved": new, "updated": datetime.date.today().isoformat()},
                  open(SJ, "w", encoding="utf-8"), indent=1)
    print("support tickets resolved: %d -> %d" % (old, new))

if __name__ == "__main__":
    main()
