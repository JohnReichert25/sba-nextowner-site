"""California long-established contractor shops from the CSLB Master License File.

Source: California Contractors State License Board, Master List of California Licensed Contractors
(License Master, CSV), https://www.cslb.ca.gov/OnlineServices/DataPortal/ContractorList

Usage: python3 pipeline/ca_cslb_extract.py MasterLicenseData.csv YYYY-MM-DD
  (the date is the "Updated as of" date shown under the download link)

Writes data/ca_long.json: active (status CLEAR, not expired) licenses in our trades, first issued
in 2000 or earlier. Licenses that also hold the A (General Engineering) class are left out: they are
large civil and heavy-construction firms, not owner-run shops. Sole-owner licenses are counted but not named (their business name is usually
the owner's own name). Workers' comp status is reported as filed; HVAC (C-20) and roofing (C-39)
must carry it regardless of employees, so the site never reads it as a headcount for those trades.
"""
import csv, json, sys, collections

TRADES = {'C20': 'HVAC', 'C36': 'Plumbing', 'C10': 'Electrical', 'C39': 'Roofing', 'C33': 'Painting',
          'C15': 'Flooring', 'C27': 'Landscaping', 'C12': 'Excavation & site prep'}
WC = {'Exempt': 'Exempt (no employees declared)', "Workers' Compensation Insurance": 'Carries workers\u2019 comp',
      'Self-Insured': 'Self-insured', 'Leasing Firm, Temp Agency, etc': 'Leased staff',
      'License does not have current W/C': 'None on file', 'Out of State': 'Out of state'}
CUTOFF = '2000-12-31'


def iso(d):
    d = (d or '').strip()
    if not d:
        return ''
    m, dd, y = d.split('/')
    return f'{y}-{m}-{dd}'


def main(src, asof):
    named, active, sole_old, sole_all, excl_a = [], collections.Counter(), collections.Counter(), 0, 0
    active_all = 0
    for r in csv.DictReader(open(src, encoding='latin-1')):
        if (r.get('PrimaryStatus') or '') != 'CLEAR' or iso(r.get('ExpirationDate')) < asof:
            continue
        if (r.get('State') or '').strip() != 'CA':
            continue
        allcls = [x for x in (r.get('Classifications(s)') or '').replace(' ', '').split('|') if x]
        trades = [TRADES[x] for x in allcls if x in TRADES]
        if not trades:
            continue
        issued = iso(r.get('IssueDate'))
        if 'A' in allcls:  # General Engineering: large civil/heavy construction firms, not owner-run shops
            if issued and issued <= CUTOFF:
                excl_a += 1
            continue
        active_all += 1
        for t in trades:
            active[t] += 1
        if not issued or issued > CUTOFF:
            continue
        if (r.get('BusinessType') or '').strip() == 'Sole Owner':
            sole_all += 1
            for t in trades:
                sole_old[t] += 1
            continue
        named.append([(r.get('BusinessName') or '').strip().title(), ', '.join(trades), (r.get('City') or '').strip().title(),
                      (r.get('County') or '').strip(), issued,
                      WC.get((r.get('WorkersCompCoverageType') or '').strip(), 'Not reported'), r['LicenseNo']])
    named.sort(key=lambda x: x[4])
    out = {'asof': asof, 'active': dict(active), 'activeAll': active_all, 'soleOld': dict(sole_old), 'soleAll': sole_all,
           'excludedA': excl_a, 'rows': named}
    json.dump(out, open('data/ca_long.json', 'w'), separators=(',', ':'))
    print(len(named), 'named;', sole_all, 'sole owners withheld;', excl_a, 'General Engineering (A) excluded;', active_all, 'active licenses')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
