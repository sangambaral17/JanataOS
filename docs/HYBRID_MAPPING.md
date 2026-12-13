# J4 — Hybrid mapping qualification

## Design and sources (11 December 2026)

Hosted preview defaults to Hybrid; the citizen explicitly chooses to load online tiles. Street is still OpenStreetMap standard raster tiles. Satellite and Hybrid use the public EOX tile endpoint for the 2025 Sentinel-2 cloudless mosaic and its separate bright transparent overlay:

- Provider documentation: https://cloudless.eox.at/documentation/usage
- Terms and attribution: https://cloudless.eox.at/documentation/license and https://cloudless.eox.at/documentation/faq
- Overlay description and credit: https://maps.eox.at/
- OSM tile use: https://operations.osmfoundation.org/policies/tiles/
- Tile templates: `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` and `https://tiles.maps.eox.at/wmts/1.0.0/overlay_bright_3857/default/g/{z}/{y}/{x}.png`.

Non-commercial pilot/testing only: EOxCloudless 2025 is CC BY-NC-SA 4.0 with visible provider and imagery-vintage attribution; provider documentation expressly excludes internal government use and commercial production on the free newer-vintage endpoint. Do not treat free citizen access as automatic commercial/government usage permission. Obtain written review for actual municipal adoption, or replace with a suitably licensed provider. No purchase or paid API authorized. Public endpoints have no SLA and may throttle. Do not proxy, bulk download or prefetch; only request the selected visible view. No service-worker imagery cache. No GPS, query text or documents sent to tile providers; tile coordinates and normal network/referrer data are sent after opt-in.

## Technical implementation

One Web Mercator view, consistent 768:512 aspect ratio. Separate ordered imagery/transparent overlay tiles and existing candidate pins; native imagery and overlay requests conservatively capped at zoom 14, scaled above native zoom (explicit status). Street tiles support up to existing zoom 18. The 2025 mosaic is approximately 10 m resolution, not roof/doorway detail, current live imagery or cadastral evidence. Existing 41 location records/19 coordinate candidates retained; no invented streets, points or boundaries. Search, fit, clustering, travel handoff, pan, zoom, offline geographic points, bilingual mode labels, scale and north indicator preserved/added. Failed tile loads report unavailable layers and keep directory usable; no false loaded claim. Standalone retains points only. Hosted preview CSP allows only the named tile origins in img-src; existing restrictions retained.

## Qualification

Actual two-request provider smoke: https://github.com/sangambaral17/JanataOS/actions/runs/48745249367 passed; one JPEG and one transparent PNG at Kirtipur z14 validated; no imagery retained or published. This does not establish complete coverage or ongoing availability. Tests exercise synthetic alignment and native zoom, hosted opt-in, layer switching, attribution and failed overlay with intact directory. Final code checkpoint `8868fc99e58c628aaea5c070d24d8589f098a032`; full workflow https://github.com/sangambaral17/JanataOS/actions/runs/48745540315 queued at record time. Prior complete baseline run 48744288783 remains rollback. No merge or production deployment authorized.

## Higher resolution path

Investigate OpenAerialMap (https://openaerialmap.org/) and municipal-authorized orthophotos, verify actual Kirtipur coverage, per-image licence, capture date, ground sampling distance, alignment, and permission before adding. Never reuse Google/Esri tile URLs without authorization, or imply 10 m imagery offers building-level accuracy. Official ward boundaries, coordinates and physical-device visual review remain open.

## Manual citizen pin — 2026-12-11
Local transient map pin can be placed at the view centre using accessible controls, or picked on the canvas after explicit activation. Pan and place again to move it. User-selected points are separate from the verified/candidate directory inventory, limited to the pilot view bounds, never represented as ward boundaries or official locations. No GPS access, persistence or automatic external request. Optional local coordinate TXT and explicit external directions use the chosen coordinates. Reset clears the pin. Browser regression covers centre placement, movement, travel mode, bilingual retention and clearing; physical touch testing remains pending.

Manual pin-to-place measurement: the citizen can choose any existing coordinate candidate and see approximate Haversine distance from their local pin. Missing coordinate records are excluded. It is not a routing or travel-time calculation; moving or clearing the pin updates/clears the result. Added synthetic canvas pointer selection and distance regression, not physical touch certification.

Nearby-place candidate ranking: up to five closest coordinate-bearing records to the user's transient pin, filtered by existing category and sorted by Haversine distance with stable ID tie-break. Selecting a result populates the existing measurement destination. No automatic network or GPS use; no claim of road distance, nearest real-world facility or emergency availability. Missing coordinates excluded. Reset/clear resets the filter; regression covers ranking, category selection, language and clearing.

## Location-first citizen experience — 2026-12-11
Explicit homepage location action opens map and requests browser permission using watchPosition in a secure hosted top-level context. Permissions-Policy enables only same-origin geolocation; camera/mic/payment/USB remain denied. No prompt on page load. Device fix is transient and bounded to the pilot map area; estimated accuracy displayed, unsupported/denied/out-of-area/coarse outcomes keep manual controls. Watch is cleared on stop, map reset, render/navigation, hidden tab and pagehide. No storage or server transmission; online tiles off when location starts and require separate consent (tile area may reveal approximate position); explicit external directions can share chosen origin/destination. The map does not offer live satellite video or verified street routing. Browser geolocation sources: https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/watchPosition and https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy/geolocation. Hosted Chromium synthetic coordinates test added; real-device location permission, accuracy, battery and HTTPS deployment acceptance pending.

### GPS map refinement
Optional movement-follow mode recentres at most once per 10 seconds and only after a displacement of at least 100 metres (except explicit recenter). This limits repeated basemap requests; device marker and estimated accuracy ring continue to update on browser fixes. The pilot extent is only a rectangular display bound, not administrative jurisdiction. Follow and accuracy clear with tracking. Hosted synthetic tests extended; physical movement and battery acceptance pending.

## Indicative boundary candidate
Open Knowledge Nepal LocalBoundaries (CC BY 4.0, pinned 54f496a289670ab4fd781d8191c12a0f4cad7c15) Kirtipur polygon decoded from Bagmati TopoJSON; 67 closed ring positions, visible attribution, toggleable dashed overlay, local point-in-polygon classification. Approximate edge distance uses local equirectangular segment distances with at least 100 m uncertainty, or reported GPS accuracy if larger. Not official legal boundaries or ward assignment, no external lookup or automatic eligibility. Source/field review pending. No invented geometry.

## Public pilot release gate — 2026-12-11
Conservative launch decision: default hosted/Cloudflare public build now disables Satellite and Hybrid modes and excludes EOX from img-src; build rejects an enabled imagery flag. Retained prior hybrid implementation and synthetic layer-plan unit regression for future authorized use. EOX 2018+ mosaics are CC BY-NC-SA or commercial terms; provider's current FAQ excludes internal government use and monetized/B2B use, while qualifying noncommercial projects may be allowed. See https://cloudless.eox.at/documentation/faq and https://cloudless.eox.at/documentation/license. The pilot's precise use rights have not been independently reviewed, so no restricted imagery requests on public launch. Street map remains explicit opt-in, no bulk/prefetch; public users see an explanatory label. Re-enable only with source-specific approval and full hosted hybrid acceptance. No purchases.
