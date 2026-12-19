"""Build the quarterly report section (static SVG charts + findings) from data/sba/*.json.
Writes source/report.html, which pipeline/build_site.py injects at <!--REPORT-->.
Usage: python3 pipeline/report_build.py"""
import json, glob, collections, statistics, html
IX = json.load(open('data/sba/index.json'))
yr = collections.Counter(); st = collections.defaultdict(collections.Counter); tr = collections.defaultdict(list); lend = collections.Counter(); lend_st = collections.defaultdict(collections.Counter)
for f in glob.glob('data/sba/*.json'):
    if f.endswith('index.json'): continue
    j = json.load(open(f))
    for r in j['rows']:
        if r[10] == 'Buyout' and r[11] != 'Canceled':
            y = r[5][:4]; yr[y] += 1; st[j['state']][y] += 1
            tr['Plumbing & HVAC' if r[4] in ('HVAC', 'Plumbing') else r[4]].append(r[6])
            if r[7]: lend[r[7]] += 1; lend_st[r[7]][j['state']] += 1
ASOF = IX['asof']; M = ['January','February','March','April','May','June','July','August','September','October','November','December']
ay, am, ad = ASOF.split('-'); ASOF_T = f'{M[int(am)-1]} {int(ad)}, {ay}'; CUR = ay
Q = {'03': 'Q1', '06': 'Q2', '09': 'Q3', '12': 'Q4'}[am]
years = {y: yr[y] for y in sorted(yr) if y >= '2018'}
last_full = str(int(CUR) - 1); prev2 = str(int(CUR) - 3)
total_bo = sum(years.values())
growth = round((years[last_full] - years[prev2]) / years[prev2] * 100)
states_tot = {s: sum(c.values()) for s, c in st.items()}
leaders = sorted(states_tot.items(), key=lambda x: -x[1])[:5]
def win(c, a, b): return sum(c[str(y)] for y in range(a, b + 1))
L = int(last_full)
risers = []
for s, c in st.items():
    a = win(c, L - 3, L - 2); b = win(c, L - 1, L)
    if a >= 20: risers.append((s, round((b - a) / a * 100), a, b))
risers.sort(key=lambda x: -x[1]); risers = risers[:5]
trades = sorted(((t, len(v), statistics.median(v)) for t, v in tr.items()), key=lambda x: -x[1])
lenders = lend.most_common(10); top2 = lenders[0][1] + lenders[1][1]; top2pct = round(top2 / total_bo * 100)
NAME = {k: v['name'] for k, v in IX['states'].items()}
esc = html.escape
def money_k(x): return f'${x/1e6:.1f}M' if x >= 1e6 else f'${x/1000:,.0f}K'
# year chart
def year_svg(w=420, h=130):
    ks = list(years); mx = max(years.values()); bw = w / len(ks)
    o = [f'<svg viewBox="0 0 {w} {h+30}" width="100%" role="img" aria-label="SBA-financed buyouts per year">', f'<line x1="0" x2="{w}" y1="{h}" y2="{h}" stroke="#16505A"/>']
    for i, k in enumerate(ks):
        v = years[k]; bh = v / mx * (h - 24); x = i * bw + bw * .18; ww = bw * .64; col = '#F2B544' if k == CUR else '#2D6A73'
        o.append(f'<path d="M{x:.1f},{h} V{h-bh+4:.1f} q0,-4 4,-4 H{x+ww-4:.1f} q4,0 4,4 V{h} Z" fill="{col}"><title>{k}: {v} buyouts</title></path>')
        if k in (ks[0], last_full, CUR): o.append(f'<text x="{x+ww/2:.1f}" y="{h-bh-7:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#FFFFFF">{v}</text>')
        o.append(f'<text x="{x+ww/2:.1f}" y="{h+18}" text-anchor="middle" font-size="12" fill="#9DB5B5">{k}{"*" if k == CUR else ""}</text>')
    o.append('</svg>'); return ''.join(o)
def trade_svg(w=380):
    mx = trades[0][1]; rh = 28
    o = [f'<svg viewBox="0 0 {w} {rh*len(trades)+4}" width="100%" role="img" aria-label="Buyouts and median buyout loan by trade">']
    for i, (t, n, med) in enumerate(trades):
        y = i * rh; bw = (w - 250) * n / mx
        o.append(f'<text x="0" y="{y+18}" font-size="12.5" fill="#12262A">{esc(t)}</text><rect x="140" y="{y+6}" width="{bw:.1f}" height="15" rx="4" fill="#0F4A50"><title>{esc(t)}: {n:,} buyouts, median loan {money_k(med)}</title></rect><text x="{146+bw:.1f}" y="{y+18}" font-size="12" font-weight="700" fill="#12262A">{n:,}</text><text x="{w}" y="{y+18}" text-anchor="end" font-size="12" fill="#4A5E62">{money_k(med)}</text>')
    o.append('</svg>'); return ''.join(o)
TILE = {'AK':(0,0),'ME':(0,11),'VT':(1,10),'NH':(1,11),'WA':(2,1),'ID':(2,2),'MT':(2,3),'ND':(2,4),'MN':(2,5),'IL':(2,6),'WI':(2,7),'MI':(2,8),'NY':(2,9),'RI':(2,10),'MA':(2,11),'OR':(3,1),'NV':(3,2),'WY':(3,3),'SD':(3,4),'IA':(3,5),'IN':(3,6),'OH':(3,7),'PA':(3,8),'NJ':(3,9),'CT':(3,10),'CA':(4,1),'UT':(4,2),'CO':(4,3),'NE':(4,4),'MO':(4,5),'KY':(4,6),'WV':(4,7),'VA':(4,8),'MD':(4,9),'DE':(4,10),'AZ':(5,2),'NM':(5,3),'KS':(5,4),'AR':(5,5),'TN':(5,6),'NC':(5,7),'SC':(5,8),'DC':(5,9),'OK':(6,4),'LA':(6,5),'MS':(6,6),'AL':(6,7),'GA':(6,8),'HI':(7,0),'TX':(7,4),'FL':(7,9),'PR':(7,11)}
RAMP = ['#E3ECEA', '#B9D0CC', '#7FA8A3', '#3F7A78', '#0F4A50', '#062A30']
def map_svg(w=840):
    mx = max(states_tot.values()); c = w / 12; h = c * 8
    o = [f'<svg viewBox="0 0 {w} {h:.0f}" width="100%" role="group" aria-label="SBA-financed buyouts by state since 2018. Select a state to load its deals.">']
    for k, (r, col) in TILE.items():
        v = states_tot.get(k, 0); i = min(5, int((v / mx) ** .5 * 6)); x = col * c + 3; y = r * c + 3; s = c - 6
        tc = '#FFFFFF' if i >= 3 else '#12262A'
        rise = next((p for (rs, p, a, b) in risers if rs == k), None)
        tip = f'{NAME.get(k, k)}: {v} buyouts since 2018' + (f', up {rise}% recently' if rise else '')
        o.append(f'<g role="button" tabindex="0" aria-label="{esc(tip)}. Load deals" onClick="{{{{mapClick.{k}}}}}" style="cursor: pointer;"><title>{esc(tip)}</title><rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="7" fill="{RAMP[i]}" stroke="{{{{mapStroke.{k}}}}}" stroke-width="4"/><text x="{x+s/2:.1f}" y="{y+s/2-2:.1f}" text-anchor="middle" font-size="{c*.24:.1f}" font-weight="700" fill="{tc}">{k}</text><text x="{x+s/2:.1f}" y="{y+s/2+c*.2:.1f}" text-anchor="middle" font-size="{c*.18:.1f}" fill="{tc}">{v}</text>' + (f'<text x="{x+s-6:.1f}" y="{y+c*.2:.1f}" text-anchor="end" font-size="{c*.18:.1f}" font-weight="700" fill="#F2B544">▲</text>' if rise else '') + '</g>')
    o.append('</svg>'); return ''.join(o)
legend = '<div style="display: flex; align-items: center; gap: 6px; font-size: 12px; color: #4A5E62; flex-wrap: wrap;"><span>Fewer</span>' + ''.join(f'<span style="width: 22px; height: 10px; border-radius: 2px; background: {c}; display: inline-block;"></span>' for c in RAMP) + '<span>More buyouts</span><span style="margin-left: 10px; color: #B07A00; font-weight: 700;">▲ rising fastest</span></div>'
def reach(n):
    k = len(lend_st[n]); top = ', '.join(x for x, _ in lend_st[n].most_common(3))
    return f'Buyouts in {k} states · most in {top}'
lend_rows = ''.join(f'<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px; padding: 8px 0; border-top: 1px solid #E8EEED; font-size: 14px;"><span style="display: flex; flex-direction: column; gap: 2px;"><span>{esc(n)}</span><span style="font-size: 12px; color: #4A5E62;">{reach(n)}</span></span><strong>{c:,}</strong></div>' for n, c in lenders)
lead_txt = ', '.join(NAME[s] for s, _ in leaders[:-1]) + ' and ' + NAME[leaders[-1][0]]
rise_txt = '; '.join(f'{NAME[s]} up {p}%' for s, p, a, b in risers)
top_t, mid_t = trades[0], next(t for t in trades if t[0] == 'Plumbing & HVAC')
big_t = max(trades, key=lambda t: t[2])
card = 'background: #FFFFFF; border: 1px solid #D5DFDD; border-radius: 12px; padding: 22px; display: flex; flex-direction: column; gap: 12px;'
H = f'''<section id="report" style="background: #062A30; color: #FFFFFF;">
<div style="max-width: 1240px; margin: 0 auto; padding: 48px 24px 52px; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr)); gap: 36px; align-items: end;">
<div style="display: flex; flex-direction: column; gap: 14px;">
<span style="font-size: 13px; font-weight: 700; letter-spacing: 0.08em; color: #F2B544;">THE MAIN STREET BUYOUT REPORT · {Q} {ay}</span>
<h1 style="margin: 0; font-weight: 700; font-stretch: 125%; font-size: clamp(36px, 5vw, 58px); line-height: 1.02;">Buyouts are up. Here's what's selling, where, and for how much.</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #C9D8D6; max-width: 600px;">Built from every SBA 7(a) loan to 12 owner-run trades, {total_bo:,} buyouts since 2018. Updated each quarter when the SBA releases new data. Data through {ASOF_T}. Every number cited.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px;"><a href="#check" style="text-decoration: none; background: #F2B544; color: #062A30; padding: 14px 20px; border-radius: 6px; font-weight: 700; font-size: 16px; min-height: 44px; box-sizing: border-box; display: inline-flex; align-items: center;">Check my deal</a><a href="#map" style="text-decoration: none; border: 1px solid #5F8A8F; color: #FFFFFF; padding: 14px 20px; border-radius: 6px; font-weight: 600; font-size: 16px; min-height: 44px; box-sizing: border-box; display: inline-flex; align-items: center;">Find my state</a></div>
<a href="#signup" style="color: #F2B544; font-weight: 600; font-size: 15px; text-decoration: underline; text-underline-offset: 3px;">Get this report free each quarter by email</a>
</div>
<div style="border: 1px solid #16505A; border-radius: 14px; padding: 22px; display: flex; flex-direction: column; gap: 6px;">
<span style="font-size: clamp(56px, 8vw, 84px); font-weight: 700; font-stretch: 118%; color: #F2B544; line-height: 1;">{years[last_full]}</span>
<span style="font-size: 16px; line-height: 1.5;">SBA-financed buyouts in {last_full}, the most since the SBA began labeling buyouts in 2018. Up {growth}% from {prev2}, and {CUR} is on pace for more.</span>
{year_svg()}
<span style="font-size: 12px; color: #9DB5B5;">*{CUR} through {ASOF_T}.</span>
</div>
</div>
</section>
<section style="padding: 28px 24px 0;">
<div style="max-width: 1240px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(360px, 100%), 1fr)); gap: 18px;">
<div style="{card}"><h2 style="margin: 0; font-size: 22px; font-weight: 700; font-stretch: 115%; line-height: 1.2;">{esc(top_t[0])} leads. {esc(mid_t[0])} deals run bigger.</h2><p style="margin: 0; font-size: 14px; line-height: 1.55; color: #4A5E62;">{esc(top_t[0])} had the most buyouts ({top_t[1]:,}). {esc(mid_t[0])} deals ran bigger, with a median loan of {money_k(mid_t[2])} vs {money_k(top_t[2])}. {esc(big_t[0])} carry the largest loans ({money_k(big_t[2])} median).</p><div style="display: flex; justify-content: space-between; font-size: 11px; font-weight: 700; letter-spacing: 0.06em; color: #4A5E62;"><span>BUYOUTS SINCE 2018</span><span>MEDIAN LOAN</span></div>{trade_svg()}</div>
<div style="{card}"><h2 style="margin: 0; font-size: 22px; font-weight: 700; font-stretch: 115%; line-height: 1.2;">Two lenders do about {"a fifth" if 18 <= top2pct <= 22 else str(top2pct) + "%"} of all buyouts.</h2><p style="margin: 0; font-size: 14px; line-height: 1.55; color: #4A5E62;">{esc(lenders[0][0])} financed {lenders[0][1]:,} and {esc(lenders[1][0])} {lenders[1][1]:,}. Some made buyout loans in 40-plus states; others focus on a handful. Know who says yes to deals like yours before you call.</p><div style="display: flex; gap: 6px; flex-wrap: wrap;" role="tablist" aria-label="Lender list"><button type="button" role="tab" aria-selected="{{{{lvNatSel}}}}" onClick="{{{{lvNat}}}}" style="{{{{lvNatStyle}}}}">Nationwide</button><button type="button" role="tab" aria-selected="{{{{lvStSel}}}}" onClick="{{{{lvSt}}}}" style="{{{{lvStStyle}}}}">{{{{lvStLabel}}}}</button></div>
<template data-sc="if" value="{{{{lvIsNat}}}}"><div style="font-size: 11px; font-weight: 700; letter-spacing: 0.06em; color: #4A5E62;">TOP 10 BUYOUT LENDERS NATIONWIDE SINCE 2018 · BUYOUTS FINANCED</div><div>{lend_rows}</div></template>
<template data-sc="if" value="{{{{lvIsSt}}}}"><div style="font-size: 11px; font-weight: 700; letter-spacing: 0.06em; color: #4A5E62;">{{{{lvStTitle}}}}</div><div><template data-sc="for" list="{{{{lvRows}}}}" as="lr"><div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px; padding: 8px 0; border-top: 1px solid #E8EEED; font-size: 14px;"><span style="display: flex; flex-direction: column; gap: 2px;"><span>{{{{lr.name}}}}</span><span style="font-size: 12px; color: #4A5E62;">{{{{lr.sub}}}}</span></span><strong>{{{{lr.n}}}}</strong></div></template></div><span style="font-size: 12px; color: #4A5E62;">{{{{lvNote}}}}</span></template></div>
</div>
</section>
<section id="map" style="padding: 18px 24px 0;">
<div style="max-width: 1240px; margin: 0 auto; {card}">
<div style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; align-items: flex-end;"><h2 style="margin: 0; font-size: 22px; font-weight: 700; font-stretch: 115%; line-height: 1.2;">{lead_txt} lead. Others are rising fast.</h2>{legend}</div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); gap: 12px;">
<p style="margin: 0; font-size: 14px; line-height: 1.55; color: #4A5E62;"><strong style="color: #12262A;">Where deals happen:</strong> {lead_txt} have the most SBA-financed buyouts since 2018.</p>
<p style="margin: 0; font-size: 14px; line-height: 1.55; color: #4A5E62;"><strong style="color: #12262A;">Where it's changing:</strong> comparing {L-1}–{str(L)[2:]} with {L-3}–{str(L-2)[2:]}, {rise_txt}.</p>
</div>
<div style="max-width: 980px; width: 100%; margin: 0 auto;">{map_svg()}</div>
<span style="font-size: 13px; color: #4A5E62;">Select a state to load its deals below. {{{{mapNote}}}} Or <a href="/buyouts/">browse every state and trade</a>.</span>
</div>
</section>
'''
open('source/report.html', 'w').write(H)
print('report built', Q, ay, years[last_full], growth, leaders, risers, top2pct)
