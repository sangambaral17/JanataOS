"""Validate actual downloaded review draft, not just DOM payload."""
import json,sys
from pathlib import Path
from collections import Counter
p=json.loads((Path(sys.argv[1])/"janataos-kirtipur-review-draft.json").read_text(encoding="utf-8"))
assert set(p)=={"schema","scope","official_approval","current_verification_changed","records"}
assert p["schema"]=="janataos.kirtipur.review-draft.v1" and p["scope"]=="catalogue-review-only"
assert p["official_approval"] is False and p["current_verification_changed"] is False
rows=p["records"]
assert len(rows)==len({r["id"] for r in rows})==63
assert Counter(r["kind"] for r in rows)=={"guide":41,"pending":3,"publication":7,"rate":12}
for r in rows:
    assert set(r)=={"id","kind","source","decision","current_verified"}
    assert r["current_verified"] is False and r["source"].startswith("https://")
    assert r["decision"]==("matches_source" if r["id"]=="kt-birth" else "unreviewed")
print("PASS: Actual municipal review download, complete enum-only draft, no approval or verification mutation")
