"""Test that a package cannot pass with missing, unequal or malformed digests."""
import hashlib
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from release_manifest import verify_digests

raw=b"synthetic release fixture"
digest=hashlib.sha256(raw).hexdigest()
assert verify_digests(raw,[digest]*3)==digest
for candidate,expected in [(raw,[digest]*2),(raw,[digest,digest,""]),(raw,[digest,digest,"0"*64]),(raw+b"x",[digest]*3),(raw,[digest.upper()]*3)]:
    try:
        verify_digests(candidate,expected)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid release accepted")
print("PASS: Release digest verifier accepts identical bytes and rejects five invalid configurations")
