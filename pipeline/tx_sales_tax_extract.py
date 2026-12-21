"""Texas long-established shops from the Comptroller's Active Sales Tax Permit Holders file.

Source: Texas Comptroller of Public Accounts, Active Sales Tax Permit Holders (data.texas.gov, dataset jrea-zgmq).
Pulled with the portal's own query API for our 12 trades' NAICS codes:
  rows = outlets whose Outlet First Sales Date is 2000-12-31 or earlier
  all  = counts of every active outlet in those NAICS codes by organization type

Usage: python3 pipeline/tx_sales_tax_extract.py tx_sales_tax_trades.json

Writes data/tx_long.json. Sole-owner outlets (organization type IS) are counted but not named.
Only businesses that hold a Texas sales tax permit appear; many service trades do not need one.
"""
import json, sys, collections
sys.path.insert(0, 'pipeline')
from tx_counties import TX_COUNTIES

TRADES = {'238220': 'Plumbing & HVAC', '238210': 'Electrical', '238160': 'Roofing', '238320': 'Painting',
          '238330': 'Flooring', '238910': 'Excavation & site prep', '561730': 'Landscaping', '561710': 'Pest control',
          '561720': 'Janitorial', '811111': 'Auto repair', '811121': 'Auto body', '811192': 'Car washes'}


def main(src):
    d = json.load(open(src))
    active, sole_old, named = collections.Counter(), collections.Counter(), []
    for a in d['all']:
        active[TRADES[a['outlet_naics_code']]] += int(a['count'])
    for r in d['rows']:
        t = TRADES[r['outlet_naics_code']]
        if r.get('taxpayer_organization_type') == 'IS':
            sole_old[t] += 1
            continue
        name = (r.get('outlet_name') or r.get('taxpayer_name') or '').strip().title()
        county = TX_COUNTIES.get(int(r.get('outlet_county_code') or 0), '')
        issued = (r.get('outlet_permit_issue_date') or '')[:10]
        named.append([name, t, (r.get('outlet_city') or '').strip().title(), county,
                      r['outlet_first_sales_date'][:10], issued[:4], r.get('taxpayer_number', '')])
    named.sort(key=lambda x: x[4])
    out = {'asof': d['asof'], 'active': dict(active), 'activeAll': sum(active.values()), 'soleOld': dict(sole_old),
           'soleAll': sum(sole_old.values()), 'rows': named}
    json.dump(out, open('data/tx_long.json', 'w'), separators=(',', ':'))
    print(len(named), 'named;', out['soleAll'], 'sole owners withheld;', out['activeAll'], 'active outlets')


if __name__ == '__main__':
    main(sys.argv[1])
