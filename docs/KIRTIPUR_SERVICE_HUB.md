# My Kirtipur — municipal service hub (first locality)

Founder direction, 10 December 2026: JanataOS should be the place where citizens can understand their local services, not merely a collection of links. Kirtipur first, then additional municipalities once the model is qualified. Permanent NPR 0 access, independent public-interest service, no mandatory accounts.

## Citizen experience
Home → My Kirtipur → search or choose category → open one guide → understand office, informant, document preparation, published fee/time, practical next steps → optional ward selection → print or locally download a checklist. Sources are visible at the end. No upload, government submission, payment, personal documents, geolocation or identity capture. Ward selection and search/filter state exist in memory; cleared when leaving hub. Checklist marks reset on rerender. Government authority still handles actual application, payment and certificates.

## Implemented content: 13 draft guides, six categories
All source content was retrieved through web search on 2026-12-10. The source publisher is official; source pages may be cached, undated or superseded. These are original condensed bilingual explanations, not full reproduction of the citizen charter. Current effective dates, completeness, translation and independent human review not yet qualified. Published fee indications are not current payable quotations. No current Economic Act numeric schedules imported.

| Guide | Evidence | Source |
|---|---|---|
| Birth registration | National FAQ Q13–14, Q3–4 | https://donidcr.gov.np/pages/about-frequently-asked-questions--registration-5/ |
| Marriage registration | National FAQ Q28–29, Q3–4 | Same FAQ |
| Death registration | National FAQ Q25, Q3–4 | Same FAQ |
| Migration registration | National FAQ Q35, Q3–4 | Same FAQ |
| Divorce registration | National FAQ Q39, Q3–4 | Same FAQ |
| General recommendation | Municipal service page | https://www.kirtipurmun.gov.np/services/vabhanana-parakaraka-safarasa |
| Certified house-plan copy | Municipal service page | https://www.kirtipurmun.gov.np/services/ghara-nakasa-paratalpa-paramanaeta |
| Building-plan renewal | Municipal service page | https://kirtipurmun.gov.np/services/ghara-nakasa-navakaranae |
| Medical assistance recommendation | Municipal service page | https://www.kirtipurmun.gov.np/services/vapanana-nagaraka-savasathaya-upacara-safarasa |
| New organization recommendation | Municipal service page | https://www.kirtipurmun.gov.np/services/naya-sasatha-tharataka-safarasa?lang=en |
| Agricultural loan/grant recommendation | Municipal service page | https://www.kirtipurmun.gov.np/services/kashha-rinae-tatha-anathana-safarasa |
| Grade 8 certificate copy | Municipal service page | https://kirtipurmun.gov.np/services/kakashha-aathaka-garada-sata-paramanaepataraka-paratalpa |
| Construction deposit refund | Municipal service page | https://www.kirtipurmun.gov.np/services/thharatafarata |

National FAQ states a 35-day free-registration window and late charge thereafter; current law/application needs qualification. Fee NPR 200 for Grade 8 copy and no-charge indications for medical recommendation/deposit refund reflect service-page statements, not verified current amounts. Municipal pages often list department/room as N/A; the guide uses help-desk confirmation, not a guessed branch. The Economic Act 2083 appears in official legislation index (listed 24 Aug 2026): https://www.kirtipurmun.gov.np/information-center?lang=en&type=17. Need obtain and inspect actual act and amendments, reconcile with charter and applicable rules before entering payable figures. No old PDF schedule used as current.

## Ten ward contacts
Official directory pages retrieved by search on 2026-12-10. Published office email addresses only, no personal phone lists. Six available office-place labels; four unconfirmed. Central office: 01-4331110, 01-4331381; info@kirtipurmun.gov.np; https://www.kirtipurmun.gov.np/contact. Availability not confirmed by telephone. Ward numbers are not internal website IDs.

| Ward | Source |
|---|---|
| 1 | https://www.kirtipurmun.gov.np/about/officials?lang=ne&type=ward&ward_no=11 |
| 2 | https://kirtipurmun.gov.np/wards/24 |
| 3 | https://kirtipurmun.gov.np/about/officials?lang=ne&type=ward&ward_no=25 |
| 4 | https://www.kirtipurmun.gov.np/wards/15 |
| 5 | https://kirtipurmun.gov.np/wards/16 |
| 6 | https://kirtipurmun.gov.np/about/officials?lang=ne&type=ward&ward_no=17 |
| 7 | https://kirtipurmun.gov.np/wards/18 |
| 8 | https://www.kirtipurmun.gov.np/wards/20?lang=ne |
| 9 | https://www.kirtipurmun.gov.np/wards/21 |
| 10 | https://kirtipurmun.gov.np/about/officials?lang=ne&type=ward&ward_no=22 |

## Full coverage plan (not completed)
1. Establish definitive inventory from municipal and ward charters, current service pages, forms and legislation. Assign durable locality/service IDs, department/ward scope, source/version dates, document conditions, fee rule, processing-time basis, application mode, responsible office, appeal path, review status and expiry. Count completed guides against approved inventory, not guessed total.
2. Prioritize citizenship recommendation, relationship and residence certification, business registration/renewal, property and rental tax, disability and senior IDs, social security registration, building permits/completion, complaints/RTI, waste, schools and agriculture. Do not populate missing requirements using unrelated municipalities or stale amounts.
3. Reconcile current Economic Act and amendments, independently review Nepali/English summaries with responsible offices, and obtain any necessary reuse permission. Record explicit source states and date. Make forms available only through qualified use/rights; don't collect filled forms.
4. Test all ten ward pathways with consenting synthetic tasks, including users with low literacy, older adults and physical mobile devices. Verify actual contact points and fees with officials. Publish corrections and expiry process.
5. Expand through reusable locality packs rather than copying Kirtipur rules into other places. Default only Kirtipur; no inferred location, no other municipality marked supported until its own review gate passes.
6. Founder approves pilot release and host separately. No production merge or government partnership claimed.

Implementation currently holds the small guide/ward data in the preview source for standalone build compatibility. Extract into versioned validated locality-pack records as inventory expands. Existing national/sector catalogue retains its 33-record scope; My Kirtipur guide-specific evidence is in this document and in each guide. No complete service inventory, legal verification, or public deployment claimed.

## Locality pack v1 — revision 2026-12-10.2
The initial Kirtipur package run 48520560610 passed Chrome 53/53, Firefox 53/53, WebKit 47/47 (153 in-page cases), actual checklist and other file downloads, local-file and exact HTML identity gates. Artifact 16391956767, 964,180-byte ZIP, expires 2026-12-24T10:02:43Z. HTML 1,704,946 bytes SHA256 303727ecbed45777c26c647c81c66f2a6d6bc0f5b935d5fd2b503447d4dfc2f5. Prior overflow and download failures resolved in that run.
New atomic commit 63926e0bc953a0d92ee9d54e920c27cd97d946fc separates content from executable source: preview/localities/np-kirtipur.json, validated by preview/locality_pack.py, embedded into the standalone HTML before CSP hashing. Raw development HTML intentionally has no locality records; use packaged build. 16 draft guides, 5 listing-only services, 7 categories and 10 wards. The current_verified flag is false; schema validation is not factual or legal validation. Pending records have no fee, time or document claims, no checklist export; search and direct navigation remain functional. No new locale activated. Seven building/map department services identified from https://www.kirtipurmun.gov.np/department/services/74?lang=ne (posted 2081): three detailed guides (copy, renewal, completion); four listing-only (new temporary permit, permanent permit, floor addition, amendment). Construction deposit refund remains a distinct property guide outside that department inventory. Unclaimed dead animal management listed at https://www.kirtipurmun.gov.np/department/services/75?lang=ne; detailed requirements inaccessible. No entire municipality coverage denominator established.

New guide evidence (retrieved 2026-12-10; source pages cached, current applicability unconfirmed):
- Completion: https://kirtipurmun.gov.np/services/ghara-naramanae-samapanana-paratavathana — search retrieval included full document list, Economic Act fee rule and published 15-day time; direct fetch failed. Department index corroborates service category. No current payable amount.
- Organization renewal: https://www.kirtipurmun.gov.np/services/sasatha-navakaranaeka-lga-safarasa — opened cached service page, document list and published same day or within three days, Economic Act fee rule. No current payable amount.
- Livestock farm/vendor registration and renewal: https://kirtipurmun.gov.np/services/pasha-panachha-palna-farama-tatha-pasha-sava-samagara-bkarata-tharata-tatha-navakaranae — opened cached service page, documents and same/next day indication, Economic Act fee rule. No current payable amount.

New pending record links derived from official department index; four linked detail pages failed direct retrieval. No claim of reliable present-day access. Economic Act 2083 and amendments not yet qualified. Full inventory and independent review remain outstanding. CI run https://github.com/sangambaral17/JanataOS/actions/runs/48521988676 is the new acceptance gate. No deployment or main merge.
