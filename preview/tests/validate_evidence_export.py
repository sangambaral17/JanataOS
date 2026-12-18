"""Verify exported local public evidence, not a government-certified dataset."""
import json
import sys
from collections import Counter
from pathlib import Path
data = json.loads((Path(sys.argv[1]) / "janataos-kirtipur-evidence.json").read_text(encoding="utf-8"))
assert data["schema"] == "janataos.kirtipur.evidence.v1"
assert data["locality"] == "np-kirtipur" and data["inventory_complete"] is False
rows = data["records"]
assert Counter(r["kind"] for r in rows) == {"guide": 41, "pending": 3, "publication": 7, "rate": 12}
assert all(r["current_verified"] is False and r["url"].startswith("https://") for r in rows)
assert len({r["id"] for r in rows}) == len(rows)
assert all(type(r["published_npr"]) is int and r["schedule"] == 10 and r["url"].endswith("#page=" + str(r["page"])) for r in rows if r["kind"] == "rate")
print("PASS: Actual Kirtipur evidence JSON scope, source URLs, rate references and counts")
