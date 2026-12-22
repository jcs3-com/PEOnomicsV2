"""Runs final.py and writes data/peo-rankings-2026.{json,csv}. Run from the folder holding D.pkl (see README): python3 <repo>/tools/rankings2026/export.py
XcelHR note: certified as Alabama Staff, Inc. (dba XcelHR per the NY PEO registry); its plan sponsor is XMT Services, Inc., same Rockville address."""
import contextlib,io,json,pathlib,shutil
H=pathlib.Path(__file__).resolve().parent; R=H.parent.parent
shutil.copy(H/'ret.py','ret.py')
with contextlib.redirect_stdout(io.StringIO()): exec((H/'final.py').read_text())
P=R/'data/peo-rankings-2026.json'; old=json.loads(P.read_text())
pc=lambda r,y:round(float(100*r['late'+y]/r['con'+y]),2)
rows=[]
for _,r in g.iterrows():
    lo,hi=float(r.lo),float(r.hi); avg=100*pool
    rows.append(dict(rank=int(r['rank']),peo=r.brand,plan_state=r.st,clients_2023=int(r.n),clients_kept=int(r.kept),retention_pct=round(float(r.raw),1),range_low=round(lo,1),range_high=round(hi,1),
      tier='above' if lo>avg else 'below' if hi<avg else 'in line',late_2023_pct=pc(r,'23'),late_2024_pct=pc(r,'24'),score=round(float(r.score),1)))
new=dict(old,pooled_retention_pct=round(100*float(pool),1),clients=int(g.n.sum()),kept=int(g.kept.sum()),rows=rows)
for o in old['rows']:
    n=next(x for x in rows if x['peo']==o['peo'])
    d={k:(o[k],n[k]) for k in o if o[k]!=n[k] and k not in('rank','score')}
    if d: print('CHANGED',o['peo'],d)
P.write_text(json.dumps(new,indent=1)+'\n')
(R/'data/peo-rankings-2026.csv').write_text('\n'.join([','.join(rows[0])]+[','.join(f'"{v}"' if ',' in str(v) else str(v) for v in x.values()) for x in rows])+'\n')
for x in rows[12:18]: print(x['rank'],x['peo'],x['retention_pct'],x['score'])
print(new['clients'],new['kept'],new['pooled_retention_pct'],len(rows),[(x['rank'],x['peo']) for x in rows if x['peo'][:3] in('TriN'[:3],'ADP','Oas')])
