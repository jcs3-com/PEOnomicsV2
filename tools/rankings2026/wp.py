exec(open('final.py').read())
z=lambda s:s.dropna().str.replace(r'\D','',regex=True).str.zfill(9)
sf=pd.read_csv('csv/f_5500_sf_2024_latest.csv',dtype=str,encoding='latin1',usecols=['ACK_ID','SF_SPONS_EIN','SF_TYPE_PENSION_BNFT_CODE'])
own=set(z(sf[sf.SF_TYPE_PENSION_BNFT_CODE.notna()].SF_SPONS_EIN))|set(z(f4[f4.TYPE_PENSION_BNFT_CODE.notna()].SPONS_DFE_EIN))
NA=('5613','5412','5419','5614','5611','8130','5242','8129','5416')
gmap={}
for b,r in M.items():
    for f in(f3,f4):
        for e in plans(f,r).SPONS_DFE_EIN: gmap[e]=b
def plan10(f,p):
    q=f[(f.MEP_TYPE_MULTIPLE_EMPLR_PLAN=='2')&f.BUSINESS_CODE.str.startswith(NA,na=False)]
    n=p[p.ACK_ID.isin(q.ACK_ID)&(p.bal>0)].groupby('ACK_ID').ein.nunique(); return q[q.ACK_ID.isin(n[n>=10].index)]
a,b=plan10(f3,p3),plan10(f4,p4)
def L(f,p,q):
    x=p[p.ACK_ID.isin(q.ACK_ID)&p.ein.notna()&(p.ein!='000000000')&(p.bal>0)].merge(f[['ACK_ID','SPONS_DFE_EIN','SPONSOR_DFE_NAME']],on='ACK_ID'); x['g']=x.SPONS_DFE_EIN.map(lambda e:gmap.get(e,e)); return x
A,B=L(f3,p3,a),L(f4,p4,b)
A=A.sort_values('bal',ascending=False).drop_duplicates(['ein','g'])
both=set(A.g)&set(B.g)-{'Justworks'}
ng=A.g.nunique(); A=A[A.g.isin(both)]
pair=set(zip(B.ein,B.g)); allB=set(B.ein)
A['kept']=[(e,s) in pair for e,s in zip(A.ein,A.g)]
