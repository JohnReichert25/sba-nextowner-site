# Next Owner (working name) — project notes

Free SBA-readiness check plus cited small-business deal records for individual buyers of owner-run
businesses (roughly under $1M a year in earnings, usually priced under $3M). Mission: help ordinary
people buy and keep owner-run businesses instead of seeing them rolled up.

**Status (Nov 25, 2026):** nationwide deal history live (12 trades, 50 states + DC/PR, SBA data as of 2026-09-30); readiness rules verified against the full SOP 50 10 8.1 text (published Sept 25, 2026; Appendix 15). Earlier status (Oct 28, 2026): parked as a slow weekly build, Sunday sessions. Brand name NOT cleared:
"Bankable" has a live registered mark for small-business lending (Reg. 6604801, word disclaimed);
bankableowner.com was available. Keep a plain descriptive name until a lawyer clears one.

## Live site
- `index.html` (built output, served by GitHub Pages once enabled: Settings > Pages > Branch: main / root)
- Source: `source/site.dc.html` (template + logic). Rebuild: `python3 pipeline/build_site.py`
  (expects paths; adjust the two paths at the top if needed).

## Data sources (all public, all cited on the page)
| Section | Source | File | Refresh |
|---|---|---|---|
| Deal history | SBA 7(a) FOIA, data.sba.gov/dataset/7a-504-foia | `data/sba/<ST>.json` + `index.json` via `python3 pipeline/sba_national.py <dir> 2026-09-30` | quarterly (as-of 2026-09-30) |
| Long-established shops | FL DBPR construction licensee CSV | `data/fl_dbpr_trades.json` via `pipeline/fl_dbpr_extract.py` | monthly |
| For sale now | BizBuySell Insight Report (stats) + links out | hard-coded in source | quarterly |
| Readiness rules | SBA SOP 50 10 8.1 full text (eff. Oct 1, 2026): App. 15 C.2 DSC 1.25 initial acquisition (last FY or 2-yr avg, historical/adjusted); 10% of total project cost, not reducible; seller debt on full standby counts for up to half; independent valuation unless price <= $350K; QoE at >= $3M; $5M max loan; owners must be U.S. citizens/nationals with principal residence in U.S.; seller may stay only as consultant <= 24 months | hard-coded in source | when SBA updates |

Workspace network can't reach data.sba.gov or myfloridalicense.com: John downloads files in Chrome and
attaches them (or they're read from his Downloads folder).

## Key findings so far
- 968 FL plumbing/HVAC (NAICS 238220) 7(a) loans since FY2010; 852 funded; 100 buyouts since 2018
  ("Change of Ownership"); median buyout loan $815,650; 2010–2016 finished loans: 145 of 165 paid in full.
- Lake Area Heating and Air, LLC: $2.4M SBA buyout loan Dec 23, 2024 (Live Oak), LLC formed Sep 2024.
- 2,524 active FL plumbing/HVAC businesses whose license holder was first licensed in 2000 or earlier.

## Rules we hold to
- Every number cited to its source; gaps labeled (Not public / Not reported / Not yet matched / Licensed data).
- Business-level fields only. No owner names, no home addresses. Sole proprietors' names withheld.
- Readiness check runs only in the visitor's browser; nothing collected.
- Never call output a valuation, appraisal or advice. No brokering or success fees.
- More deals does not mean better deals. We are not arbiters of which states are worth showing: every state gets the same treatment, and a state with 2 buyouts and 1 lender shows exactly that.
- States are prioritized by whether an official source exists, never by deal volume. Where a state's records are organized differently (e.g., New York licenses trades by city and county), we present them the way the state keeps them.
- Where a layer isn't available for a state, say plainly why (what the state publishes or doesn't), so the buyer can go to the source.
- Audience: individual buyers of owner-run businesses below private-equity size, building something to keep. We give sourced, traceable data; the buyer decides Plan A, B or C.

## Long-established shops: state source status (checked Dec 19, 2026)
- FL: live (DBPR construction licensee file, original licensure date).
- CA: live (CSLB License Master, issue date; A-class General Engineering firms excluded; sole owners counted, not named).
- TX: TDLR license file has no first-licensed date; built from Comptroller Active Sales Tax Permit Holders (jrea-zgmq: NAICS + outlet first sales date), pulled Dec 21, 2026 via the portal query API (pipeline/tx_sales_tax_extract.py). Sales-tax-permit holders only; first sales date is the current permit holder's; 1961-09-01 means 1961 or earlier.
- OH: OCILB roster has only current-year effective/expiration dates; no first-licensed date.
- NC: plumbing/HVAC and electrical boards offer one-at-a-time lookups only; full rosters need a public records request.
- NY: no statewide trade licensing; built locality by locality. NYC live source: DCWP Issued Licenses (w7w3-xahh), Home Improvement Contractor + Car Wash (car wash licensing began 2017), pipeline/nyc_dcwp_extract.py. NYC DOB plumber/electrician file (t8hj-ruu2) has no issue dates. Next localities: Nassau, Suffolk, Westchester, Rockland, Putnam, etc.

## Quarterly refresh (when SBA posts new FOIA files)
1. Download both 7(a) FOIA CSVs (FY2010-FY2019, FY2020-Present) for the new as-of date.
2. `python3 pipeline/sba_national.py <dir> YYYY-MM-DD`
3. `python3 pipeline/report_build.py` and `python3 pipeline/pages_build.py` (676 state/trade pages + sitemap.xml; pages with <3 buyouts are noindex) (rebuilds the report section: headline numbers, trades, lenders, leaders, risers)
4. `python3 pipeline/build_site.py`, review, commit, push (GitHub Pages serves becomethenextowner.com).

## Weekly roadmap (Sundays)
Done: (1) nationwide deal history; quarterly report section (direction C) with clickable map; top-10 lenders nationwide plus per-state lender view; 676 state-and-trade pages for search (/buyouts/) with sitemap.
Next: Q2–Q3 2026 report as email sign-up incentive; email tool with state/trade preferences + privacy page; weekly license-change alerts (Florida first); Long-established shops beyond Florida (Texas next).
1. Nationwide deal history (all states, from the same SBA files) + state filter.
2. Texas licenses (TDLR) for "Long-established shops."
3. More trades: electrical, roofing, landscaping, etc. (NAICS codes).
4. Next state by whether an official source with a first-licensed date exists (never by buyout volume). Then: Excel download, sample brief, verify SOP against SBA PDF.
