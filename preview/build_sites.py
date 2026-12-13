#!/usr/bin/env python3
"""Build a single-file JanataOS Sites candidate without network or dependencies."""
from pathlib import Path
import base64
import hashlib
import argparse
import re
import json
from locality_pack import load_pack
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
    pack = load_pack(ROOT / "localities" / "np-kirtipur.json")
    pattern = r"/\* LOCALITY_PACK_START \*/.*?/\* LOCALITY_PACK_END \*/"
    # Compact UTF-8 JSON; escape literal markup and JavaScript line separators.
    payload = json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    html, count = re.subn(pattern, lambda _: "/* LOCALITY_PACK_START */" + payload + "/* LOCALITY_PACK_END */", html, flags=re.DOTALL)
    if count != 1:
        raise ValueError("Unexpected locality pack marker")
    print(f"Locality pack {pack['locality_id']} {pack['revision']}: {len(pack['guides'])} guides, {len(pack['pending'])} pending")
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
    # The PDF parser is packaged as inert, HTML-safe JSON text, decoded only
    # when needed into a disposable local worker. No vendor bytes are changed.
    vendor = checked(ROOT / "vendor" / "pdf-lib.min.js", "edb12c72cdaa11b608eb5967cf1531892b7f3b31")
    vendor = vendor.split(b"\n//# sourceMappingURL=", 1)[0]
    worker = vendor + b"\n;\n" + (ROOT / "pdf_worker.js").read_bytes()
    marker = "JANATAOS_PDF_WORKER_PAYLOAD"
    if html.count(marker) != 1:
        raise ValueError("Missing PDF worker packaging marker")
    # Escape all less-than signs, CR/LF/control characters and line separators.
    # This prevents script-end tags and HTML parser newline normalization.
    encoded_worker = json.dumps(worker.decode("utf-8"), ensure_ascii=False).replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    if "<" in encoded_worker or json.loads(encoded_worker).encode("utf-8") != worker:
        raise ValueError("PDF worker round-trip integrity failure")
    base64_worker = base64.b64encode(worker).decode("ascii")
    worker_payload = min((encoded_worker, base64_worker), key=lambda x: len(x.encode("utf-8")))
    print(f"PDF worker packaging: {len(worker_payload.encode('utf-8'))} bytes; base64 reference {len(base64_worker)} bytes")
    html = html.replace(marker, worker_payload)
    licenses = [
        ("pdf-lib.txt", "7a237e68e37abe7ac934c4e89f49e1a94f161f33"),
        ("standard-fonts.txt", "08fbc430175f5f53cec3cd5c34c1efbe3f8b8c00"),
        ("upng.txt", "491e2390770c375b854cd0dd65fcf5216a957a29"),
        ("pako.txt", "a934ef8db478453e38b2f29af67610916fa9fc99"),
        ("tslib.txt", "8746124b277914d0f0fd9cf4aef2ed3b587143d9"),
        ("additional-notices.txt", "7cb4d9bae6e2d0169764cb715d7dda530fa52c36"),
    ]
    third_party = "\n\n".join(name + "\n" + checked(ROOT / "vendor" / "licenses" / name, sha).decode("utf-8") for name, sha in licenses)
    third_party = "pdf-lib 1.17.1 and bundled dependencies. Copyright (c) Microsoft Corporation (tslib).\n\n" + third_party
    if "</script" in third_party.lower() or html.count("JANATAOS_PDF_LICENSE_NOTICES") != 1:
        raise ValueError("Invalid PDF license packaging")
    html = html.replace("JANATAOS_PDF_LICENSE_NOTICES", third_party)
    print(f"Embedded PDF worker: {len(worker)} bytes; SHA256 {hashlib.sha256(worker).hexdigest()}")
    # Permit exactly the built application script; the PDF worker is explicitly
    # allowed via worker-src blob:. Keep style-src unchanged for UI styling.
    scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.DOTALL)
    if len(scripts) != 1 or html.count("script-src 'unsafe-inline'") != 1:
        raise ValueError("Unexpected executable script layout")
    script_hash = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode("ascii")
    html = html.replace("script-src 'unsafe-inline'", "script-src 'sha256-" + script_hash + "'; script-src-attr 'none'", 1)
    if html.count("font-src 'self' data:") != 1:
        raise ValueError("Unexpected font policy")
    html = html.replace("font-src 'self' data:", "font-src data:", 1)
    print("Packaged application script CSP SHA256: " + script_hash)
    dest = ROOT / "dist" / "index.html"
    dest.parent.mkdir(exist_ok=True)
    raw = html.encode("utf-8")
    if args.optimized and len(raw) > 1900000:
        raise ValueError("Optimized standalone HTML exceeds 1.90 MB budget")
    dest.write_bytes(raw)
    print(f"{dest.relative_to(ROOT)}: {len(raw)} bytes, SHA256 {hashlib.sha256(raw).hexdigest()}")

if __name__ == "__main__":
    main()
