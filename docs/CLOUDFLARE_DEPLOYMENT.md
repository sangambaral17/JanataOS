# JanataOS — Cloudflare Pages public-testing launch

Target: https://janata.urjaos.com. Independent JanataOS project, no changes to UrjaOS Energy/Stock, apex DNS or nameservers. Existing domain reuse, no new purchase. Recommended Direct Upload because every public build must be derived from a successful qualification run. No account creation, project creation or DNS change has been performed by this commit.

## Release selection
Use the latest **successful** Citizen preview browser acceptance workflow on preview/citizen-feedback, including hosted-pwa, mobile tests and package. Download JanataOS-Cloudflare-Pages-upload and JanataOS-Cloudflare-upload-integrity; extract the upload ZIP so index.html, sw.js, manifest.webmanifest, icon.svg, _headers are at root. The integrity manifest is separate and not uploaded. Check SHA-256 of each file against it. Never upload repo, source HTML, dist/review, or private monitoring snapshots. Keep the previous qualified ZIP for rollback. No deployment if workflow fails. Scope is clearly a public testing preview with unverified government guidance and synthetic/sample files only, not official government service or general production certification.

## Dashboard
1. Open Cloudflare dashboard, select the account managing urjaos.com, Workers & Pages.
2. Create a separate Pages project using Direct Upload / drag and drop (choose janataos if available). Upload the qualified ZIP or extracted directory; use actual allocated *.pages.dev hostname. Do not connect the existing Energy/Stock projects or enable automatic source-branch publication.
3. Test the assigned pages.dev URL before domain activation.
4. In the new project, Custom domains > Set up a custom domain > janata.urjaos.com. If the zone is already managed by this Cloudflare account, approve the proposed DNS record. Otherwise use a CNAME janata to the actual assigned Pages hostname after association. Do not overwrite unrelated records or change nameservers. If a conflicting janata record exists, inspect its purpose before replacing.
5. Confirm custom domain active and valid HTTPS certificate. Avoid cache/HTML transformation rules that alter the integrity-bound bytes. Noindex header remains intentional for public testing (not access control).

Official documentation:
- https://developers.cloudflare.com/pages/get-started/direct-upload/
- https://developers.cloudflare.com/pages/configuration/custom-domains/
- https://developers.cloudflare.com/pages/configuration/headers/

## Live acceptance (must be performed on actual hosted URLs)
- HTTPS root returns 200, correct JanataOS bilingual identity and explicit preview notice; no unexpected redirect or login.
- SHA-256 of actual root HTML, manifest, icon and SW matches upload manifest (no HTML injection/transform); check content type, cache-control, CSP frame-ancestors, nosniff, referrer-policy, X-Robots-Tag.
- From a clean browser, service worker controls root, test offline reload and core local calculator, search, language switch, synthetic PDF file export; no unexpected network requests or citizen input transmission.
- Check desktop and physical Android/iPhone. Record actual results, deployment ID, hostname, artifact hash and rollback choice; no claim of physical device or production qualification from local emulation.
- If failed, do not broaden access: roll back or unpublish the new candidate, not other UrjaOS sites.

External blockers: official source verification, independent security/accessibility, physical-device and hazard/publication reviews remain open. Do not activate real live feeds, collect sensitive files, claim completeness or government endorsement.


## Search-discovery launch increment
Founder requested Kirtipur search visibility. Removed global noindex header for next qualified upload; added canonical root metadata, robots.txt, sitemap.xml, ten static bilingual source-linked directory pages under /kirtipur/, one static CSS file, noindex 404 page. Static directory uses system-font fallback (does not duplicate large embedded fonts), no JS or tracking. It links to interactive app and official sources, and preserves draft/historical limitations; root app still uses local hash routes. Directory pages are online-only and not in offline cache. New upload allowlist and checksum manifest include generated files. Submit sitemap in Google Search Console after actual live verification; no ranking guarantees. Prior noindex instructions and five-file upload list above are superseded by this increment. No deployment or DNS changes made. User-authorized search visibility is distinct from municipal endorsement or source certification.


Individual service discovery increment supersedes 11-URL count: 52 canonical URLs, including 41 full draft service guides generated from validated local pack; pending titles remain directory-only. All static pages preserve independent preview status and current-rule warning. New directory no-JS test covers each page. CI and live deployment pending; no ranking assurance.


## Post-upload verification
Use the successful CI run's separate JanataOS-Cloudflare-upload-integrity artifact (extract cloudflare-upload-manifest.json). After manual production upload, run `python3 preview/verify_live.py path/to/cloudflare-upload-manifest.json` from repository checkout. It reads public HTTPS only, validates canonical asset paths, byte hashes, headers and sitemap membership; skips _headers and special 404 file; not a browser or municipal content acceptance test. Do not mark deployment verified if it fails. Script has not been exercised against the new live release because production remains on hold.


Release consolidation: 56 canonical URLs including map overview, schools, health facilities and heritage directories (55 static HTML pages besides root). Existing literal app records are read at build time without executing JS; no new data claims. Live verifier now exercised by CI using the Pages-like server and negative digest fixture; actual custom-domain acceptance remains after manual upload. Previous fully qualified 22f2bf9 package: run 48723617812 artifact 16491152019. Production held per founder.
