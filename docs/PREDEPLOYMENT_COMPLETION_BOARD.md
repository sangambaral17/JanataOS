# JanataOS — predeployment completion board (2026-12-10)
Owner: Sangam Baral. Citizen access permanently NPR 0. This board distinguishes the isolated testing preview from production milestones in the bootstrap charter. No deployment or production merge authorized by this completion pass; founder intends to deploy after development. No purchases or external hosting substitution.

## Scope and acceptance
| Workstream | Candidate scope implemented | Remaining qualification / implementation |
|---|---|---|
| J0 research/governance | Source registry, opportunity matrix, pilot/cost draft | Original J0 package reconciliation (title search found no exact match), licensing/governance decision, citizen research, source and rights qualification |
| J1 identity/design | BR-001 vector reconstruction, bilingual tokens, responsive preview | Approved raster fidelity, module-specific product mockups and founder acceptance |
| J2 foundation | Isolated static-first preview, restrictive CSP, pinned build/test tools, reproducible checksum artifacts, no runtime network dependency | Production architecture decision, protected integration branch and deployment provider review |
| J3 citizen portal | Guest access, Nepali-first toggle, English/Nepali/Romanized search, 13 searchable referral records, no account or storage | Hosted acceptance, real device and assistive technology checks, offline PWA/versioning not implemented |
| J4 tools | Image compressor, text counter, budget and percentage, image-to-one-page-A4-PDF export | Existing PDF merge/split/rotate not implemented; parser/library security and licensing review required. Image export is not OCR or searchable PDF. |
| J5 fees and services | User-entered comparison, Kirtipur vs other jurisdiction guard, six service referrals, local checklists and print staging | Effective fee tables, actual service requirements/steps, independent source and translation review; not official fee verification |
| J6 benefits | Seven topic referrals, filter, preparation questions and source links | Source-backed eligibility logic, current legal authority, applicability and rates; health/employment modules not implemented |
| J7 education/agriculture/finance | Not implemented beyond basic preview calculators | Approved product requirements, verified sources, design and engineering |
| J8 Nepal Live | Not implemented | Authorized feeds, freshness and safety qualification |
| J9 Ask Janata | Not implemented | Source-grounded answers, uncertainty handling, cost and privacy architecture |
| J10 pilot/beta | Public test protocol, citizen guide, manual local feedback export | Actual hosted deployment, consent, device/user testing, verified measurements, privacy and retention policy |

## Release evidence
- Previous complete three-engine reference: commit 3e8a24f768130f14ba73b82425e6c56c56dc3848; run 48488318289; 23 Chrome, 23 Firefox, 21 Linux WebKit in-page cases passed, additional real file/network checks, artifact 16374420630. SHA256 2a769f3c0bab71c92b3dcd997f6d4527c47e4667c4375ec06c77604bb2a2afae. This is a usable referral preview, not the full charter.
- Current completion candidate: code commits 0e6d4570b5e933d8770bda4edac6180f6daa8dd4, 2f80239721498cc0dcf25c5905f2a190fa6239d2 and c3c924bbe447dc01dec2d101c1a9232e39ab4986; CI gate at 50389036864d12eb6bfb9d8d33fd0132c04cd25a. New browser acceptance, actual PDF raster validation and checklist file downloads must pass before selecting this candidate.
- Source recheck in this completion pass: national allowance table accessible via retrieved web page; national registration FAQ and Kirtipur citizen charter direct retrieval unavailable via current web tool. Earlier evidence is historical; no guarantee of current site availability. No numeric benefits, fees or document requirements imported.

## Release policy
Use a three-engine-qualified artifact, verify checksum and run the hosted test protocol before sharing. A public-testing release is not production certification or closure of J0–J10. No physical Safari/iOS, formal WCAG audit, government endorsement, verified citizen outcomes or live source feed claimed. The founder must choose whether to approve the preview for field testing before full production scope is closed. Record all failures and the exact deployed URL; the Sites capability has been unavailable in this conversation.

## Latest acceptance result
Corrected harness checkpoint `007356dc2d7c6d5c78e724042fbfc278fb8cb6bd`, run https://github.com/sangambaral17/JanataOS/actions/runs/48489645293. First new run 48489496193 failed checklist cases because the test used a search-result action outside the search page; packaging correctly skipped. Corrected the test to navigate to the service catalogue first. Actual corrected browser results: Chrome 27/27, Firefox 27/27, Linux WebKit 24/24 (separate real download actions), 78 in-page checks passed. All three validated downloaded JPEG, local checklist and feedback content, and Poppler-rendered single-page A4 PDF pixels; print staging and cleanup tested with a substituted native print function, not physical printing. Chrome and WebKit network checks remained green. Same standalone HTML 887,007 bytes, SHA-256 440be9b3926a32fc1a63392b6a1edc9627f9628a9f26eda0e41e6160d576d5e7. Packaging is a separate gate; no deployment performed.
