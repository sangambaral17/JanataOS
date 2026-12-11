"""Exercise the actual post-upload verifier against the Pages-like CI server."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_live import verify
manifest=json.loads(Path("preview/dist/cloudflare-upload-manifest.json").read_text())
base="http://127.0.0.1:8765/preview/dist/pwa/"
verify(manifest,base=base)
# A tampered digest must be rejected.
bad=json.loads(json.dumps(manifest))
bad["assets_sha256"]["directory.css"]="0"*64
try:
    verify(bad,base=base)
except AssertionError as error:
    assert "hash mismatch" in str(error),error
else:
    raise AssertionError("Incorrect hash accepted")
print("PASS: Read-only deployment verifier accepts correct package and rejects tampered digest")
