"""Validate actual downloaded synthetic combined visit-plan text."""
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "janataos-kirtipur-visit-plan.txt"
text = path.read_text(encoding="utf-8")
for expected in (
    "Kirtipur visit planner",
    "Not an appointment or application.",
    "Selected ward: 4",
    "Birth registration",
    "[x] Parent and informant ID copies",
    "Property tax payment preparation",
    "Historical source (2076–2079 BS)",
    "current applicability unconfirmed",
):
    assert expected in text, f"Missing expected visit-plan evidence: {expected}"
assert text.count("https://") >= 3, "Missing official sources"
assert "[ ] " in text, "Unchecked preparation items missing"
print("PASS: Actual combined visit plan UTF-8, scope, ward, sources and checklist marks")
