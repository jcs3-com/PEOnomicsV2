import pandas as pd,re,numpy as np
def yr(y):
    d='csv' if y==2024 else 'csv23'
    f=pd.read_csv(f'{d}/f_5500_{y}_latest.csv',dtype=str,encoding='latin1')
    m=pd.read_csv(f'{d}/F_SCH_MEP_{y}_latest.csv',dtype=str)
    p=pd.read_csv(f'{d}/F_SCH_MEP_PART2_{y}_latest.csv',dtype=str)
    h=pd.read_csv(f'{d}/F_SCH_H_{y}_latest.csv',dtype=str,encoding='latin1')
    f=f.merge(m[['ACK_ID','MEP_TYPE_MULTIPLE_EMPLR_PLAN']],on='ACK_ID',how='left').merge(h.drop_duplicates('ACK_ID')[['ACK_ID','TOT_CONTRIB_AMT','PARTICIPANT_CONTRIB_AMT','EMPLR_CONTRIB_INCOME_AMT','TOT_ADMIN_EXPENSES_AMT','FAIL_TRANSMIT_CONTRIB_IND','FAIL_TRANSMIT_CONTRIB_AMT','ACCTNT_OPINION_TYPE_CD','NET_ASSETS_EOY_AMT','LOSS_DISCV_DUR_YEAR_IND','PLAN_INS_FDLTY_BOND_IND','TOT_TRANSFERS_TO_AMT','TOT_TRANSFERS_FROM_AMT']],on='ACK_ID',how='left')
    for c in [c for c in f if c.endswith('_CNT') or c.endswith('_AMT')]: f[c]=pd.to_numeric(f[c],errors='coerce')
    p['ein']=p.MEP_PARTICIPATING_EMPLR_EIN.str.replace(r'\D','',regex=True).str.zfill(9)
    p['bal']=pd.to_numeric(p.MEP_AGGREGATE_ACCOUNT_BALANCE_AMT,errors='coerce')
    return f,p
