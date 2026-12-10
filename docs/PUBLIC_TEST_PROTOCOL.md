# JanataOS public usability testing protocol

Status: pre-publication candidate, not an official government platform. This protocol uses synthetic data only. Citizen access is permanently NPR 0. No signup or central collection.

## Publication gate
1. Verify successful Chromium, Firefox and Linux WebKit acceptance jobs for the same source commit; use the gated JanataOS-Sites-preview artifact from the workflow. Linux WebKit does not establish physical Safari/iOS compatibility. Do not substitute a previous dual-engine artifact for a triple-engine-qualified build without recording the exception.
2. Extract index.html and SHA256SUMS.txt. Verify checksum (Windows PowerShell: `Get-FileHash .\index.html -Algorithm SHA256`; Linux: `sha256sum -c SHA256SUMS.txt`; macOS: `shasum -a 256 -c SHA256SUMS.txt`). Compare against the recorded release hash. Import only index.html into ChatGPT Sites; do not import this protocol, tests, repo credentials or separate font binaries.
3. Confirm the published URL opens in a signed-out private browser. If Sites requests a login, changes processing or blocks downloads, record it and do not advertise anonymous access.
4. Test the hosted version below. Check developer tools: tool inputs, images and feedback must not be transmitted. Host may have access logs; do not claim host anonymity or absence of host telemetry without evidence.
5. Record the exact URL, candidate commit, date, browser/device and outcome in the handoff. Do not purchase services, use another host or merge main without founder authorization.

## Synthetic citizen scenarios
| ID | Task | Expected |
|---|---|---|
| U01 | Open site in private browsing | Nepali first, no signup, NPR 0 and clear unofficial testing label |
| U02 | Search तस्बिर, photo resize, janma darta | Relevant tools or service section; unknown query has empty state |
| U03 | Enter २५०००.५० income and 18000.२५ expense | 7,000.25 balance; language switch retains values |
| U04 | Calculate १२.५% of १००० | 125.00; malformed, negative or excessive inputs flagged |
| U05 | Compare ५०० reference and ७०० quote | 200.00 difference, not proof of fraud or verified fee |
| U06 | Count hello world followed by newline and नेपाल | 3 words, 17 Unicode code points, 2 lines |
| U07 | Compress a synthetic 1600×800 PNG; try a small JPEG and WebP; try an invalid sample file | 1200×600 JPEG at default maximum dimensions for the PNG, valid local downloads for supported formats, understandable rejection for invalid files |
| U08 | Visit service and benefits referrals | Government sites open externally; no invented amounts or eligibility |
| U09 | Prepare and download synthetic feedback | Local UTF-8 text export; no submission; edit/clear invalidates export |
| U10 | Tab through navigation and controls | Visible focus, descriptive names, clear page headings and labels |
| U11 | Check 320px layout, 200% browser zoom, physical low-end Android and iOS | Readable content, no clipped primary controls; record separate results |
| U12 | Use NVDA/VoiceOver/TalkBack where available | Correct primary language, meaningful controls, understandable results |
| U13 | Throttle mobile bandwidth and test offline after loading | Record first-load and usability; no promise of installable offline PWA |
| U14 | Validate privacy | No app data requests, storage of citizen inputs or identifying export fields |

## Voluntary reporting
Ask participants to complete a task without providing real names, addresses, phone numbers, IDs, household accounts, screenshots of documents or sensitive text. Use sample images and fictional financial amounts. Participant feedback is optional. A citizen can export a local text file and choose whether to share it with the organizer. Keep any pilot notes anonymous, aggregate the issues, and avoid collecting participant identity. Do not claim representative user research from small convenience samples.

Record outcome per scenario as PASS / FAIL / BLOCKED / NOT TESTED with browser, approximate viewport and a short non-identifying observation. Physical-device and assistive-technology results are separate from synthetic CI acceptance. Never assert formal accessibility certification from these tests.

## Hosted handoff record

Copy these fields into the engineering handoff after the actual Sites deployment: source commit; workflow run and artifact ID; HTML SHA-256; exact public URL; signed-out access result; hosted privacy/download result; browser/device and accessibility results; observed load time on a throttled or real mobile connection; unresolved defects and publication decision. Do not include participant identity or real tool input values. If the Sites capability is unavailable, record BLOCKED instead of generating a substitute or claiming that a GitHub artifact is a published site.
