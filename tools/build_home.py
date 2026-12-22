"""Fills the generated parts of index.html (ranking chart, state costs) from data/. Run after data changes."""
import json,re,pathlib
from site_chrome import WAVE_HEAD,WAVE_FOOT
R=pathlib.Path(__file__).resolve().parent.parent
rk=json.loads((R/'data/peo-rankings-2026.json').read_text()); st=json.loads((R/'data/rates-2026.json').read_text())['states']
LO,HI=82,100
pos=lambda v:max(0,(v-LO)/(HI-LO)*100)
def row(r):
    a,b=pos(r['range_low']),pos(r['range_high'])
    return (f'<li><span class="fr-n">{r["rank"]}</span><span class="fr-name">{r["peo"].replace("Oasis, a Paychex company","Oasis (Paychex)")}</span>'
      f'<span class="fr-track" aria-hidden="true"><i style="left:{a:.1f}%;width:{b-a:.1f}%"></i><b style="left:{pos(r["retention_pct"]):.1f}%"></b></span>'
      f'<span class="fr-p">{r["retention_pct"]:.1f}%</span></li>')
rows=rk['rows']; top=''.join(map(row,rows[:8])); big=''.join(row(r) for r in rows if r['peo'].startswith(('Oasis','TriNet','ADP')))
avg=pos(rk['pooled_retention_pct'])
chart=f'<div class="fr-chart" style="--avg:{avg/100:.4f}"><ol class="fr-rows">{top}</ol><p class="fr-sub">And three you may have heard of</p><ol class="fr-rows">{big}</ol></div>'
cells=[]
for k,s in sorted(st.items(),key=lambda x:x[1]['name']):
    rate,base=s.get('sui_new_employer_rate'),s.get('sui_wage_base')
    if rate and base and (R/f'states/{k.lower()}.html').exists():
        cells.append(f'<li><a href="/states/{k.lower()}"><span>{s["name"]}</span><b>${round(rate*base):,}</b></a></li>')
print(len(cells),'states')
p=R/'index.html'; h=p.read_text()
for n,v in(('ranking',chart),('states','<ul class="fs-grid">'+''.join(cells)+'</ul>')):
    h,c=re.subn(rf'(?s)(<!-- home:{n} -->).*?(<!-- /home:{n} -->)',lambda m:m[1]+v+m[2],h); assert c==1,n
waves=iter((WAVE_HEAD,WAVE_FOOT))
h,c=re.subn(r'(?s)<svg class="wv".*?</svg>',lambda m:next(waves),h); assert c==2
adp=next(r['rank'] for r in rows if r['peo'].startswith('ADP')); suf=lambda n:'th' if n%100 in(11,12,13) else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')
for a,b in((r'We tracked [\d,]+ employers',f"We tracked {rk['clients']:,} employers"),(r'On average, [\d.]+% were',f"On average, {rk['pooled_retention_pct']}% were"),(r'ADP TotalSource came \w+ of \d+',f'ADP TotalSource came {adp}{suf(adp)} of {len(rows)}'),(r'See all \d+',f'See all {len(rows)}')):
    h,c=re.subn(a,b,h); assert c==1,a
p.write_text(h)
q=R/'insights.html'; t=q.read_text(); t,c=re.subn(r'\d+ certified PEOs, from',f'{len(rows)} certified PEOs, from',t); assert c==1; q.write_text(t)
