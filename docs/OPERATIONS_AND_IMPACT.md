# JanataOS — operations, governance and pilot measurement
Owner: Sangam Baral. Draft engineering protocol; organizational structure, software license, retention policy and real participant consent still require founder review. No deployment authorized.

## Implemented preview controls
- Janata Impact: voluntary synthetic-only outcomes; module, task outcome, ease (1–5), optional coarse saving band, explicit synthetic and consent flags. No identity, exact amount, free-text or timestamps. JSON export only; no upload, tracking or background collection.
- Sources and transparency: 33 individual records, bilingual filtering, official links, historical/search-located evidence and current-unconfirmed status. Catalogue export is a referral-level index; detailed source registry remains canonical for multiple links and qualification.
- Correction report: select catalogue record and predefined issue category, explicit consent, JSON export only. Nothing automatically sent or published.
- Maintainer local command: `python3 preview/review_reports.py /path/to/outcome.json /path/to/correction.json`. Standard library only. Strict field allowlist, size and enumeration checks, duplicate JSON key rejection, no personal data echoed in rejection output, no automatic edits, no network. Exit 1 if any report rejected. Aggregate output is file counts, not unique respondents. Repeated files count repeatedly. Synthetic outcome counts and correction reports must not be published as measured impact.

## Source review workflow
1. Receive a voluntarily shared report through a separately agreed channel; do not request identities or actual documents.
2. Validate schema offline; segregate synthetic reports from real participant research. Reject unknown fields and sensitive material; do not add them to GitHub.
3. Assign correction to an authorized reviewer. Confirm official publisher, jurisdiction, dates, versions, source access, reuse permissions and translation. Source-link existence is not current legal validity.
4. Record evidence and change in a reviewable pull request. Second reviewer for high-risk financial, health, legal or hazard information. No direct mutation from correction reports.
5. Rebuild and rerun acceptance; record revision and expiry. Withdraw misleading or stale information immediately instead of silently presenting it as current.
6. Founder approves deployment separately. Use repository permissions for maintainer access; no custom public-facing admin authentication exists in this preview.

## Impact methodology (not yet measured)
| Metric | Proposed operational definition |
|---|---|
| Task completion | Completed eligible tasks / eligible attempted tasks, with partial and failed reported separately |
| User ease | Distribution of voluntarily reported ordinal scores; include denominator and missing values |
| Savings | Self-reported saving bands separate from independently verified comparable expenses; never sum bands as actual currency |
| Guide accuracy | Independently reviewed current, jurisdiction-correct guidance / sampled guidance |
| Accessibility | Task completion across consented device/accessibility test cohorts; no identifying attributes published |
| Cost per outcome | Documented operating expenditure / independently defined successful outcomes; unavailable for zero or unknown denominator |

Real pilot requires separate consent protocol, retention and deletion rules, secure approved intake, deduplication methodology, sample design, ethics and independent review. Do not present automated test counts, referral counts or synthetic examples as citizen outcomes. No actual impact values, funding claims, government endorsement or organizational registration claimed.


Kirtipur evidence register introduced as a separate catalogue (janataos.kirtipur.evidence.v1). It covers local guides, publication listings and selected fee rows, not official municipal service performance. Explicit inventory_complete=false, current_verified=false. Local JSON export only, no central tracking, and existing national v1 report schemas unchanged. CI qualification pending.
