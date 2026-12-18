"""One explicit live integration smoke; no output event data, no retained artifacts."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"monitoring"))
import usgs_candidate as u

try:
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        raw = u.fetch()
        now = u.utc_ms()
        snapshot = u.retain(directory, raw, now)
        assert snapshot["publication_allowed"] is False
        assert u.current_status(directory, now) == "private_candidate"
        assert (directory / (snapshot["raw_sha256"] + ".geojson")).is_file()
        assert u.current_status(directory, snapshot["expires_ms"]) == "expired"
    print("PASS: Actual provider response validated privately; expiry and non-publication enforced; temporary files removed")
except (OSError, ValueError, KeyError, TypeError, AssertionError, RecursionError, OverflowError) as exc:
    # Only predefined error class, never response or event payload.
    print("BLOCKED: Actual provider smoke did not qualify (" + type(exc).__name__ + ")")
    sys.exit(1)
