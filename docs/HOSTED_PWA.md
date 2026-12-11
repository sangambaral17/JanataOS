# Hosted PWA candidate — 2026-12-11

Separate optional hosted bundle derived from the qualified standalone build. Build: `python3 preview/build_sites.py --optimized`, then `python3 preview/build_pwa.py`. Serve only the contents of `preview/dist/pwa` on an HTTPS origin or localhost; all four assets plus checksum file must remain together. Existing single-file release and its strict CSP are unchanged. No hosting account, domain or paid service created.

Manifest references the existing BR-001 vector reconstruction. Hosted-only CSP permits same-origin icon, manifest and service worker; application and registration scripts have separate hashes. App-shell worker caches only the exact three allowlisted assets after SHA-256 verification. No arbitrary URL/query caching, API calls, background sync, tracking, citizen inputs, or account storage. Old shell removed only after newer worker activation; updates wait for old tabs to close. Offline content may become outdated. Official external links still need internet. No offline emergency feed.

Chromium actual offline reload acceptance added as a separate CI job and hosted artifact; existing three-engine standalone package gate remains unchanged. Hosted browser install UI, iOS/Android real-device behavior, final icon acceptance, HTTPS hosting header/MIME/cache policy and hosted acceptance still pending. This is not a live deployment or a claim of universal installability.

First hosted build run 48706378989 failed closed at a nonunique HTML title terminator (SVG title exists). Standalone three-engine gate and packaging passed separately. Corrected exact document title marker; worker cache version now includes worker-template digest. Hosted job requires three-engine standalone acceptance and rebuild digest match before deriving the hosted variant. New hosted acceptance still pending.


Qualification resolved: run 48706686020 at a2af26a passed all jobs including actual Chromium offline reload and hosted asset integrity, artifact 16483784088. Standalone artifact 16483993799. Real installed-app and iOS/Android physical device acceptance, production HTTPS deployment and cache/header review still open.


## Cloudflare public-testing target — 2026-12-11
Founder requested janata.urjaos.com. Separate Pages direct-upload project recommended to publish only a tested artifact, not every development commit. Root canonicalization handled in SW install while retaining canonical cache keys and strict no-redirect asset verification. Cloudflare upload adds only _headers; byte-identical PWA assets. Hosted gate uses Pages-like local server with index redirect and security headers. Mobile audit corrected for collapsed details controls. No account access or actual deployment performed; CI pending. See docs/CLOUDFLARE_DEPLOYMENT.md.


Hosted-only map opt-in adds https://tile.openstreetmap.org to img-src and rehashes app; no connect-src allowance, no GPS, no external requests without user action; OSM image referrerPolicy origin, public tile usage policy and attribution linked, SW does not handle or retain external URLs. Browser cache follows provider response; no offline tile prefetch. Local standalone has only coordinate point view. Synthetic CI tile responses validate wiring but do not certify live tile availability. External directions open Google Maps with destination only. Pending CI.

Map test correction: actual offline reload runs in a clean un-intercepted service-worker-enabled context. Synthetic raster interception now runs separately online with service workers blocked; no relaxation of production caching rules. New map and directory link regression gates pending.

## Hosted resource separation — 2026-12-11
The optimized hosted candidate now extracts both original full-glyph WOFF2 fonts and the pinned PDF worker from the standalone HTML into three same-origin assets. The worker is fetched only by the PDF operation (and by offline installation), with SHA-256 Subresource Integrity, redirect rejection, a bounded response and no document bytes in the request. Hosted CSP changes from data-only fonts/no connections to same-origin fonts and connections; standalone CSP remains unchanged. The service worker verifies and precaches all six shell resources, including the offline PDF engine. The full upload now contains seven PWA files plus the checksum manifest outside the Pages upload; no partial upload. New browser acceptance checks actual offline PDF processing and font loading. The performance audit separately counts HTML, initial shell including fonts, and complete offline-install unique assets. Automatic precache can add transfers, so a reduced HTML size alone is not full budget qualification. New CI pending.
