#!/usr/bin/env python3
"""Build a single-file JanataOS Sites candidate without network or dependencies."""
from pathlib import Path
import base64
import hashlib
import argparse
from io import BytesIO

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

def optimize_noto(raw):
    """Lossless web-font container conversion; preserve all glyphs and layout."""
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.woff2 import decompress
    font = TTFont(BytesIO(raw), recalcTimestamp=False)
    before = dict(font.getBestCmap())
    order = font.getGlyphOrder()
    tables = set(font.keys())
    font.flavor = "woff2"
    out = BytesIO()
    font.save(out, reorderTables=False)
    encoded = out.getvalue()
    decoded = BytesIO()
    decompress(BytesIO(encoded), decoded)
    decoded.seek(0)
    restored = TTFont(decoded, recalcTimestamp=False)
    if (restored.getBestCmap() != before or restored.getGlyphOrder() != order
            or set(restored.keys()) != tables):
        raise ValueError("WOFF2 conversion changed cmap, glyph order or table inventory")
    # Confirm metrics and shaping/variation tables survive the format conversion.
    for tag in ("GSUB", "GPOS", "GDEF", "fvar", "avar", "gvar", "HVAR", "hmtx", "name"):
        if tag in tables:
            if restored.getTableData(tag) != font.getTableData(tag):
                raise ValueError("WOFF2 conversion changed " + tag)
    if len(encoded) >= len(raw):
        raise ValueError("WOFF2 conversion did not reduce payload")
    print(f"Noto full-glyph WOFF2: {len(encoded)} bytes; {len(before)} mapped characters; {len(order)} glyphs; SHA256 {hashlib.sha256(encoded).hexdigest()}")
    return encoded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--optimized", action="store_true", help="Losslessly encode Noto as WOFF2; requires pinned build-only dependencies")
    args = parser.parse_args()
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    notices = []
    for name, mime, sha, license_name, license_sha in FONTS:
        raw = checked(ROOT / "fonts" / name, sha)
        notice = checked(ROOT / "fonts" / license_name, license_sha).decode("utf-8")
        token = 'url("fonts/' + name + '")'
        if html.count(token) != 1:
            raise ValueError(f"Expected exactly one font reference: {name}")
        if args.optimized and name == "NotoSansDevanagari.ttf":
            raw = optimize_noto(raw)
            mime = "font/woff2"
            html = html.replace(token + ' format("truetype")', token + ' format("woff2")')
        html = html.replace(token, 'url("data:' + mime + ';base64,' + base64.b64encode(raw).decode("ascii") + '")')
        if "-->" in notice:
            raise ValueError("License comment terminator")
        notices.append(name + "\n" + notice)
        print(f"{name}: {len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}")
    html = html.replace("</head>", "<!-- Embedded font license notices\n" + "\n\n".join(notices) + "\n-->\n</head>", 1)
    if 'url("fonts/' in html or html.count('data:font/woff2;base64,') != (2 if args.optimized else 1) or (not args.optimized and 'data:font/ttf;base64,' not in html):
        raise ValueError("Standalone font packaging incomplete")
    dest = ROOT / "dist" / "index.html"
    dest.parent.mkdir(exist_ok=True)
    raw = html.encode("utf-8")
    if args.optimized and len(raw) > 1100000:
        raise ValueError("Optimized standalone HTML exceeds 1.1 MB budget")
    dest.write_bytes(raw)
    print(f"{dest.relative_to(ROOT)}: {len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}")

if __name__ == "__main__":
    main()
