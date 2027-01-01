"""Builds flags/ (every country's flag) and maps/ (every country's states and towns).

python3 make_world.py FLAG_ICONS_PACKAGE ADMIN1.zip PLACES.zip
Sources: flag-icons (MIT licence) and Natural Earth 1:10m (public domain). Only needed once; the results are saved.
"""
import json, math, os, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
import cairosvg, cv2, numpy as np, shapefile

HERE = os.path.dirname(os.path.abspath(__file__)); pkg, adm, plc = sys.argv[1:4]
plain = lambda s: ''.join(c for c in unicodedata.normalize('NFKD', s or '') if not unicodedata.combining(c))
UK = {'England': 'gb-eng', 'Scotland': 'gb-sct', 'Wales': 'gb-wls', 'Northern Ireland': 'gb-nir'}


def flag_png(a):
    cairosvg.svg2png(url=a[0], write_to=a[1], output_width=360, output_height=270)


if __name__ == '__main__':
    os.makedirs(HERE + '/flags', exist_ok=True); os.makedirs(HERE + '/maps', exist_ok=True)
    R = shapefile.Reader(adm, encoding='utf-8'); lands = {}
    for sr in R.iterShapeRecords(fields=['name', 'name_en', 'admin', 'geonunit', 'iso_a2']):
        r = sr.record; uk = r['geonunit'] in UK
        code = UK.get(r['geonunit']) if uk else (r['iso_a2'] or '').lower()
        code = {'-1': '', '-99': ''}.get(code, code) or {'Kosovo': 'xk', 'Somaliland': 'so', 'Northern Cyprus': 'cy'}.get(r['admin'], '')
        if not os.path.exists(f'{pkg}/flags/4x3/{code}.svg'): continue
        d = lands.setdefault(code, {'name': r['geonunit'] if uk else r['admin'], 'states': [], 'towns': []})
        pts = np.array(sr.shape.points, np.float32); parts = list(sr.shape.parts) + [len(pts)]
        d['states'].append([plain(r['name_en'] or r['name'] or ''), [pts[a:b] for a, b in zip(parts, parts[1:])]])
    for d in lands.values():
        allp = np.vstack([q for s in d['states'] for q in s[1]]); span = np.ptp(np.percentile(allp, [3, 97], axis=0), axis=0).max()
        eps = max(.002, float(span) / 900)
        for s in d['states']:
            big = max((cv2.contourArea(q) for q in s[1]), default=0); out = []
            for q in s[1]:
                if cv2.contourArea(q) < max(big * .002, 0) and big > 0: continue
                k = cv2.approxPolyDP(q.reshape(-1, 1, 2), eps, True).reshape(-1, 2)
                if len(k) > 2: out.append([[round(float(x), 3), round(float(y), 3)] for x, y in k])
            s[1] = out
    byname = {plain(d['name']).lower(): c for c, d in lands.items()}
    for r in shapefile.Reader(plc, encoding='utf-8').iterRecords():
        c = (r['ISO_A2'] or '').lower()
        if c == 'gb': c = UK.get(r['ADM1NAME'] if r['ADM1NAME'] in UK else 'England')
        c = c if c in lands else byname.get(plain(r['ADM0NAME']).lower())
        if c: lands[c]['towns'].append([plain(r['NAME']), plain(r['ADM1NAME']), round(r['LATITUDE'], 3), round(r['LONGITUDE'], 3)])
    index = {}
    for c, d in sorted(lands.items()):
        json.dump(d, open(f'{HERE}/maps/{c}.json', 'w'), separators=(',', ':')); index[plain(d['name']).upper()] = c
    json.dump(index, open(HERE + '/maps/index.json', 'w'), indent=0)
    with ProcessPoolExecutor(4) as ex: list(ex.map(flag_png, [(f'{pkg}/flags/4x3/{c}.svg', f'{HERE}/flags/{c}.png') for c in lands]))
    open(HERE + '/flags/LICENSE.txt', 'w').write('Flags from flag-icons (github.com/lipis/flag-icons)\n\n' + open(pkg + '/LICENSE').read())
    print(len(lands), 'countries')
