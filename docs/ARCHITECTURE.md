# Architecture — proposed bootstrap
No stack is installed or approved for production yet.

## Proposed boundaries
Citizen portal (static-first web/PWA, Nepali/English, progressive enhancement); local tools workers (browser-only document processing, no analytics on contents); verified content registry (versioned source records, fee/service/eligibility revisions); search index (public records only); operations console (separate privileged identity, review and audit); optional adapters (approved official data sources only).
 
Prefer statically generated guides and compact data bundles. Lazy-load tools; use Web Workers for expensive operations with memory/file limits and cancel support. Avoid caching private inputs. Offline caches need versioning, expiry, update notices and explicit clearing. No mandatory account for public content.

Proposed repository layout: apps/citizen, apps/operations, packages/ui, packages/i18n, packages/tools, packages/content, docs, research, design, tests. No empty code directories or placeholder features claimed complete.

## Security and operations
No secrets in public git; separate environments and credentials from all other products; least privilege; dependency pinning and license review; CSP; threat model file parsers and uploads; disable third-party tracking of private inputs. Review source changes before publish; preserve last verified snapshot and label stale/unavailable. Use free-tier infrastructure only after capacity, terms and cost safeguards are qualified; no purchases authorized. Require explicit approval for paid services, domain purchase or non-public data integrations.

## J12 locality content validation boundary — 2026-12-11
The existing locality.v1 validator now accepts an explicit immutable repository-controlled policy: stable locality ID, service and route namespace, municipal evidence scope, approved official host allowlist and ward contact inventory. No pack can self-authorize a host, namespace, ward count or current verification flag. Default public builders still use Kirtipur only. A synthetic alternate policy tests three wards, missing contacts and rejection of cross-locality sources and routes. It is not a real municipality or public dataset. This is a reusable ingestion/validation boundary, not a nationwide portal: dynamic UI routing, per-locality SEO, geographic administrative identifiers, verified source packs, review and publication registry, and municipal adoption still require implementation and acceptance.
