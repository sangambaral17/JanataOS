#!/usr/bin/env python3
"""Derive a separate hosted PWA candidate from the already built standalone HTML."""
from pathlib import Path
import base64
import hashlib
import json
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
    # Only the separately hosted variant permits same-origin worker, icon and manifest.
    html = once(html, "worker-src blob:", "worker-src 'self' blob:; manifest-src 'self'")
    html = once(html, "img-src blob: data:", "img-src 'self' blob: data: https://tile.openstreetmap.org https://tiles.maps.eox.at")
    html = once(html, "<title>JanataOS · जनता — Citizen feedback preview</title>", '<title>JanataOS | कीर्तिपुर नागरिक सेवा · Kirtipur citizen services</title><meta name="description" content="कीर्तिपुरका नागरिक सेवा, वडा सम्पर्क, तयारी सूची र निःशुल्क डिजिटल उपकरण। Independent Kirtipur citizen-service guidance, ward contacts and free tools."><link rel="canonical" href="https://janata.urjaos.com/"><link rel="manifest" href="./manifest.webmanifest"><meta name="theme-color" content="#006b60"><link rel="icon" href="./icon.svg" type="image/svg+xml">')
    html = once(html, "Local-file support varies by device. This is not an installed PWA.", "Hosted preview: supported browsers can install this app; the standalone file remains a separate option.")
    html = once(html, "स्थानीय फाइल खोल्ने क्षमता मोबाइल प्रणाली अनुसार फरक हुन सक्छ। यो स्थापित PWA होइन।", "होस्ट गरिएको परीक्षण: समर्थित ब्राउजरमा एप स्थापना गर्न सकिन्छ; स्थानीय HTML पनि छुट्टै उपलब्ध छ।")
    html = once(html, "const ktMapOnlineAvailable=false;", "const ktMapOnlineAvailable=true;")
    # Non-commercial hosted preview only; imagery remains explicit opt-in.
    html = once(html, "const ktMapImageryAvailable=false;", "const ktMapImageryAvailable=true;")
    # Rehash the application after the localized hosted-only wording change.
    app = re.findall(r"<script>(.*?)</script>", html, flags=re.DOTALL)
    if len(app) != 1:
        raise ValueError("Expected one existing app script")
    old_app = re.findall(r"<script>(.*?)</script>", standalone, flags=re.DOTALL)[0]
    register = (ROOT / "pwa_register.js").read_text(encoding="utf-8")
    if "</script" in register.lower():
        raise ValueError("Unexpected script terminator")
    html = once(html, "'sha256-" + sha_script(old_app) + "'", "'sha256-" + sha_script(app[0]) + "' 'sha256-" + sha_script(register) + "'")
    html = once(html, "</footer>", '<p><a href="./kirtipur/">कीर्तिपुर सेवा निर्देशिका / Kirtipur service directory (online)</a></p><p id="pwaStatus" role="status" lang="ne">अफलाइन स्थिति / Offline status: checking</p></footer>')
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
              "icon.svg": icon}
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
