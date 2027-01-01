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


def tighten(ff, path, out, pause=.4, speed=1.0):
    """For a slow recording: no silence longer than `pause` seconds, and a little faster without changing how high the voice is."""
    R = 44100; a = samples(ff, path, R).astype(np.float32); v = loud(a, R); q = v < np.percentile(v, 95) * .045; edge = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); keep, at = [], 0
    for x, y in zip(edge[::2], edge[1::2]):
        if (y - x) * .01 > pause + .05 and x > 0 and y < len(v): h = int(pause / 2 * R); keep.append(a[at:int(x * .01 * R) + h]); at = int(y * .01 * R) - h
    keep.append(a[at:]); o = keep[0]; f = 400; r = np.linspace(0, 1, f)
    for k in keep[1:]: o = np.concatenate([o[:-f], o[-f:] * (1 - r) + k[:f] * r, k[f:]])
    subprocess.run([ff, '-v', 'error', '-y', '-f', 's16le', '-ar', str(R), '-ac', '1', '-i', '-', '-af', f'atempo={speed}', out], input=np.clip(o, -32768, 32767).astype('<i2').tobytes(), check=True)


def read_srt(path):
    """An SRT (or VTT) file: a transcript with times. Returns [(start, end, words)]. A plain transcript gives times of None."""
    s = open(path, encoding='utf-8-sig', errors='replace').read().replace('\r', ''); num = r'(?:(\d+):)?(\d+):(\d+)[,.](\d+)'; out = []
    sec = lambda g: int(g[0] or 0) * 3600 + int(g[1]) * 60 + int(g[2]) + float('0.' + g[3])
    marks = list(re.finditer(num + r'\s*-->\s*' + num + r'[^\n]*\n', s))
    for m, nxt in zip(marks, marks[1:] + [None]):
        t = s[m.end():nxt.start() if nxt else len(s)]; t = re.sub(r'\n\s*\d+\s*$', '', t) if nxt else t; w = words(re.sub(r'<[^>]*>|\{[^}]*\}|\[[^\]]*\]', ' ', t))
        if w: out.append((sec(m.groups()[:4]), sec(m.groups()[4:]), w))
    return out or [(None, None, words(s))]


def _from_srt(cues, flat, warn):
    """The SRT's time for each script word (None where the two differ), and a warning for every difference."""
    import difflib
    said, when = [], []
    for a, b, w in cues:
        p = np.cumsum([0] + [len(x) + 2.2 for x in w]); said += w; when += [None if a is None else (a + (b - a) * x / p[-1], a + (b - a) * y / p[-1], a, b) for x, y in zip(p, p[1:])]
    got = [None] * len(flat); bad = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, flat, said, False).get_opcodes():
        if tag == 'equal': got[i:j] = when[k:l]
        elif ''.join(flat[i:j]) != ''.join(said[k:l]): bad.append(f'script "{" ".join(flat[max(0, i - 2):j + 1])}" / SRT "{" ".join(said[max(0, k - 2):l + 1])}"')
    same = sum(g is not None for g in got) if cues[0][0] is not None else len(set(flat) & set(said))
    if same < .5 * len(flat): warn.append('The SRT does not belong to this script. It was not used.'); return None
    warn += ['The words differ. ' + b for b in bad[:12]]
    return got if cues[0][0] is not None else None


def line_up(ff, path, lines, srt=None):
    """lines: the script, one string for each scene. Returns every word's start and end, the piece of sound for each line, and warnings."""
    a = samples(ff, path, 16000); ws = [words(l) for l in lines]; use = [i for i, w in enumerate(ws) if w]; flat = [w for w in sum(ws, [])]; warn = []
    secs = len(a) / 16000; v = loud(a, 16000); talk = float((v > np.percentile(v, 95) * .09).sum() * .01); pace = len(flat) / max(secs, .1)
    if not 1.2 < len(flat) / max(talk, .1) < 6.5 or pace < .8: warn.append(f'The recording has {secs:.0f} seconds for {len(flat)} words. That does not fit this script: is it the right file, and the whole script?')
    try: t = _match(a, flat); how = 'matched word by word'
    except Exception as e: t = None; fail = e
    st = _from_srt(read_srt(srt), flat, warn) if srt else None
    if t is None and st:                                                        # the SRT alone is a good guide
        k = np.arange(len(flat)); ok = [i for i in k if st[i]]; t = list(zip(np.interp(k, ok, [st[i][0] for i in ok]), np.interp(k, ok, [st[i][1] for i in ok]))); how = 'timed from the SRT'
    elif t and st:                                                              # two witnesses: do they agree?
        off = [(t[i][0] + t[i][1]) / 2 - min(max((t[i][0] + t[i][1]) / 2, g[2]), g[3]) for i, g in enumerate(st) if g]; lost = float(np.mean(np.abs(off) > .6))
        if lost > .35: warn.append(f'The SRT times do not fit this recording ({lost:.0%} of the words are somewhere else). Is it the SRT of this exact sound file? Its times were not used.')
        else:
            fixed = 0
            for i, g in enumerate(st):
                m = (t[i][0] + t[i][1]) / 2
                if g and not g[2] - .6 < m < g[3] + .6: t[i] = g[:2]; fixed += 1
            t = [(max(x, t[i - 1][0]) if i else x, y) for i, (x, y) in enumerate(t)]; how += f', checked against the SRT ({fixed} words corrected)'
    if t is None: e = fail; t = _pauses(a, [ws[i] for i in use]); how = 'matched by pauses only (less exact)'; warn.append(f'Word matching was not possible ({type(e).__name__}: {e}). Check the caption timing carefully.')
    on = v > max(np.percentile(v, 95) * .05, np.percentile(v, 5) * 1.8); snap = []   # a word never starts or ends inside a silence
    for x, y in t:
        i, j = int(x * 100), max(int(y * 100), int(x * 100) + 1); q = np.flatnonzero(on[i:j]); runs = np.split(q, np.flatnonzero(np.diff(q) > 12) + 1) if len(q) else []
        if runs: m = max(runs, key=len); x, y = max(x, (i + m[0]) * .01 - .02), min(y, (i + m[-1]) * .01 + .03)
        snap.append((x, y))
    t = snap; k = 0
    for i in use:                                                               # a tiny first word ("it") that grabbed the tail of the line before: put it next to its own line
        if k and len(ws[i]) > 1 and t[k][0] - t[k - 1][1] < .1 and t[k + 1][0] - t[k][1] > .3:
            g = int(t[k][1] * 100) + 1; q = np.flatnonzero(on[g:int(t[k + 1][0] * 100)])
            if len(q) and q[0] > 20: t[k - 1] = (t[k - 1][0], t[k][1]); t[k] = ((g + q[0]) * .01 - .02, t[k + 1][0])
        k += len(ws[i])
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
