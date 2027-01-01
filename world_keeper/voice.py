"""Finds when each word is spoken, so captions, pictures and sounds follow the owner's voice.

It knows the script already, so it only has to line the words up. It uses pocketsphinx (small, works offline).
If that is missing or gets lost, it falls back to the pauses in the recording, which is less exact.
"""
import re, subprocess, wave
import numpy as np

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()


def number(n, year=False):
    if year and 1100 <= n < 2000 or year and 2010 <= n < 2100:
        a, b = divmod(n, 100); return number(a) + (['hundred'] if b == 0 else (['oh'] if b < 10 else []) + number(b))
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], 'hundred'] + (number(n % 100) if n % 100 else [])
    if n < 10 ** 6: return number(n // 1000) + ['thousand'] + (number(n % 1000) if n % 1000 else [])
    return number(n // 10 ** 6) + ['million'] + (number(n % 10 ** 6) if n % 10 ** 6 else [])


def shown(line): return re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', line)
def aloud(line):
    """The line as the voice should read it: no stars or slashes, years and numbers in words."""
    s = re.sub(r'\{[^|}]*\|([^}]*)\}', r'\1', line).replace('*', '').replace('/', ' '); s = re.sub(r'(?<=\d),(?=\d{3})', '', s)
    s = re.sub(r'\d+', lambda m: ' '.join(number(int(m[0]), len(m[0]) == 4)), s); s = re.sub(r'\s+', ' ', s).strip(); return re.sub(r'(^|[.!?] )([a-z])', lambda m: m[1] + m[2].upper(), s)
def words(text): return [w for w in re.sub(r"[^a-z' ]", ' ', aloud(text).lower().replace('\u2019', "'")).split() if re.search('[a-z]', w)]


def _sound_out(w):
    """A rough guess at how a name sounds, for names that are in no dictionary."""
    two = dict(ch='CH', sh='SH', th='TH', ph='F', ck='K', ng='NG', ee='IY', ea='IY', oo='UW', ou='AW', ow='OW', ai='EY', ay='EY', oa='OW', ts='T S', qu='K W', wh='W', kh='K', zh='ZH')
    one = dict(a='AA', b='B', c='K', d='D', e='EH', f='F', g='G', h='HH', i='IY', j='JH', k='K', l='L', m='M', n='N', o='OW', p='P', q='K', r='R', s='S', t='T', u='UW', v='V', w='W', x='K S', y='IY', z='Z')
    out, i = [], 0; w = w.replace("'", '')
    while i < len(w):
        if w[i:i + 2] in two: out.append(two[w[i:i + 2]]); i += 2
        else:
            if not (i and w[i] == w[i - 1]): out.append(one.get(w[i], 'AH'))
            i += 1
    return ' '.join(out)


def samples(ff, path, rate):
    r = subprocess.run([ff, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(rate), '-f', 's16le', '-'], capture_output=True)
    if r.returncode or not r.stdout: raise SystemExit('I could not open that sound file: ' + r.stderr.decode()[-300:])
    return np.frombuffer(r.stdout, '<i2')


def loud(a, rate, step=.01):
    n = int(rate * step); b = a[:len(a) // n * n].reshape(-1, n).astype(np.float32); return np.sqrt((b ** 2).mean(1)) + 1


def _match(a16, flat):
    from pocketsphinx import Decoder
    d = Decoder(samprate=16000, lm=None, loglevel='FATAL', beam=1e-120, wbeam=1e-100, pbeam=1e-120)
    for w in sorted(set(flat)):
        if d.lookup_word(w) is None: d.add_word(w, _sound_out(w), True)
    d.set_align_text(' '.join(flat)); d.start_utt(); d.process_raw(a16.tobytes(), full_utt=True); d.end_utt()
    got = [(re.sub(r'\(\d+\)$', '', s.word), s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg() if not s.word.startswith(('<', '[', '+'))]
    if [g[0] for g in got] != flat: raise RuntimeError('lost its place')
    return [(s, e) for _, s, e in got]


def _pauses(a16, lines):
    """Backup: share the speaking time out by word length, then move each line's start to a real pause."""
    v = loud(a16, 16000); hi = np.percentile(v, 95); on = v > max(hi * .09, np.percentile(v, 8) * 2.2); on = np.convolve(on, np.ones(9), 'same') > 0; cum = np.cumsum(on) * .01; total = cum[-1]
    size = [sum(len(w) + 2.2 for w in l) for l in lines]; ends = np.cumsum(size) / sum(size) * total
    edge = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); gaps = [(edge[i] * .01, edge[i + 1] * .01) for i in range(1, len(edge) - 1, 2)]; n = len(lines)
    at = lambda t: cum[min(len(cum) - 1, int(t * 100))]
    if len(gaps) >= n - 1:                                                      # best set of pauses, in order
        best = np.full((n - 1, len(gaps)), 1e9); back = np.zeros_like(best, int)
        for k in range(n - 1):
            for g, (x, y) in enumerate(gaps):
                c = abs(at(x) - ends[k]) - 1.1 * min(y - x, .9); p = 0 if k == 0 else best[k - 1, :g].min() if g else 1e9
                best[k, g] = c + p; back[k, g] = 0 if k == 0 or not g else int(best[k - 1, :g].argmin())
        g = int(best[-1].argmin()); cut = []
        for k in range(n - 2, -1, -1): cut.append(gaps[g]); g = back[k, g]
        cut = cut[::-1]
    else: cut = [(float(np.searchsorted(cum, e)) * .01,) * 2 for e in ends[:-1]]
    out, t0 = [], edge[0] * .01
    for l, stop in zip(lines, [c[0] for c in cut] + [edge[-1] * .01]):
        a, b = at(t0), at(stop); p = np.cumsum([0] + [len(w) + 2.2 for w in l]); tt = [float(np.searchsorted(cum, a + (b - a) * q / p[-1])) * .01 for q in p]; tt[0], tt[-1] = t0, stop
        out += list(zip(tt, tt[1:])); k = len([1 for c in cut if c[0] <= stop + 1e-6]); t0 = cut[k - 1][1] if k and k <= len(cut) and stop == cut[k - 1][0] else stop
    return out


def line_up(ff, path, lines):
    """lines: the script, one string for each scene. Returns every word's start and end, the piece of sound for each line, and warnings."""
    a = samples(ff, path, 16000); ws = [words(l) for l in lines]; use = [i for i, w in enumerate(ws) if w]; flat = [w for w in sum(ws, [])]; warn = []
    secs = len(a) / 16000; v = loud(a, 16000); talk = float((v > np.percentile(v, 95) * .09).sum() * .01); pace = len(flat) / max(secs, .1)
    if not 1.2 < len(flat) / max(talk, .1) < 6.5 or pace < .8: warn.append(f'The recording has {secs:.0f} seconds for {len(flat)} words. That does not fit this script: is it the right file, and the whole script?')
    try: t = _match(a, flat); how = 'matched word by word'
    except Exception as e: t = _pauses(a, [ws[i] for i in use]); how = 'matched by pauses only (less exact)'; warn.append(f'Word matching was not possible ({type(e).__name__}: {e}). Check the caption timing carefully.')
    on = v > max(np.percentile(v, 95) * .05, np.percentile(v, 5) * 1.8); snap = []   # a word never starts or ends inside a silence
    for x, y in t:
        i, j = int(x * 100), max(int(y * 100), int(x * 100) + 1); q = np.flatnonzero(on[i:j]); runs = np.split(q, np.flatnonzero(np.diff(q) > 12) + 1) if len(q) else []
        if runs: m = max(runs, key=len); x, y = max(x, (i + m[0]) * .01 - .02), min(y, (i + m[-1]) * .01 + .03)
        snap.append((x, y))
    t = snap
    out, k = [[] for _ in lines], 0
    for i in use: out[i] = [(w, round(float(s), 3), round(float(e), 3)) for w, (s, e) in zip(ws[i], t[k:k + len(ws[i])])]; k += len(ws[i])
    for i in use:
        for w, s, e in out[i]:
            if e - s > 1.6 or (len(w) > 4 and e - s < .07): warn.append(f'Line {i + 1}, the word "{w}" looks wrong ({e - s:.2f} s). The voice may differ from the script here: "{aloud(lines[i])}"')
    cut = {use[0]: [max(0, out[use[0]][0][1] - .2), 0]}
    for p, q in zip(use, use[1:]):                                              # cut in the quietest moment between two lines
        x, y = out[p][-1][2] - .06, out[q][0][1] + .05; i, j = int(x * 100), max(int(y * 100), int(x * 100) + 3); m = (i + int(np.convolve(v[i:j], np.ones(3), 'same').argmin())) * .01
        cut[p][1] = min(m, out[p][-1][2] + .35); cut[q] = [max(m, out[q][0][1] - .2), 0]
    cut[use[-1]][1] = min(secs, out[use[-1]][-1][2] + .4)
    return {'how': how, 'seconds': secs, 'words': out, 'cuts': [cut.get(i) for i in range(len(lines))], 'warnings': warn}
