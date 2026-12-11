# JanataOS — predeployment security review (2026-12-10)
Scope: targeted engineering controls and public advisory screening; not an independent penetration test, full SBOM audit or production security certification.

## Current controls
- Packaged HTML authorizes exactly its application script by a SHA-256 CSP source expression; inline event handlers denied. Development source retains inline script allowance for authoring; publish the generated artifact only. Embedded PDF worker remains permitted via worker-src blob:. Inline CSS remains permitted. Fonts restricted to data URLs in the standalone build; connect-src none, object-src none, form-action none, base-uri none and no-referrer remain. Hosting-level frame-ancestors, HSTS and other response headers need separate validation; meta CSP cannot enforce frame-ancestors.
- Browser regression checks attempt inert synthetic markup in search and feedback and attempt unauthorized script/handler execution. This is limited regression coverage, not exhaustive XSS analysis.
- Pinned upstream assets and license notices checked by the build. Font conversion takes only the two known local font inputs; no arbitrary font conversion service.

## Advisory screening and remediation
- fontTools build-only pin changed from 4.55.3 to 4.69.1. Upstream advisory https://github.com/fonttools/fonttools/security/advisories/GHSA-768j-98cg-p3fv identifies a varLib arbitrary write vulnerability fixed in 4.60.2. Upstream release notes https://github.com/fonttools/fonttools/releases identify later bounded WOFF/WOFF2 decompression and XML parsing security improvements. Release https://pypi.org/project/fonttools/4.69.1/ located. The affected varLib path was not used in the preview build; upgrade still required for hygiene.
- Brotli build-only pin changed from 1.1.0 to 1.2.1. Advisory https://vulnerability.circl.lu/vuln/ghsa-9v8h-qqgm-4m35 describes decoder overflow CVE-2026-111497, and https://pypi.org/project/brotli/1.2.1/ identifies the updated release. Build uses only known font assets; this is not a claim about browser-bundled Brotli.
- pdf-lib 1.17.1 remains pinned runtime code. Public advisory screening https://security.snyk.io/package/npm/pdf-lib did not show a known direct advisory in retrieved results, but age, transitive dependencies and untrusted PDF parsing remain risks. Full dependency scanning and fuzzing are outstanding. Worker timeout and byte/page caps do not guarantee memory safety.
- No new runtime service or paid dependency.

## Release gate and prior failures
Offline run 48514901770: WebKit/Firefox passed local-file checks; Chrome stopped before browser startup because Ubuntu latest runner failed to install Poppler. All runners pinned Ubuntu 24.04 at 664444258d4591ede14bfcfb8c1ae611d7ba9545. CSP build initial run 48515638174 failed closed because script extraction used an incorrectly escaped regex. Fixed with DOTALL at 5159372fe5697bf2e5cc92ae13b24a5e3da73972. Test gate 2bb747d60e82e4aa1cf92d49a2b92050d3ec1cc4; dependency upgrade 47a29387f4ed7fc325fc18956bd85a4a001def55. New build acceptance pending until actual logs and artifact are verified. Prior fully packaged governance release remains fallback for synthetic evaluation only, not production.

## Required before broader publication
Independent security review of parser/worker and dependencies, build supply-chain verification including artifact hashes and provenance, hosted header and privacy validation, physical-device/assistive-technology tests, source qualification, founder design and pilot approval. No automatic deployment or data collection.


## Mobile and privacy regression extension — 2026-12-11
Added hosted release-gate test of standalone app using Chromium Pixel 7 and iPhone 13 emulation profiles, 17 routes, both languages and 100/200% text scale. Checks page reflow, single main and h1, visible control labels and accessible-name proxies, external link isolation and no unexpected network/storage. This is targeted automated evidence, not physical iOS Safari/Android Chrome, screen-reader review, touch target or contrast certification, or independent security audit. New gate pending.
