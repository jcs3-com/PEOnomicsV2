exec(open('ret.py').read())
import warnings; warnings.filterwarnings('ignore')
SKIP=['SynchronyHR / Employer Advantage','Justworks','OnePoint HRO','ArmHR','InTandem HR','IntelliPro','PrestigePEO']
K=100
rows=[]
for b,r in M.items():
    a,c=lst(f3,p3,r),lst(f4,p4,r); A=a[a['max'].fillna(0)>0]; C=c[c['max'].fillna(0)>0]
    k=int(A.index.isin(C.index).sum()); n=len(A)
    L=[]
    for f in(f3,f4):
        q=plans(f,r); q=q[q.TOT_CONTRIB_AMT.notna()].drop_duplicates(['TOT_CONTRIB_AMT'])
        late=q.FAIL_TRANSMIT_CONTRIB_AMT.where(q.FAIL_TRANSMIT_CONTRIB_IND=='1',0).fillna(0).sum(); L.append((late,q.TOT_CONTRIB_AMT.sum()))
    q=plans(f4,r); main=q.sort_values('TOT_CONTRIB_AMT',ascending=False).head(1)
    s=main.iloc[0]
    rows.append(dict(brand=b,n=n,kept=k,clients24=len(C),late23=L[0][0],con23=L[0][1],late24=L[1][0],con24=L[1][1],op=s.ACCTNT_OPINION_TYPE_CD,st=s.SPONS_DFE_MAIL_US_STATE,city=s.SPONS_DFE_MAIL_US_CITY,addr=s.SPONS_DFE_MAIL_US_ADDRESS1,active=q.TOT_ACTIVE_PARTCP_CNT.sum(),final=s.FINAL_FILING_IND,sp=s.SPONSOR_DFE_NAME))
d=pd.DataFrame(rows); g=d[~d.brand.isin(SKIP)&(d.n>=40)].copy()
pool=g.kept.sum()/g.n.sum()
g['raw']=100*g.kept/g.n; g['adj']=100*(g.kept+K*pool)/(g.n+K)
z=1.96; ph=g.kept/g.n; den=1+z*z/g.n; mid=(ph+z*z/2/g.n)/den; hw=z*np.sqrt(ph*(1-ph)/g.n+z*z/4/g.n**2)/den
g['lo']=100*(mid-hw); g['hi']=100*(mid+hw)
for y in('23','24'): g['b'+y]=1e4*g['late'+y]/g['con'+y]
g['dep']=sum(15*(1-(g['b'+y]/50).clip(upper=1)) for y in('23','24'))
g['score']=70*((g.adj-80)/20).clip(0,1)+g.dep
g=g.sort_values('score',ascending=False).reset_index(drop=True); g['rank']=g.index+1
