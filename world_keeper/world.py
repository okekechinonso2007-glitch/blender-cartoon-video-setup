"""Every country, its flag, states and towns. Also draws the map that zooms into the exact place.

find('USA') -> country code        wheel_for('Japan') -> 12 names for the wheel, with Japan among them
"""
import difflib, json, math, os, random
import cairocffi as cairo
from character import HERE, INK, rgba, fill, stroke, ellipse

NICK = {'KOREA': 'kr', 'USA': 'us', 'US': 'us', 'AMERICA': 'us', 'UNITED STATES': 'us', 'UAE': 'ae', 'CZECHIA': 'cz', 'SOUTH SUDAN': 'ss', 'SERBIA': 'rs',
        'TANZANIA': 'tz', 'DR CONGO': 'cd', 'CONGO': 'cg', 'ESWATINI': 'sz', 'NORTH MACEDONIA': 'mk', 'BAHAMAS': 'bs', 'HONG KONG': 'hk',
        'MACAU': 'mo', 'PALESTINE': 'ps', 'GAZA': 'ps', 'TIMOR-LESTE': 'tl', 'TURKIYE': 'tr', 'HOLLAND': 'nl', 'VATICAN CITY': 'va', 'MICRONESIA': 'fm', 'BOSNIA': 'ba'}
SPARE = ['FRANCE', 'JAPAN', 'USA', 'GERMANY', 'PERU', 'CHINA', 'ITALY', 'ENGLAND', 'VIETNAM', 'MEXICO', 'RUSSIA', 'INDIA', 'BRAZIL', 'SPAIN',
         'GREECE', 'IRELAND', 'NORWAY', 'ROMANIA', 'IRAN', 'TURKEY', 'AUSTRALIA', 'CANADA', 'POLAND', 'CHILE', 'INDONESIA', 'SCOTLAND', 'SOUTH KOREA', 'EGYPT']
_index, _maps = {}, {}


def find(name):
    if not _index: _index.update(json.load(open(HERE + '/maps/index.json'))); _index.update(NICK)
    n = name.upper().strip()
    if n in _index: return _index[n]
    near = difflib.get_close_matches(n, _index, 3, .5)
    raise SystemExit(f'No country called "{name}".' + (f' Did you mean {", ".join(near)}?' if near else '') +
                     ' In the United Kingdom use ENGLAND, SCOTLAND, WALES or NORTHERN IRELAND.')


def wheel_for(country, n=12):
    """A fresh mix of countries for each video. The chosen one is always there."""
    me = find(country); r = random.Random(country.upper())
    rest = r.sample([s for s in SPARE if find(s) != me], n - 1); rest.insert(r.randrange(2, n - 1), country.upper()); return rest


def country_map(code):
    if code not in _maps: _maps[code] = json.load(open(f'{HERE}/maps/{code}.json'))
    return _maps[code]


def place(country, state=None, town=None, lat=None, lon=None):
    """Finds the spot. Small places missing from the list need lat and lon."""
    d = country_map(find(country)); got = None; low = lambda s: s.lower().replace(' prefecture', '').strip()
    if state:
        got = next((s for s in d['states'] if low(s[0]) == low(state)), None) or next((s for s in d['states'] if low(state) in low(s[0])), None)
        if not got: raise SystemExit(f'No state "{state}" in {country}. Choose from: ' + ', '.join(sorted(s[0] for s in d['states'])))
    if lat is None and town:
        t = [t for t in d['towns'] if low(t[0]) == low(town)]
        t = [x for x in t if got and low(x[1]) == low(got[0])] or t
        if len(t) != 1: raise SystemExit(f'{"More than one" if t else "No"} town "{town}" in the list. Look up its latitude and longitude and pass lat and lon.')
        lat, lon = t[0][2:]
    if lat is None:
        big = max(got[1], key=len) if got else max((r for s in d['states'] for r in s[1]), key=len)
        lon, lat = (sum(p[i] for p in big) / len(big) for i in (0, 1))
    return {'code': find(country), 'state': got[0] if got else None, 'lat': lat, 'lon': lon}


def _frame_of(d, lat, lon):
    """Box round the part of the country that holds the place, leaving far-away islands out."""
    k = math.cos(math.radians(lat)); boxes = []
    for s in d['states']:
        for r in s[1]:
            xs, ys = [p[0] for p in r], [p[1] for p in r]; boxes.append([min(xs), min(ys), max(xs), max(ys)])
    dist = lambda b: math.hypot(max(b[0] - lon, 0, lon - b[2]) * k, max(b[1] - lat, 0, lat - b[3]))
    b = list(min(boxes, key=dist)); grew = True
    while grew:
        grew = False
        for q in boxes:
            m = .12 * max((b[2] - b[0]) * k, b[3] - b[1], .3)
            if q[0] < b[2] + m / k and q[2] > b[0] - m / k and q[1] < b[3] + m and q[3] > b[1] - m:
                n = [min(b[0], q[0]), min(b[1], q[1]), max(b[2], q[2]), max(b[3], q[3])]
                if n != b: b, grew = n, True
    return b


def draw_map(c, W, H, where, zoom, red=1.0, mid=(540, 1010)):
    """zoom 0 = the whole country, 1 = close on the state. mid = where on the screen the place ends up."""
    d = country_map(where['code']); lat0, lon0 = where['lat'], where['lon']; k = math.cos(math.radians(lat0))
    b = _frame_of(d, lat0, lon0); far = min(W * .86 / max((b[2] - b[0]) * k, .05), H * .56 / max(b[3] - b[1], .05))
    st = next((s for s in d['states'] if s[0] == where['state']), None); near = far * 2.4
    if st:
        r = max(st[1], key=lambda r: max(p[1] for p in r) - min(p[1] for p in r)); ys, xs = [p[1] for p in r], [p[0] for p in r]
        near = min(max(min(W * .9 / max((max(xs) - min(xs)) * k, .02), H * .5 / max(max(ys) - min(ys), .02)), far * 1.5), far * 9)
    sc = far * (near / far) ** zoom; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    f = (1 / far - 1 / sc) / (1 / far - 1 / near) if near != far else 1
    lo, la = cx + (lon0 - cx) * f, cy + (lat0 - cy) * f
    at = lambda x, y: (mid[0] + (x - lo) * k * sc, mid[1] - (y - la) * sc)
    c.set_source_rgba(*rgba('#4d3c26')); c.paint()                              # sea
    r = random.Random(8)
    for i in range(-2, 14):                                                    # old map grid
        g = 10 if sc < 60 else 2 if sc < 300 else .5
        x = at((math.floor(lo / g) + i - 6) * g, 0)[0]; y = at(0, (math.floor(la / g) + i - 6) * g)[1]
        c.move_to(x, 0); c.line_to(x, H); c.move_to(0, y); c.line_to(W, y)
    stroke(c, '#33261a', 2, .7)
    def rings(rs, col, w, ink=INK):
        for q in rs:
            for i, p in enumerate(q): (c.line_to if i else c.move_to)(*at(*p))
            c.close_path()
        if col: c.set_source_rgba(*rgba(col)); c.fill_preserve()
        stroke(c, ink, w)
    names = {d['name'].lower(), 'united kingdom' if where['code'].startswith('gb') else ''}
    for n, rs in json.load(open(HERE + '/countries.json')).items():
        if n.lower() not in names: rings(rs, '#6b563a', 3, '#2a1e14')
    for s in d['states']: rings(s[1], '#ad8f5c', 2.2, '#4a3520')
    if st:
        rings(st[1], '#ad8f5c', 2.2)
        for q in st[1]:
            for i, p in enumerate(q): (c.line_to if i else c.move_to)(*at(*p))
            c.close_path()
        fill(c, '#a3201a', .92 * red)
        rings(st[1], None, 6)
    for _ in range(12): ellipse(c, r.uniform(0, W), r.uniform(0, H), r.uniform(60, 240), r.uniform(40, 170)); fill(c, '#1d120a', .10)
    return at(lon0, lat0)
