"""Validate actual citizen worksheet download, synthetic public data only."""
import sys
from pathlib import Path
text=(Path(sys.argv[1])/"janataos-application-preparation.txt").read_text(encoding="utf-8")
assert "Not an official form or application" in text
assert "Birth registration" in text and "Hospital birth report" in text
assert "Current official form name/version: __________________" in text
assert "Fee confirmed by the office: __________________" in text
assert "https://donidcr.gov.np/" in text and "Enter personal details only in the authorized official form." in text
assert text.count("[ ] ")>=6
print("PASS: Actual blank source-linked application worksheet")
