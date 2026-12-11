import pandas as pd, json, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
P = {'4403.2300': ('Rundholz Fichte/Tanne', 0.9, 'Fm'), '4407.1200': ('Schnittholz Fichte/Tanne, roh & bearbeitet', 0.52, 'm³')}
G = {('4403.2300', 'E'): ['FR', 'IT', 'AT'], ('4403.2300', 'I'): ['DE'], ('4407.1200', 'E'): ['IT', 'FR', 'DE'], ('4407.1200', 'I'): ['DE', 'AT']}
N = {'FR': 'Frankreich', 'IT': 'Italien', 'AT': 'Österreich', 'DE': 'Deutschland'}
M = ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez']
MF = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
rd = lambda p: pd.read_csv(p, sep=';', dtype={'Tarifnummer8': str})
DF = {'E': rd('data/holz_EXP.csv'), 'I': rd('data/holz_IMP.csv')}
HI = json.load(open('data/hist_4407.json')) if os.path.exists('data/hist_4407.json') else {'E': {}, 'I': {}}
y, m = [int(v) for v in DF['E'][['Jahr', 'Monat']].sort_values(['Jahr', 'Monat']).iloc[-1]]
idx = [(a, b) for a in range(2019, y + 1) for b in range(1, 13) if (2019, 1) <= (a, b) <= (y, m)]
out = {'asof': f'{MF[m-1]} {y}', 'y': y, 'm': m, 'pos': {}}
for tn, (name, f, vu) in P.items():
    o = {'name': name, 'vu': vu, 'pu': 'Fr./' + vu, 'labels': [f'{M[b-1]} {a}' for a, b in idx], 'cty': {}}
    for d in 'EI':
        x = DF[d][DF[d].Tarifnummer8 == tn]
        mo = x.groupby(['Jahr', 'Monat']).agg(t=('Menge_kg', 'sum'), c=('Wert_CHF', 'sum'))
        v, c = [], []
        for a, b in idx:
            h = HI[d].get(f'{a}-{b:02d}') if tn == '4407.1200' and (a, b) not in mo.index else None
            t_ = mo.t.get((a, b), 0) / 1000 if h is None else h[0]
            v.append(t_ / f); c.append(float(mo.c.get((a, b), 0)) if h is None else h[1] * h[0] / f)
        o[d] = {'v': [round(q) for q in v], 'p': [round(cc / q, 1) if q else None for q, cc in zip(v, c)]}
        z = x[(x.Jahr == y) & (x.Monat == m)].copy()
        z['g'] = z.Land_IsoAlpha2.where(z.Land_IsoAlpha2.isin(G[(tn, d)]), 'Andere')
        s = z.groupby('g').Menge_kg.sum() / 1000 / f
        o['cty'][d] = [[N.get(k, k), round(float(s.get(k, 0)))] for k in G[(tn, d)] + ['Andere']]
    out['pos'][tn] = o
html = open('template.html', encoding='utf-8').read().replace('__DATA__', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
open(OUT, 'w', encoding='utf-8').write(html)
print(OUT, len(html))
