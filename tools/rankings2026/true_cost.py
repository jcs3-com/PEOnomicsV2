"""Figures for the True Cost white paper, from data/rates-2026.json. Run from the repo root."""
import json, statistics as S
d = json.load(open('data/rates-2026.json')); f = d['federal']; st = d['states']; m = d['wc_industry_multipliers']
fica = lambda w: min(w, f['fica_ss_wage_base']) * f['fica_ss_rate'] + w * f['fica_medicare_rate']
ui = lambda s, w: min(w, f['futa_wage_base']) * (f['futa_net_rate'] + f['futa_credit_reduction_states'].get(s, 0)) + min(w, st[s]['sui_wage_base']) * st[s]['sui_new_employer_rate']
if __name__ == '__main__':
    for w in (30000, 50000, 100000):
        r = sorted((ui(s, w), s, st[s]['sui_confidence'], st[s]['sui_year']) for s in st)
        print(w, 'FICA', fica(w), 'UI low', [(round(a), *b) for a, *b in r[:4]], 'median', round(S.median(x[0] for x in r)), 'high', [(round(a), *b) for a, *b in r[-5:]])
        hi = [x for x in r if x[2] == 'high' and x[3] == 2026]; print('  high-confidence only', len(hi), [(round(a), b) for a, b, *_ in (hi[0], hi[-1])], round(S.median(x[0] for x in hi)))
    w = 50000; print('WC index low/high', sorted((x['wc_index_per_100'], s) for s, x in st.items())[:2], sorted((x['wc_index_per_100'], s) for s, x in st.items())[-2:])
    H = d['health']['us']; print('health', H['single_employer_share'], H['family_employer_share'], H['enrolled_pct'])
    req = {s: (fica(w) + ui(s, w)) / w * 100 for s in st}; print('taxes % of 50k', min(req.items(), key=lambda x: x[1]), max(req.items(), key=lambda x: x[1]), S.median(req.values()))
    for w in (30000, 50000, 100000): print(w, 'median tax %', round(S.median((fica(w) + ui(s, w)) / w * 100 for s in st), 2))
    for n, t in {'1-49': (28.03, 2.99, 2.35, 2.33, 1.24, .88, 37.82), '50-99': (30.33, 3.15, 3.03, 2.74, 1.30, 1.13, 41.68), '100-499': (33.94, 3.46, 4.05, 3.85, 1.84, 1.64, 48.79), '500+': (44.24, 4.41, 6.55, 6.20, 3.69, 3.24, 68.33), 'all': (33.17, 3.42, 3.73, 3.56, 1.91, 1.59, 47.39)}.items():
        print(n, [round(100 * x / t[0], 1) for x in t[1:6]], 'sum', round(sum(t[:6]), 2), t[6], 'load', round(100 * (t[6] / t[0] - 1), 1))
