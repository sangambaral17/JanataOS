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

## Revision 2026-12-10.3 — high-frequency services
Previous locality pack revision .2 fully qualified: run 48521988676, Chrome 54/54, Firefox 54/54, Linux WebKit 48/48 (156 in-page cases), package success, exact HTML identity SHA256 0ec8224c094fb341e7f29f19a8f5b833d44c1e1a1c54f676aeb9d6c6e148d978, 1,736,783 bytes. Artifact 16392038620, ZIP 967,674 bytes, expires 2026-12-24T10:10:41Z.
New atomic implementation commit a69fc28d6a9f76461ea8b352bd704b48931e1ae6: 23 draft guides, 3 listed-only records, 26 total, eight categories, ten wards. Five additional records, and two previous pending records upgraded. Source scope labels distinguish municipal, district and national evidence; validator restricts evidence/scope combinations and adds exact official host allowlist entries for DAO Kathmandu and e-BPS. No current fee amounts or eligibility adjudication added.

### Evidence for new guides (retrieved 2026-12-10)
- Citizenship by descent, ordinary pathway: https://daokathmandu.moha.gov.np/post/na-pa-l-na-gara-kata-ka-pa-rama-naepata-ra-bna-una-ca-ha-na-ka-gaja-tahara — 2081-05-13 post and linked 5-page PDF; first page visually inspected, ordinary parent citizenship case and additional evidence branches. Ward Schedule 1 recommendation is separate from final citizenship issuance by district administration. Exceptional pathways require review; no municipal fee or service-time claim.
- Senior, widow and full-disability allowance applications: https://donidcr.gov.np/pages/mostly-asked-questions--social-security-4/ — search retrieval Q3–4, Q20; direct open failed. Paraphrased category-specific evidence, no age or amount imported. Latest 2082 distribution procedure listed at https://donidcr.gov.np/content/21/social-security-allowance-disbursement-procedure-2082/; reconciliation outstanding. Class A card application itself is not yet covered.
- New building plan / temporary permit and additional floor approval: https://ebps.kirtipurmun.gov.np/Hom/BuildingPermitDocument — opened cached document-list HTML, new construction and floor-addition sections, two-stage process. Current regulations, precise application stages, charges and time not qualified. The separate municipal detail pages were inaccessible previously; e-BPS provides partial preparation guidance.
- Livestock insurance recommendation: https://kirtipurmun.gov.np/services/pasha-panachha-bma-safarasa?lang=en — search retrieval full document list and published same/next day guidance, Economic Act fee rule; direct open failed. No insurance approval guarantee.
- Ward and municipal charters identified via https://kirtipurmun.gov.np/information-center?lang=en&type=8 and home links: https://kirtipurmun.gov.np/storage/01K56BJS3419K92GDGB7J5G23G.pdf?lang=en and https://kirtipurmun.gov.np/storage/01K56BJHJPQ3MJ0N896PS7WZKV.pdf?lang=en (listed Oct 2024); both direct PDF retrieval attempts failed. No uninspected charter claims used. Economic Act 2083 listed on official index but actual schedule not acquired. Relationship/residence certification, business registration, senior/disability ID issuance, municipal taxes, forms and grievances remain priorities. Remaining three listing-only records: permanent permit, plan amendment, dead animal management. No other locality activated. No deployment.

## Revision 2026-12-10.4 — identity cards, relationship and property tax
Previous revision .3 fully qualified: run 48523312650, Chrome 55/55, Firefox 55/55, Linux WebKit 49/49 (159 total in-page cases), package success, exact tested HTML identity SHA256 61cca39c9a87311503543e7197cc4bc6e8902b67106b0a12c5cdb950b0274fc2, 1,757,070 bytes. Artifact 16394235467, ZIP 969,809 bytes, expires 2026-12-24T10:18:17Z.
New atomic commit 26b615cd59b94ef4940a6ea295e646fce0f181fa: 29 detailed draft guides, three listing-only records, 32 total, eight categories, ten wards. New source class historical_municipal, limited to Kirtipur scope. Historical warnings in guide and checklist; no historical fee amounts or processing times imported. New browser regression covers these warnings and national-ID authorized enrollment/privacy. Source retrieval 2026-12-10:
- National identity card: https://donidcr.gov.np/pages/abboyed-asked-questions--rational-identity-10/ FAQ Q3 and Q6–7, opened cached HTML. Original citizenship and conditional supporting records, official enrollment center; no collection of ID numbers or biometrics. No current appointment, eligibility age or fee claim.
- Senior and disability ID cards: https://kirtipurmun.gov.np/storage/01K56BJHJPQ3MJ0N896PS7WZKV.pdf?lang=ne — citizen charter 2076 BS, pp. 1–2, cached text, corroborating 2078 disclosure at https://kirtipurmun.gov.np/storage/01K567VBZQ1883DN1ZF2BMFWSC.pdf p.28. PDF screenshot attempts failed; source text only. Older branch and preparation items explicitly marked. No current eligibility/classification or charge determination.
- Living and deceased relationship certification: https://kirtipurmun.gov.np/storage/01K55VFN41Z669J4NDA70GP2XV.pdf p.48, historical indexed table rows 34–35, direct open failed. No old fees repeated; no inheritance entitlement determination. 
- Property tax preparation: https://kirtipurmun.gov.np/storage/01K567ZFCTN7GNXCC2WP1R3S12.pdf?lang=ne p.51, historical 2079 disclosure, indexed row 56; PDF screenshot failed. Distinguishes first assessment and repeat payment evidence. No current 2083 amounts, exemptions or penalties.
All historical records need current office confirmation and independent review; exact source year/page details recorded here, guide warning uses broad historical range 2076–2079. Current municipal charter inventory and Economic Act schedule remain unqualified. General business registration/residence certification, forms, grievance and remaining three listing-only records pending. No other locality, deployment, payment or identity-document collection.

## Revision 2026-12-10.5 — residence, business recommendations, land certificates and forms
Previous revision .4 fully qualified: run 48524193916, Chrome 56/56, Firefox 56/56, Linux WebKit 50/50 (162 in-page cases); package success and exact HTML identity SHA256 9fd8f1b37d547230e03c682bff43e0e4bd456ece39a73a19991fccb01f2e257d, 1,777,163 bytes. Artifact 16394231618, ZIP 972,110 bytes, expires 2026-12-24T10:23:16Z.
New atomic commit 1e78658cb1e83b4d25b579d74da4b24d6ab6523a: 37 draft guides, 3 listing-only services, 40 records, 8 categories, 10 wards. Eight historical guides added; current charge and timing unconfirmed. Source retrieval 2026-12-10, based on indexed text; PDF screenshot requests for 2079 pp.30/38 and 2078 p.82 failed. No historical charges imported.
- Temporary and permanent residence: https://kirtipurmun.gov.np/storage/01K567ZFCTN7GNXCC2WP1R3S12.pdf?lang=ne p.30. Conditional renter and employment evidence; no old lease threshold imported.
- Business registration and industry relocation recommendations: same 2079 disclosure p.38. Distinguish recommendation from formal registration/renewal and permissions.
- Business inactivity: same 2079 disclosure p.36. Closure recommendation: https://kirtipurmun.gov.np/storage/01K567VBZQ1883DN1ZF2BMFWSC.pdf p.81. No automatic tax cancellation claim.
- House/road and four-boundary certification: https://kirtipurmun.gov.np/storage/01K55VFN41Z669J4NDA70GP2XV.pdf p.50, indexed historical rows 40–41. No title determination or current rates claimed.
- Forms and grievances: municipality lists Nepali and Nepal Bhasa application formats, including eight identified Nepal Bhasa topics (https://kirtipurmun.gov.np/information-center/napal-bhashhamma-navathanaka-dhacahara). Nepali index https://kirtipurmun.gov.np/information-center/napal-bhashhama-navathanaka-dhacahara identified, direct open failed. General index and national grievance referral also located from municipal website; direct access not confirmed. Five referral links, no replicated/downloaded official form files or grievance submission. Current form version and reuse rights pending. Officials directory opened but relevant filter returned no individual results; no personal official contacts copied.
- Build embeds compact UTF-8 JSON with less-than and U+2028/U+2029 escaping before CSP hashing, retaining 1.8 MB optimized budget. Initial atomic preparation aborted before committing due to unmatched UI marker; corrected before successful commit. New test covers all 37 guides, business distinction and forms referral scope. CI pending until verified. Actual registration, general renewal, business/rental tax calculation and remaining 3 listing-only services need evidence; current economic act and complete inventory unresolved. No deployment or expansion beyond Kirtipur.
