# Architecture — proposed bootstrap
No stack is installed or approved for production yet.

## Proposed boundaries
Citizen portal (static-first web/PWA, Nepali/English, progressive enhancement); local tools workers (browser-only document processing, no analytics on contents); verified content registry (versioned source records, fee/service/eligibility revisions); search index (public records only); operations console (separate privileged identity, review and audit); optional adapters (approved official data sources only).
 
Prefer statically generated guides and compact data bundles. Lazy-load tools; use Web Workers for expensive operations with memory/file limits and cancel support. Avoid caching private inputs. Offline caches need versioning, expiry, update notices and explicit clearing. No mandatory account for public content.

Proposed repository layout: apps/citizen, apps/operations, packages/ui, packages/i18n, packages/tools, packages/content, docs, research, design, tests. No empty code directories or placeholder features claimed complete.

## Security and operations
No secrets in public git; separate environments and credentials from all other products; least privilege; dependency pinning and license review; CSP; threat model file parsers and uploads; disable third-party tracking of private inputs. Review source changes before publish; preserve last verified snapshot and label stale/unavailable. Use free-tier infrastructure only after capacity, terms and cost safeguards are qualified; no purchases authorized. Require explicit approval for paid services, domain purchase or non-public data integrations.
