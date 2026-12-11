# Nepal Live — private earthquake adapter

## Source decision (10 December 2026)
USGS Earthquake Hazards Program is a complementary international official scientific source, not Nepal's national warning authority. NEMRC remains the citizen-facing referral. USGS recommends pre-generated GeoJSON feeds for automated displays rather than repeated catalogue queries:
- https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php
- https://earthquake.usgs.gov/fdsnws/event/1/
- https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits

USGS-authored material is generally US public domain, with exceptions for third-party materials; credit requested. The combined event catalogue can include contributions from other networks. This is preliminary rights screening, not approval of every record or permission for public republication. No logos, images, third-party products or raw bulk data republished. A web-retrieved feed sample had an old generation timestamp; no current readings inferred from it.

## Implemented private adapter
`preview/monitoring/usgs_candidate.py` uses the fixed HTTPS M4.5+ past-week GeoJSON endpoint and a rectangular region (26–31°N, 80–89°E). This box includes neighboring countries, not a Nepal national boundary. The magnitude threshold excludes smaller earthquakes. Origin time, update time, generated time and retrieval time are distinct UTC epoch milliseconds. Depth in km, latitude/longitude in decimal degrees, magnitude as reported by the provider. Automatic/reviewed status retained, never a prediction, emergency alert or complete detection guarantee.

One explicit request only; no scheduler, no proxy, no browser network, no paid API. Response cap 4 MiB, 10,000 feature cap, 15-second socket timeout (not a hard end-to-end deadline), no redirects, strict JSON/count/type/time/location/ID validation, duplicate rejection, 15-minute generation freshness threshold. Empty results mean no matching reports in that limited feed, not no earthquakes or safety. Atomically retain the last valid normalized candidate and checksum-addressed raw evidence outside the repository. Expired snapshots cannot be described as current. Publication flag is always false.

Maintainer commands (choose a restricted-access folder outside the repository):
```sh
python3 preview/monitoring/usgs_candidate.py --private-dir "$HOME/janataos-private/earthquakes"
python3 preview/monitoring/usgs_candidate.py --private-dir "$HOME/janataos-private/earthquakes" --fetch
```
Default status-only command makes no network requests. Private directory permissions, retention, cleanup and authorized human access must be managed by operator. No real fetch performed by this development pass, no raw data committed. Synthetic tests run in the package gate. No live-data rendering or publication path exists yet.

## Remaining qualification
Run a supervised actual fetch with current timestamps, verify schema and coverage against NEMRC, review contributor rights and terms, independent hazard reviewer approval, retention and rate/cost policy, UI freshness and failure-state acceptance, explicit founder authorization. Never present missing data as zero, no risk as inferred from an empty feed, or make JanataOS an emergency warning system. Other four Nepal Live feed adapters remain pending. Citizen preview stays referral-only.


## Rights recheck — 2026-12-11
Rechecked official USGS GeoJSON summary usage (https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php) and copyright/data licensing (https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits and https://www.usgs.gov/data-management/data-licensing). Automated use of summary format is intended; USGS-produced material is generally public domain, while third-party and collaborator restrictions may apply. Do not treat this as universal redistribution authorization; keep publication_allowed=false pending contributor-specific and hazard review. No current readings, schedules or public feed enabled.


Actual response smoke candidate: preview/tests/usgs_live_smoke.py and separate one-request workflow. Trigger limited to changes to smoke test/workflow on preview branch; no cron, no secret, no public event data or raw snapshots, temporary restricted runner directory cleaned after execution. Hard 60-second process cap. Success only establishes provider response compatibility and private handling at test time. Publication remains false pending independent rights and hazard-information review. Actual result pending. Official data usage guidance rechecked 2026-12-11; contributor restrictions remain possible.


### Actual one-request smoke result
Workflow https://github.com/sangambaral17/JanataOS/actions/runs/48711285862 at b9c105bc5b7641505b7ce8944597f67d8dbf4d20 completed successfully. Log: actual provider response validated privately; expiry and non-publication enforced; temporary files removed. This resolves actual connectivity/schema smoke at one test time, not availability SLA, ongoing feed qualification, publisher rights, Nepal coverage or hazard-information approval. No actual event values published, no polling schedule enabled.


## Private Kirtipur weather model candidate — 2026-12-11

Provider screening: Open-Meteo forecast API documentation https://open-meteo.com/en/docs and homepage https://open-meteo.com/ describe forecast variables, model-derived current estimates, CC BY 4.0 attribution, and free non-commercial service terms. This is not a DHM station feed, warning or endorsement. Confirm eligibility for the non-commercial endpoint and attribution requirements before any sustained use. No API key, subscription, automatic request or publication enabled.

Implemented `preview/monitoring/weather_candidate.py`. Fixed existing municipal reference coordinate 27.6779 N, 85.2804 E (not user GPS); model grid may differ within a bounded tolerance. One optional explicit HTTPS request, no redirects, 64 KiB response cap, 15-second socket timeout; strict JSON duplicate/constant rejection, unit checks (°C, %, km/h), UTC epoch-seconds valid time, interval, plausible numeric bounds and one-hour maximum age. Valid time is not model issuance time; retrieval time recorded separately. Expired or missing snapshots are not current. Checksum-addressed raw data and atomic last-valid snapshot outside repository, publication_allowed=false, no readings in public app. Operator must restrict access and enforce retention. Default command makes no network request:

```sh
python3 preview/monitoring/weather_candidate.py --private-dir "$HOME/janataos-private/weather"
# Optional manual technical check, only after confirming provider terms:
python3 preview/monitoring/weather_candidate.py --private-dir "$HOME/janataos-private/weather" --fetch
```

Synthetic validation (15 invalid fixtures, freshness, no-network status, retention and expiry) is wired into the normal package gate. Actual response smoke and independent provider/coverage review remain pending. Public Nepal Live continues to link the five official Nepal sources; topic routes and limitations are visible without publishing private values. Weather candidate may require schema adjustments after an actual response; no representation of current weather is made.

### Actual weather-model smoke result — 2026-12-11
One-request run [48743994624](https://github.com/sangambaral17/JanataOS/actions/runs/48743994624) passed at commit `4ed8ae8d1d1299367063c4164d73cd3bb10ac376`. Log confirms actual response normalized, publication disabled and temporary snapshot removed. Non-commercial endpoint terms rechecked at https://open-meteo.com/en/terms and https://open-meteo.com/. Data licence permits reuse with attribution; free API endpoint is non-commercial and no uptime is guaranteed. Actual compatibility at one time is not a production SLA. No public display, polling, or recurring job enabled. Rights/operational review and independent model-use review remain required.
