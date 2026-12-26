"""New York City long-established shops from the NYC Department of Consumer and Worker Protection (DCWP).

Source: NYC Open Data, "Issued Licenses" (DCWP), dataset w7w3-xahh. Pulled with the portal's query API:
active licenses in the business categories Home Improvement Contractor and Car Wash.

New York State does not license plumbing, HVAC or electrical contractors statewide; New York City's own
records are used here. DCWP's Home Improvement Contractor license is the city's category for residential
repair and remodeling work (roofing, painting, flooring and similar). Car wash licensing began in 2017.

Usage: python3 pipeline/nyc_dcwp_extract.py nyc_dcwp_trades.json
Writes data/ny_long.json. Licenses held in a person's own name ("LAST, FIRST") are shown by their trade
(DBA) name if they have one, otherwise counted but not named. 1900-12-31 is a placeholder date in the city's
file and is treated as not recorded.
"""
import json, re, sys, collections

CAT = {'Home Improvement Contractor': 'Home improvement contractor', 'Car Wash': 'Car wash'}
BORO = {'Manhattan': 'New York (Manhattan)', 'Brooklyn': 'Kings (Brooklyn)', 'Bronx': 'Bronx', 'Queens': 'Queens',
        'Staten Island': 'Richmond (Staten Island)'}
CORP = re.compile(r'\b(INC|INCORPORATED|LLC|L\.L\.C|CORP|CORPORATION|CO|COMPANY|LTD|LP|LLP|PC|PLLC|ENTERPRISES|GROUP)\b\.?', re.I)
PERSON = re.compile(r"^[A-Z'\-\. ]+,\s*[A-Z'\-\. ]+$", re.I)
CUTOFF = '2000-12-31'


def main(src):
    d = json.load(open(src))
    active, sole_old, named, no_date = collections.Counter(), collections.Counter(), [], 0
    for r in d['rows']:
        boro = BORO.get(r.get('address_borough') or '')
        if not boro:
            continue  # outside the five boroughs or not recorded
        t = CAT[r['business_category']]
        active[t] += 1
        dt = (r.get('license_creation_date') or '')[:10]
        if not dt or dt.startswith('1900'):
            if dt.startswith('1900'):
                no_date += 1
            continue
        if dt > CUTOFF:
            continue
        name = (r.get('business_name') or '').strip()
        dba = (r.get('dba_trade_name') or '').strip()
        if (PERSON.match(name) or ',' in name) and not CORP.search(name):
            if not dba:
                sole_old[t] += 1
                continue
            name = dba
        named.append([re.sub(r'\s+', ' ', name).title(), t, (r.get('address_city') or '').strip().title(), boro, dt,
                      (r.get('lic_expir_dd') or '')[:4], r.get('license_nbr', '')])
    named.sort(key=lambda x: x[4])
    out = {'asof': d['asof'], 'active': dict(active), 'activeAll': sum(active.values()), 'soleOld': dict(sole_old),
           'soleAll': sum(sole_old.values()), 'noDate': no_date, 'rows': named}
    json.dump(out, open('data/ny_long.json', 'w'), separators=(',', ':'))
    print(len(named), 'named;', out['soleAll'], 'withheld;', no_date, 'no date;', out['activeAll'], 'active in five boroughs', dict(active))


if __name__ == '__main__':
    main(sys.argv[1])
