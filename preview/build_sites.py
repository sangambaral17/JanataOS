#!/usr/bin/env python3
"""Build a single-file JanataOS Sites candidate without network or dependencies."""
from pathlib import Path
import base64
import hashlib

ROOT = Path(__file__).resolve().parent
FONTS = [
    ("InterVariable.woff2", "font/woff2", "5a8d3e72ad7ffb62af3b146e1b1f54ab5813a212", "Inter-OFL.txt", "9b2ca37b3ffc77391d8b2ebef4a974ef32bf46ea"),
    ("NotoSansDevanagari.ttf", "font/ttf", "163f04bddc5a96fc523e4080466cac5c588f6594", "NotoSansDevanagari-OFL.txt", "cd2cc5c94b4151933eba6ee508e3975274d6fa07"),
]

def git_blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def checked(path, expected):
    raw = path.read_bytes()
    if git_blob_sha(raw) != expected:
        raise ValueError(f"Unexpected upstream blob: {path.name}")
    return raw

def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    notices = []
    for name, mime, sha, license_name, license_sha in FONTS:
        raw = checked(ROOT / "fonts" / name, sha)
        notice = checked(ROOT / "fonts" / license_name, license_sha).decode("utf-8")
        token = 'url("fonts/' + name + '")'
        if html.count(token) != 1:
            raise ValueError(f"Expected exactly one font reference: {name}")
        html = html.replace(token, 'url("data:' + mime + ';base64,' + base64.b64encode(raw).decode("ascii") + '")')
        if "-->" in notice:
            raise ValueError("License comment terminator")
        notices.append(name + "\n" + notice)
        print(f"{name}: {len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}")
    html = html.replace("</head>", "<!-- Embedded font license notices\n" + "\n\n".join(notices) + "\n-->\n</head>", 1)
    if 'url("fonts/' in html or 'data:font/woff2;base64,' not in html or 'data:font/ttf;base64,' not in html:
        raise ValueError("Standalone font packaging incomplete")
    dest = ROOT / "dist" / "index.html"
    dest.parent.mkdir(exist_ok=True)
    raw = html.encode("utf-8")
    dest.write_bytes(raw)
    print(f"{dest.relative_to(ROOT)}: {len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}")

if __name__ == "__main__":
    main()
