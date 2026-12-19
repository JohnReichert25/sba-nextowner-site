"""Static state-and-trade pages for search: /buyouts/, /buyouts/<state>/, /buyouts/<state>/<trade>/.
Built from data/sba/*.json. Also writes sitemap.xml and robots.txt.
Usage: python3 pipeline/pages_build.py"""
import json, glob, os, re, shutil, statistics, collections, html
SITE = 'https://becomethenextowner.com'
IX = json.load(open('data/sba/index.json'))
M = ['January','February','March','April','May','June','July','August','September','October','November','December']
ay, am, ad = IX['asof'].split('-'); ASOF = f'{M[int(am)-1]} {int(ad)}, {ay}'
esc = html.escape
TR_GROUP = lambda t: 'Plumbing & HVAC' if t in ('HVAC', 'Plumbing') else t
slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower().replace('&', 'and')).strip('-')
tl = lambda t: t.lower().replace('hvac', 'HVAC')
money = lambda x: '$' + f'{round(x):,}'
def mk(x): return f'${x/1e6:.1f}M' if x >= 1e6 else f'${x/1000:,.0f}K'
def dt(d): return f'{M[int(d[5:7])-1][:3]} {int(d[8:10])}, {d[:4]}'
CSS = '''<style>:root{--ink:#12262A;--muted:#4A5E62;--line:#D5DFDD;--bg:#F2F5F4;--card:#FFFFFF;--deep:#062A30;--gold:#F2B544}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--ink:#E6EEEC;--muted:#9DB5B5;--line:#1E3A3F;--bg:#0B1A1D;--card:#12262A}}
:root[data-theme="dark"]{--ink:#E6EEEC;--muted:#9DB5B5;--line:#1E3A3F;--bg:#0B1A1D;--card:#12262A}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:Archivo,system-ui,sans-serif;font-variant-numeric:tabular-nums;line-height:1.55}
a{color:#0B5563}@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) a{color:#8FD0D6}}
header{background:var(--deep);color:#fff}.nav{max-width:1100px;margin:0 auto;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.brand{display:flex;gap:10px;align-items:center;color:#fff;text-decoration:none;font-weight:700;font-size:18px}.cta{background:var(--gold);color:var(--deep)!important;text-decoration:none;padding:10px 16px;border-radius:6px;font-weight:700}
main{max-width:1100px;margin:0 auto;padding:24px 16px 48px}h1{font-size:clamp(28px,4vw,40px);line-height:1.1;margin:8px 0 10px}h2{font-size:20px;margin:28px 0 10px}
.crumb{font-size:13px;color:var(--muted)}.lede{font-size:17px;color:var(--muted);max-width:760px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr));gap:12px;margin:18px 0}.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}.stat b{display:block;font-size:26px}.stat span{font-size:13px;color:var(--muted)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px;min-width:640px}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line)}th{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:8px}.grid a{display:flex;justify-content:space-between;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;text-decoration:none;color:var(--ink)}
.note{font-size:13px;color:var(--muted)}.band{background:var(--deep);color:#fff;border-radius:12px;padding:20px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-top:28px}
footer{max-width:1100px;margin:0 auto;padding:0 16px 40px;font-size:13px;color:var(--muted)}</style>'''
ICON = '<svg width="24" height="24" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#0A333A"/><circle cx="23" cy="32" r="11" fill="none" stroke="#F2B544" stroke-width="6"/><path d="M33 32h21M47 32v8M54 32v6" stroke="#F2B544" stroke-width="6" stroke-linecap="round"/></svg>'
def page(path, title, desc, body, noindex=False, crumbs=()):
    url = SITE + path
    cr = ' › '.join(f'<a href="{h}">{esc(t)}</a>' for t, h in crumbs)
    doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#062A30">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;700&display=swap" rel="stylesheet">{CSS}</head>
<body><header><div class="nav"><a class="brand" href="/">{ICON}Become the Next Owner</a><a class="cta" href="/#check">Check my deal</a></div></header>
<main><div class="crumb">{cr}</div>{body}
<div class="band"><span><b style="font-size:18px">Found a business to buy?</b><br><span style="color:#C9D8D6">See if the deal clears the SBA's bar in two minutes. Nothing you enter is saved.</span></span><a class="cta" href="/#check">Check my deal</a></div></main>
<footer>Source: U.S. Small Business Administration, <a href="https://data.sba.gov/dataset/7a-504-foia">7(a) loan data (FOIA)</a>, as of {ASOF}. "Buyout" is SBA's "Change of Ownership" label, recorded from 2018 on. Sole proprietors' names are withheld. Information only; not advice, a valuation or a loan decision. Become the Next Owner, built by John Reichert.<p>Contact: <a href="mailto:hello@becomethenextowner.com">hello@becomethenextowner.com</a> · Support: <a href="mailto:support@becomethenextowner.com">support@becomethenextowner.com</a></p><p>For privacy questions or removal requests, email <a href="mailto:support@becomethenextowner.com">support@becomethenextowner.com</a>.</p></footer></body></html>'''
    d = '.' + path; os.makedirs(d, exist_ok=True); open(d + 'index.html', 'w').write(doc); return url
def yearbars(rows):
    yr = collections.Counter(r[5][:4] for r in rows if r[10] == 'Buyout' and r[11] != 'Canceled')
    ks = [str(y) for y in range(2018, int(ay) + 1)]; mx = max([yr[k] for k in ks] + [1]); w, h = 520, 120; bw = w / len(ks)
    o = [f'<svg viewBox="0 0 {w} {h+24}" width="100%" style="max-width:560px" role="img" aria-label="Buyouts per year">']
    for i, k in enumerate(ks):
        v = yr[k]; bh = v / mx * (h - 20); x = i * bw + bw * .2; ww = bw * .6
        if v: o.append(f'<rect x="{x:.1f}" y="{h-bh:.1f}" width="{ww:.1f}" height="{bh:.1f}" rx="3" fill="{"#F2B544" if k == ay else "#3F7A78"}"><title>{k}: {v}</title></rect><text x="{x+ww/2:.1f}" y="{h-bh-5:.1f}" text-anchor="middle" font-size="11" fill="currentColor">{v}</text>')
        o.append(f'<text x="{x+ww/2:.1f}" y="{h+16}" text-anchor="middle" font-size="11" fill="currentColor" opacity=".7">{k[2:]}{"*" if k == ay else ""}</text>')
    o.append(f'<line x1="0" x2="{w}" y1="{h}" y2="{h}" stroke="currentColor" opacity=".25"/></svg><div class="note">*{ay} through {ASOF}.</div>'); return ''.join(o)
def summarize(rows):
    funded = [r for r in rows if r[11] != 'Canceled']; bo = [r for r in funded if r[10] == 'Buyout']
    res = [r for r in rows if r[11] in ('Paid in full', 'Charged off') and r[5] < '2017-01-01']; co = sum(r[11] == 'Charged off' for r in res)
    lend = collections.Counter(r[7] for r in bo if r[7])
    return dict(funded=funded, bo=bo, res=res, co=co, med=statistics.median(r[6] for r in bo) if bo else 0, lend=lend)
shutil.rmtree('buyouts', ignore_errors=True)
urls = []; nat_tr = collections.defaultdict(lambda: [0, 0]); state_cards = []
for f in sorted(glob.glob('data/sba/*.json')):
    if f.endswith('index.json'): continue
    J = json.load(open(f)); st = J['state']; name = IX['states'][st]['name']; sslug = slug(name); rows = J['rows']
    by = collections.defaultdict(list)
    for r in rows: by[TR_GROUP(r[4])].append(r)
    S = summarize(rows); tcards = []
    for t, trs in sorted(by.items()):
        T = summarize(trs); n = len(T['bo']); nat_tr[t][0] += n
        path = f'/buyouts/{sslug}/{slug(t)}/'
        recent = sorted(T['bo'], key=lambda r: r[5], reverse=True)[:25]
        rec_rows = ''.join(f'<tr><td>{esc(r[0])}</td><td>{esc(r[2])}</td><td>{dt(r[5])}</td><td>{money(r[6])}</td><td>{esc(r[7] or "Not reported")}</td><td>{esc(r[11])}</td></tr>' for r in recent)
        top_l = T['lend'].most_common(5)
        lead = (f'{n} {tl(t)} businesses in {name} were bought with an SBA 7(a) loan between 2018 and {ASOF}, '
                f'with a median buyout loan of {money(T["med"])}.' if n else f'No SBA-financed {tl(t)} buyouts in {name} are on record since 2018, though {len(T["funded"])} other SBA 7(a) loans went to {tl(t)} businesses here since 2010.')
        if top_l: lead += f' The most active buyout lender here is {top_l[0][0]} ({top_l[0][1]}).'
        if T['res']: lead += f' Of {len(T["res"])} loans from 2010 to 2016 that have finished, {len(T["res"]) - T["co"]} were paid in full.'
        body = f'''<h1>SBA-financed {esc(tl(t))} buyouts in {esc(name)}</h1><p class="lede">{esc(lead)}</p>
<div class="stats"><div class="stat"><b>{n}</b><span>buyouts since 2018</span></div><div class="stat"><b>{mk(T["med"]) if n else "None"}</b><span>median buyout loan</span></div><div class="stat"><b>{len(T["funded"]):,}</b><span>funded SBA loans since 2010</span></div><div class="stat"><b>{(str(len(T["res"]) - T["co"]) + " of " + str(len(T["res"]))) if T["res"] else "None yet"}</b><span>finished 2010–2016 loans paid in full</span></div></div>
<div class="card">{yearbars(trs)}</div>
{('<h2>Most active buyout lenders</h2><div class="card"><table><thead><tr><th>Lender</th><th>Buyouts</th></tr></thead><tbody>' + ''.join(f'<tr><td>{esc(l)}</td><td>{c}</td></tr>' for l, c in top_l) + '</tbody></table></div>') if top_l else ''}
{('<h2>Most recent buyouts</h2><div class="card"><table><thead><tr><th>Business</th><th>City</th><th>Approved</th><th>SBA loan</th><th>Lender</th><th>Outcome</th></tr></thead><tbody>' + rec_rows + '</tbody></table></div><p class="note">The loan is what SBA guaranteed, not the sale price, which is not public. Full list, filters and spreadsheet download on the <a href="/#explore">main site</a>.</p>') if recent else ''}
<h2>More in {esc(name)}</h2><div class="grid">''' + ''.join(f'<a href="/buyouts/{sslug}/{slug(o)}/"><span>{esc(o)}</span><b>{sum(1 for r in by[o] if r[10] == "Buyout" and r[11] != "Canceled")}</b></a>' for o in sorted(by) if o != t) + '</div>'
        title = f'{t} buyouts in {name}: SBA loan data | Become the Next Owner'
        desc = f'{n} SBA-financed {tl(t)} buyouts in {name} since 2018, median loan {money(T["med"]) if n else "n/a"}. Lenders, recent deals and outcomes, cited to SBA data.'
        u = page(path, title, desc, body, noindex=(n < 3), crumbs=(('All states', '/buyouts/'), (name, f'/buyouts/{sslug}/')))
        if n >= 3: urls.append(u)
        tcards.append((t, n))
    nb = len(S['bo'])
    body = f'''<h1>SBA-financed small-business buyouts in {esc(name)}</h1><p class="lede">{nb} owner-run businesses in 12 trades were bought with SBA 7(a) loans in {esc(name)} from 2018 through {ASOF}. Median buyout loan: {money(S["med"]) if nb else "n/a"}. Pick a trade for lenders, recent deals and outcomes.</p>
<div class="stats"><div class="stat"><b>{nb}</b><span>buyouts since 2018</span></div><div class="stat"><b>{mk(S["med"]) if nb else "None"}</b><span>median buyout loan</span></div><div class="stat"><b>{len(S["funded"]):,}</b><span>funded SBA loans since 2010</span></div></div>
<div class="card">{yearbars(rows)}</div><h2>By trade</h2><div class="grid">''' + ''.join(f'<a href="/buyouts/{sslug}/{slug(t)}/"><span>{esc(t)}</span><b>{n}</b></a>' for t, n in sorted(tcards, key=lambda x: -x[1])) + '</div>'
    if S['lend']: body += '<h2>Most active buyout lenders</h2><div class="card"><table><thead><tr><th>Lender</th><th>Buyouts</th></tr></thead><tbody>' + ''.join(f'<tr><td>{esc(l)}</td><td>{c}</td></tr>' for l, c in S['lend'].most_common(10)) + '</tbody></table></div>'
    u = page(f'/buyouts/{sslug}/', f'Small-business buyouts in {name}: SBA loan data | Become the Next Owner', f'{nb} SBA-financed buyouts in {name} since 2018 across 12 owner-run trades. Lenders, typical loan sizes and recent deals.', body, noindex=(nb < 3), crumbs=(('All states', '/buyouts/'),))
    if nb >= 3: urls.append(u)
    state_cards.append((name, sslug, nb))
body = f'''<h1>SBA-financed small-business buyouts by state</h1><p class="lede">Every SBA 7(a) buyout in 12 owner-run trades since 2018, through {ASOF}: plumbing and HVAC, electrical, roofing, painting, flooring, excavation, landscaping, pest control, janitorial, auto repair, auto body and car washes.</p>
<div class="grid">''' + ''.join(f'<a href="/buyouts/{s}/"><span>{esc(n)}</span><b>{c}</b></a>' for n, s, c in sorted(state_cards)) + '</div>'
urls.insert(0, page('/buyouts/', 'Small-business buyouts by state: SBA loan data | Become the Next Owner', 'SBA-financed buyouts of owner-run businesses in every state, by trade, with lenders and recent deals. Cited to SBA data.', body, crumbs=(('Home', '/'),)))
urls.insert(0, SITE + '/')
open('sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{IX["asof"]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('pages', sum(1 for _ in glob.glob('buyouts/**/index.html', recursive=True)), 'indexed', len(urls))
