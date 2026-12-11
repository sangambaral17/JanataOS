#!/usr/bin/env python3
"""Derive a separate hosted PWA candidate from the already built standalone HTML."""
from pathlib import Path
import base64
import hashlib
import json
import os
import re

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "dist" / "pwa"
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def sha_script(text):
    return base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii")
def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected hosted build marker: " + old[:60])
    return text.replace(old, new, 1)

def main():
    standalone = (ROOT / "dist" / "index.html").read_text(encoding="utf-8")
    html = standalone
    # Hosted delivery separates heavy static resources; standalone remains self-contained.
    external = {}
    # Primary hosted languages use ASCII/Latin and Devanagari. Keep full Noto
    # shaping and preserve the complete original fonts in the standalone build.
    def subset_inter(raw):
        from fontTools import subset
        from fontTools.ttLib import TTFont
        from io import BytesIO
        font = TTFont(BytesIO(raw), recalcTimestamp=False)
        before = set(font.getBestCmap())
        axes = [(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in font["fvar"].axes]
        ranges = ((0x20,0xFF),(0x100,0x17F),(0x2000,0x206F),(0x20A0,0x20CF),
                  (0x2190,0x21FF),(0x2212,0x2212),(0x25A0,0x25FF),(0xFFFD,0xFFFD))
        wanted = {c for first,last in ranges for c in range(first,last+1)}
        required = set(range(0x20,0x7F))
        if not required <= before:
            raise ValueError("Inter missing basic English characters")
        options = subset.Options()
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.name_languages = ["*"]
        sub = subset.Subsetter(options=options)
        sub.populate(unicodes=wanted)
        sub.subset(font)
        font.flavor = "woff2"
        output = BytesIO()
        font.save(output, reorderTables=False)
        encoded = output.getvalue()
        restored = TTFont(BytesIO(encoded), recalcTimestamp=False)
        if not (wanted & before) <= set(restored.getBestCmap()) or axes != [(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in restored["fvar"].axes]:
            raise ValueError("Inter subset lost supported characters or variation axes")
        if len(encoded) >= len(raw):
            raise ValueError("Inter subset did not reduce payload")
        print(f"Hosted Inter Latin subset: {len(encoded)} bytes (full: {len(raw)}); {len(restored.getBestCmap())} mapped characters")
        return encoded
    font_names = iter(("inter.woff2", "noto-devanagari.woff2"))
    def split_font(match):
        try:
            name = next(font_names)
        except StopIteration:
            raise ValueError("Unexpected embedded font")
        raw = base64.b64decode(match.group(1), validate=True)
        if not raw.startswith(b"wOF2"):
            raise ValueError("Expected optimized WOFF2 font")
        external[name] = subset_inter(raw) if name == "inter.woff2" else raw
        return 'url("./' + name + '")'
    html, font_count = re.subn(r'url\("data:font/woff2;base64,([A-Za-z0-9+/=]+)"\)', split_font, html)
    if font_count != 2 or "data:font/" in html:
        raise ValueError("Expected exactly two optimized fonts")
    match = re.search(r'(<script type="text/plain" id="pdfWorkerPayload">)(.*?)(</script>)', html, re.DOTALL)
    if not match:
        raise ValueError("Missing PDF worker payload")
    payload = match.group(2)
    worker_bytes = json.loads(payload).encode("utf-8") if payload.startswith('"') else base64.b64decode(payload, validate=True)
    if not 1000 < len(worker_bytes) <= 1024*1024:
        raise ValueError("Unexpected PDF worker length")
    external["pdf-engine.js"] = worker_bytes
    integrity = "sha256-" + base64.b64encode(hashlib.sha256(worker_bytes).digest()).decode("ascii")
    html = html[:match.start(2)] + "HOSTED_PDF_WORKER:" + integrity + html[match.end(2):]
    html = once(html, "font-src data:", "font-src 'self'")
    html = once(html, "connect-src 'none'", "connect-src 'self'")
    # Only the separately hosted variant permits same-origin worker, icon and manifest.
    html = once(html, "worker-src blob:", "worker-src 'self' blob:; manifest-src 'self'")
    html = once(html, "img-src blob: data:", "img-src 'self' blob: data: https://tile.openstreetmap.org")
    html = once(html, "<title>JanataOS · जनता — Citizen feedback preview</title>", '<title>JanataOS | कीर्तिपुर नागरिक सेवा · Kirtipur citizen services</title><meta name="description" content="कीर्तिपुरका नागरिक सेवा, वडा सम्पर्क, तयारी सूची र निःशुल्क डिजिटल उपकरण। Independent Kirtipur citizen-service guidance, ward contacts and free tools."><link rel="canonical" href="https://janata.urjaos.com/"><link rel="manifest" href="./manifest.webmanifest"><meta name="theme-color" content="#006b60"><link rel="icon" href="./icon.svg" type="image/svg+xml">')
    html = once(html, "Local-file support varies by device. This is not an installed PWA.", "Hosted preview: supported browsers can install this app; the standalone file remains a separate option.")
    html = once(html, "स्थानीय फाइल खोल्ने क्षमता मोबाइल प्रणाली अनुसार फरक हुन सक्छ। यो स्थापित PWA होइन।", "होस्ट गरिएको परीक्षण: समर्थित ब्राउजरमा एप स्थापना गर्न सकिन्छ; स्थानीय HTML पनि छुट्टै उपलब्ध छ।")
    html = once(html, "const ktMapOnlineAvailable=false;", "const ktMapOnlineAvailable=true;")
    google_key = os.environ.get("JANATAOS_GOOGLE_MAPS_EMBED_KEY", "")
    if google_key:
        if not re.fullmatch(r"[A-Za-z0-9_-]{20,128}", google_key):
            raise ValueError("Invalid Google Maps Embed browser key")
        html = once(html, "const ktGoogleEmbedKey='';", "const ktGoogleEmbedKey=" + json.dumps(google_key) + ";")
        html = once(html, "connect-src 'self';", "connect-src 'self'; frame-src https://www.google.com;")
    # Public pilot: leave restricted imagery disabled until usage rights are confirmed.
    if html.count("const ktMapImageryAvailable=false;") != 1:
        raise ValueError("Missing public imagery gate")
    # Rehash the application after the localized hosted-only wording change.
    app = re.findall(r"<script>(.*?)</script>", html, flags=re.DOTALL)
    if len(app) != 1:
        raise ValueError("Expected one existing app script")
    old_app = re.findall(r"<script>(.*?)</script>", standalone, flags=re.DOTALL)[0]
    register = (ROOT / "pwa_register.js").read_text(encoding="utf-8")
    if "</script" in register.lower():
        raise ValueError("Unexpected script terminator")
    html = once(html, "'sha256-" + sha_script(old_app) + "'", "'sha256-" + sha_script(app[0]) + "' 'sha256-" + sha_script(register) + "'")
    html = once(html, "</footer>", '<p><a href="./kirtipur/">कीर्तिपुर सेवा निर्देशिका / Kirtipur service directory (online)</a></p><p id="pwaStatus" role="status" lang="ne">अफलाइन स्थिति / Offline status: checking</p><p><button type="button" class="btn secondary" id="pwaPdfOffline" disabled>अफलाइन PDF तयार / Prepare offline PDF</button></p><p id="pwaPdfStatus" role="status">PDF उपकरण आवश्यक हुँदा मात्र डाउनलोड हुन्छ। / PDF engine downloads when needed.</p></footer>')
    html = once(html, "</body></html>", "<script>" + register + "</script></body></html>")
    manifest = {
        "id": "./", "name": "JanataOS — जनताको डिजिटल साथी", "short_name": "JanataOS",
        "lang": "ne", "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#faf8f3", "theme_color": "#006b60",
        "icons": [{"src": "./icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
    }
    icon = (ROOT.parent / "design" / "brand" / "letterform-color.svg").read_bytes()
    assets = {"index.html": html.encode("utf-8"),
              "manifest.webmanifest": (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
              "icon.svg": icon, **external}
    hashes = {name: digest(raw) for name, raw in assets.items()}
    template = (ROOT / "pwa_sw.js").read_text(encoding="utf-8")
    version = digest(json.dumps({"assets": hashes, "worker_template": digest(template.encode("utf-8"))}, sort_keys=True).encode("utf-8"))
    worker = once(template, "JANATAOS_ASSET_HASHES", json.dumps(hashes, sort_keys=True))
    worker = once(worker, "JANATAOS_ASSET_VERSION", json.dumps(version))
    assets["sw.js"] = worker.encode("utf-8")
    DEST.mkdir(parents=True, exist_ok=True)
    for name, raw in assets.items():
        (DEST / name).write_bytes(raw)
    (DEST / "SHA256SUMS.txt").write_text("".join(f"{digest(raw)}  {name}\n" for name, raw in sorted(assets.items())), encoding="utf-8")
    print("Hosted PWA candidate: " + version)

if __name__ == "__main__":
    main()
