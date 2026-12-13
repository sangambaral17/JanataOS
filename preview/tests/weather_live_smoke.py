"""One non-commercial provider smoke; no readings or retained artifacts."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"monitoring"))
import weather_candidate as w
try:
    with TemporaryDirectory() as t:
        path=Path(t)
        raw=w.fetch()
        now=w.now_seconds()
        snapshot=w.retain(path,raw,now)
        assert snapshot["publication_allowed"] is False
        assert snapshot["kind"]=="model_estimate_not_station_observation"
        assert w.status(path,now)=="private_candidate"
        assert w.status(path,snapshot["expires_s"])=="expired"
    print("PASS: Actual weather model response validated; private snapshot removed; publication disabled")
except (OSError,ValueError,KeyError,TypeError,AssertionError,RecursionError,OverflowError) as exc:
    print("BLOCKED: Weather provider smoke failed ("+type(exc).__name__+")")
    sys.exit(1)
