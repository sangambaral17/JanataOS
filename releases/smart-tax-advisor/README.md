# JanataOS – Smart Tax Advisor 2083/84
Release candidate, 18 December 2026. Fully static Cloudflare Pages overlay, no account, database, paid API, analytics or salary transmission. The previous 87-file deployment package is the build input; only tax page, launch metadata, release notes and integrity assets change. Source lives under releases/smart-tax-advisor in the repository because the older preview shell is not identical to the founder's manually deployed pilot. Do not merge/deploy until browser and Nepal CA review are complete.

## Reproduce
Extract the previous JanataOS-Cloudflare-Salary-Tax-2083-84.zip and the current candidate using the directory names in the tests. From repository overlay folder:
```
python build-advisor.py JanataOS-Cloudflare-Salary-Tax-2083-84.zip tax/index.html JanataOS-Cloudflare-Smart-Tax-Advisor-Final-2083-84.zip
mkdir -p advisor
unzip -o JanataOS-Cloudflare-Smart-Tax-Advisor-Final-2083-84.zip -d advisor
node test-advisor.cjs
node test-advisor-ui.cjs
python validate-advisor.py
```
## Legal source register (reviewed 18 Dec 2026)
- Enacted Finance Act 2083 amending Income Tax Act: IRD https://ird.gov.np/content/13609/ — Schedule 1 first NPR 1m at 1% (eligible exemption), next 500k 10%, next 1m 20%, next 1.5m 27%, excess 29%. Both ordinary resident individual and couple thresholds unified. 40k life, 20k health, 10k home insurance, eligible tuition 25% up to 25k, disability 500k, ordinary donations 5% of statutory adjusted taxable income capped at 300k.
- IRD 16th rules amendments https://www.ird.gov.np/public/pdf/1091245568.pdf — Rule 21 combined approved retirement deduction: actual, one-third assessable income or 500k, lowest; Rule 17 medical credit ceiling NPR 1,500. Income Tax Act section 51 (older English consolidation https://ird.gov.np/public/pdf/255574382.pdf): 15% eligible medical expenses, subject to statutory conditions. Carry-forward not automated; use confirmed credit only, without duplicate claims.
- SSF official scheme presentation https://ssf.gov.np/images/page_content/16505275768199_SSF_Schemes_np.pdf — employee 11%, employer 20%, based on basic remuneration. EPF modeled 10% employee/10% employer; optional 8.33% gratuity where separate approved arrangement applies. Labour Act festival allowance one month's basic prorated for less than one year; actual annual bonus total entered separately. This is an indicative check, not proof of employer compliance. Do not switch away from mandatory scheme.
- Citizen Investment Trust scheme https://www.nlk.org.np/program/retirement-fund-KBB — approved scheme eligibility and withdrawal conditions matter. Computed maximum is tax-deductible room, not an account contribution limit. Confirm eligibility and actual remittance with scheme/payroll.
- Remote-area categories, women employment-only rebate and disability relief are conditional. Other confirmed deductions/credits support individually verified statutory relief; foreign diplomatic, special pension, foreign tax credit, medical carry-forward, special donation and mixed income are not autonomously certified. Ordinary donation requires user/CA-confirmed adjusted taxable base.
- Extra CIT optimization is conditional on eligibility. First-band exclusion is an explicit eligibility checkbox, never automatic for EPF/CIT/SSF forecast. Budget is a user-supplied surplus after essentials; contribution is constrained by available annual payroll cash, budget and tax-effective minimum. Exact final installment may vary to preserve cap. All amounts are estimated in integer paisa and slab taxes rounded to paisa. A near-boundary tax can round to zero; this is not a statutory exemption.

## QA performed
- 6,092 engine assertions including deterministic independent reference formula, 1,000 scenarios, marginal boundaries, contribution cap, minimal useful CIT, budget, medical/donation caps, negative cash, Nepali digits.
- 21 simulated DOM assertions, not real browser rendering.
- 73 HTML pages served and compared byte-for-byte; 15 executable inline script syntax/checksum validations; 711 local links/assets; 83 verification hashes and 81 offline hashes.
- 87 previous files preserved, only 5 modified. No deploy performed. Browser/mobile/print visual, actual Cloudflare service-worker update and independent licensed CA review are release gates. No claim of independently certified legal completeness.

## Release hardening – second pass
- Donation ceiling recalculated when additional retirement contributions reduce the confirmed adjusted income; the extra-CIT optimizer uses the revised taxable base. Ordinary donation base still requires accountant/payroll confirmation.
- Current/budget/theoretical lowest-tax comparison displays additional contribution, tax and cash. Exact paisa installments sum to the plan without exceeding the entered monthly budget. TDS catch-up uses the entered remaining months; it is an estimate, not a mandated monthly remittance schedule.
- Explicit print input summary, deduction ledger, zero allowance compliance warning, more precise validation help. No financial data is stored or transmitted; print output is voluntary.
- 8,497 engine assertions, 21 simulated DOM checks, 73 pages, 711 static links, 164 offline/verification digests. Full ZIP has 87 files.
- Official enactment landing https://ird.gov.np/content/13566/economic-bill--2083/ and consolidated rules https://ird.gov.np/content/13662/fskkahfkhsfjhjk/.
- Browser test: `npm install --no-save playwright@1.62.1 && npx playwright install chromium && node test-advisor-browser.cjs advisor`. This checks real mobile/desktop, both languages, CSS overflow, PDF, privacy, invalid states, and in the full package, navigation. Local runner Chromium binary is missing, so no real browser pass is claimed yet. CI workflow provided for free standard runners on public repository. Independent licensed CA review and live Cloudflare verification still required.
