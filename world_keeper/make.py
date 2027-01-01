"""The World Keeper video maker. Run it from the kit's folder:  python3 tools/make.py COMMAND

  setup                                   get this computer ready and test it
  script   STORY                          write VOICE_SCRIPT.txt, the words for the owner to record
  voice    STORY FILE [--srt FILE] [--pause .4] [--speed 1.08] [--no-opening]
                                          fit everything to the owner's recording. The SRT is a second check on words and times
                                          For a slow voice: --pause shortens long silences, --speed (up to 1.15) quickens it a little
                                          (--no-opening: the recording starts at "You are...")
  pictures STORY                          draw every scene once, numbered, to show the owner
  render   STORY OUT.mp4 [--music FILE or dread|sorrow|chase|none] [--minutes 4] [--redo 3,7 or all]
                                          make the video. Repeat the SAME command until it says FINISHED
  review   STORY VIDEO                    measure the finished video and make the sheets the five reviewers need
  look     VIDEO OUT.jpg [FROM TO]        frames from a video on one sheet, to check it

STORY is a folder, such as stories/japan_1915. Scene 0 is the opening.
"""
import glob, hashlib, importlib.util, inspect, json, math, os, re, shutil, subprocess, sys, time, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 24


def ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: raise SystemExit('ffmpeg is missing. Run: python3 tools/make.py setup')


def setup():
    def pip(*p):
        for extra in ([], ['--break-system-packages']):
            if subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *extra, *p], capture_output=True).returncode == 0: return True
        return False
    need = [('numpy', 'numpy'), ('cv2', 'opencv-python-headless'), ('cairocffi', 'cairocffi'), ('pocketsphinx', 'pocketsphinx')]
    for m, p in need:
        if importlib.util.find_spec(m) is None: print('installing', p, '' if pip(p) else 'FAILED')
    if not shutil.which('ffmpeg') and importlib.util.find_spec('imageio_ffmpeg') is None: print('installing ffmpeg', '' if pip('imageio-ffmpeg') else 'FAILED')
    d = os.path.expanduser('~/.fonts'); os.makedirs(d, exist_ok=True); shutil.copy(HERE + '/fonts/PermanentMarker-Regular.ttf', d)
    if shutil.which('fc-cache'): subprocess.run(['fc-cache', '-f', d])
    test = "import cairocffi as c; s=c.ImageSurface(c.FORMAT_ARGB32,9,9); x=c.Context(s); x.set_font_size(50); x.select_font_face('Permanent Marker'); a=x.text_extents('Wheel')[4]; x.select_font_face('no such font'); print('ok' if a!=x.text_extents('Wheel')[4] else 'nofont')"
    t = subprocess.run([sys.executable, '-c', test], capture_output=True, text=True)
    if 'libcairo' in t.stderr or 'cannot load library' in t.stderr:
        print('installing the cairo drawing library'); subprocess.run('(apt-get install -y libcairo2 || (apt-get update && apt-get install -y libcairo2)) >/dev/null 2>&1', shell=True); t = subprocess.run([sys.executable, '-c', test], capture_output=True, text=True)
    bad = []
    if 'ok' not in t.stdout: bad.append('the lettering font was not found' if 'nofont' in t.stdout else 'drawing does not work: ' + t.stderr[-300:])
    for m, p in need[:2]:
        if subprocess.run([sys.executable, '-c', f'import {m}'], capture_output=True).returncode: bad.append(p + ' is missing')
    try: ffmpeg()
    except SystemExit as e: bad.append(str(e))
    if subprocess.run([sys.executable, '-c', 'from pocketsphinx import Decoder; Decoder(lm=None)'], capture_output=True).returncode: print('NOTE: pocketsphinx is missing, so the voice will be matched by its pauses only. Check caption timing with extra care.')
    print('NOT READY:\n- ' + '\n- '.join(bad) if bad else f'READY ({os.cpu_count()} processors)'); sys.exit(bool(bad))


class Story:
    def __init__(s, folder):
        import world, voice, sets
        s.folder = folder.rstrip('/'); sp = importlib.util.spec_from_file_location('scenes', s.folder + '/scenes.py'); s.m = importlib.util.module_from_spec(sp); sys.modules['scenes'] = s.m; sp.loader.exec_module(s.m)
        s.spot = dict(s.m.SPOT); s.spot.setdefault('wheel', world.wheel_for(s.spot['country'])); world.place(*[s.spot.get(k) for k in ('country', 'state', 'town', 'lat', 'lon')])
        import opening; s.op = opening; c = s.spot['country'].upper(); where = s.spot.get('town') or s.spot.get('state'); yr = str(s.spot.get('year') or '')
        nice = s.spot['country'] if c != 'USA' else 'USA'
        s.opening = ['What if you were born...', f"in {'the ' if c in opening.THE else ''}{nice if c != 'USA' else '{USA|U S A}'}?", ' '.join(x + '.' for x in (where, yr) if x)]
        s.lines = s.opening + [x[1] for x in s.m.STORY]; s.timing = None; p = s.folder + '/timing.json'
        if os.path.exists(p):
            s.timing = json.load(open(p)); saved = s.timing['lines']; now = [voice.aloud(l) for l in s.lines]; same = saved == now
            if not same: print('NOTE: the script changed after the voice was recorded, so the recording no longer fits. Put the old words back, or ask for a new recording and run "voice" again.\n' + '\n'.join(f'  now: {b}\n  voice: {a}' for a, b in zip(saved, now) if a != b)); raise SystemExit(1)

    def chunks(s, line, secs, words):
        """The captions of one line: [start, end, text]. words: real times, or None to share the time out."""
        import voice
        parts = [p.strip() for p in line.split('/') if p.strip()]; text, hot = [], False
        for p in parts: q = ('*' if hot else '') + p; hot = (hot + p.count('*')) % 2 == 1; text.append(voice.shown(q + ('*' if hot else '')))
        if not parts: return [], []
        n = [len(voice.words(p)) for p in parts]
        if words is None:
            w = [len(p) + 7 for p in parts]; t, out, timed = .06, [], []
            for p, k, m in zip(parts, w, n):
                d = (secs - .1) * k / sum(w); ws = voice.words(p); z = [len(x) + 2 for x in ws]; u = t
                for x, l in zip(ws, z): e = u + d * .85 * l / sum(z); timed.append((x, u, e)); u = e
                out.append([t, t + d]); t += d
        else:
            timed = words; i, out = 0, []
            for m in n: out.append([timed[i][1] - .04 if m else 0, timed[i + m - 1][2] if m else 0]); i += m
            for a, b in zip(out, out[1:]): a[1] = b[0] if b[0] - a[1] < .6 else a[1] + .35
            out[-1][1] = min(secs - .02, out[-1][1] + .35)
        return [[a, b, x] for (a, b), x in zip(out, text)], timed

    def plan(s):
        """Works out when everything happens. Saves it in s.scenes, s.pieces (bits of the voice) and s.total."""
        T = s.timing; s.pieces = []; s.scenes = []; op = s.op; stop, end = 2.15, 6.0
        cut = T['cuts'] if T else [None] * len(s.lines); late = 0
        if T and cut[0]:
            l = [c[1] - c[0] if c else 0 for c in cut[:3]]; stop = min(2.9, max(1.9, .05 + l[0] - .12)); p1 = stop + .12; pin = stop + 1.9; p2 = max(pin + .02, p1 + l[1]); end = min(7.0, max(pin + 1.5, p2 + l[2] + .1)); late = max(0, p2 + l[2] + .05 - end)
            s.pieces += [(p, *c) for p, c in zip((.05, p1, p2), cut[:3]) if c]
        op.set_times(stop, end); s.open_len = round(end * FPS) / FPS; t = s.open_len; dread = .5
        for i, (fn, line, secs, fx) in enumerate(s.m.STORY):
            c = cut[i + 3]; words = None; fx = fx.split(); opt = dict(f.split('=') for f in fx if '=' in f); lead = .08 + late; late = 0
            if T and c:
                words = [(w, a - c[0] + lead, b - c[0] + lead) for w, a, b in T['words'][i + 3]]; nxt = next((x for x in cut[i + 4:] if x), None); quiet = (nxt[0] - c[1]) if nxt else 1
                secs = max(1.1, lead + c[1] - c[0] + min(.25, max(0, quiet)), words[-1][2] + float(opt.get('hold', .12))); s.pieces.append((t + lead, *c))
            secs = round(secs * FPS) / FPS; caps, timed = s.chunks(line, secs, words); cues = {}
            for w, a, b in timed: cues.setdefault(w, a)
            fxs = []
            for f in fx:
                if '=' in f: continue
                k, _, at = f.partition('@'); m = re.fullmatch(r"([a-z']*)([+-]?[\d.]*)", at.lower()); name, plus = m.groups() if m else ('?', '')
                if name and name not in cues: raise SystemExit(f'Scene {i + 1}: the effect "{f}" waits for the word "{name}", but that word is not in the line: {line}')
                fxs.append((k, (cues[name] if name else 0) + float(plus or 0)))
            dread = float(opt.get('dread', dread)); s.scenes.append(dict(n=i + 1, start=t, secs=secs, caps=caps, cues=cues, fx=fxs, dread=dread, fn=fn, cam=opt.get('cam', 'creep'))); t += secs
        s.total = t; return s


def one_frame(st, n, t):
    """Scene n at t seconds: a finished picture."""
    import cv2, numpy as np
    from scene import H, W, drawn, over
    from stage import caption
    from sets import K, camera
    if n == 0: return st.op.frame(HERE + '/room', t, st.spot)
    sc = st.scenes[n - 1]; K.t, K.cues, K.secs = t, sc['cues'], sc['secs']; K.hit = min((at for k, at in sc['fx'] if k in ('bighit', 'roar', 'crash', 'shot', 'hit')), default=None); K.cam = camera(sc['cam'], K.secs, t, K.hit); img = np.clip(sc['fn'](), 0, 1)
    for k, at in sc['fx']:
        u = t - at
        if k in ('hit', 'bighit') and 0 <= u < .5:                              # shake, and a red flash for the big one
            p = 1 + (k == 'bighit'); a = 22 * p * math.exp(-u * 9); z = 1 + .05 * math.exp(-u * 5)
            img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z) + a * math.sin(u * 97)], [0, z, 960 * (1 - z) + a * math.cos(u * 83)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            if p > 1: img = 1 - (1 - img) * (1 - .55 * math.exp(-u * 13) * np.array([1, .12, .05], np.float32))
    for a, b, s in sc['caps']:
        if a <= t < b: img = over(img, drawn(lambda c: caption(c, s, 1480, grow=1 - .22 * math.exp(-(t - a) * 26))))
    return (np.clip(img + np.random.default_rng(int(t * FPS) % 7).normal(0, .009, (H, W, 1)).astype(np.float32), 0, 1) * 255).astype(np.uint8)


_st = None
def _start(folder): global _st; import cv2; cv2.setNumThreads(1); _st = Story(folder).plan()
def _small(a):
    import cv2; n, t = a; return cv2.resize(one_frame(_st, n, t), (480, 853), interpolation=cv2.INTER_AREA)
def _block(a):
    n, f0, f1, out = a; tmp = out[:-4] + '.part.mp4'
    p = subprocess.Popen([ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-crf', '23', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-video_track_timescale', '12288', tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(one_frame(_st, n, f / FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('a piece of video could not be saved')
    os.replace(tmp, out); return n


def cores():
    try: n = len(os.sched_getaffinity(0))
    except AttributeError: n = os.cpu_count() or 1
    try: gb = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_AVPHYS_PAGES') / 2 ** 30
    except (ValueError, OSError): gb = 4
    return max(1, min(n, 8, int(gb / .6)))


def script(st):
    import voice
    out = [voice.aloud(l) for l in st.lines]; p = st.folder + '/VOICE_SCRIPT.txt'; open(p, 'w').write('\n'.join(l for l in out[:3] if l) + '\n\n' + '\n'.join(l for l in out[3:] if l) + '\n'); n = sum(len(voice.words(l)) for l in st.lines)
    print(open(p).read()); print(f'[{n} words, about {n / 2.35 + 5:.0f} seconds. Saved as {p}]')


def do_voice(st, f, no_open, srt=None, pause=None, speed=None):
    import voice
    lines = ([''] * 3 if no_open else st.lines[:3]) + st.lines[3:]; r = voice.line_up(ffmpeg(), f, lines, srt)
    if pause or speed:                                                          # the SRT belongs to the original, so check first, then quicken
        g = st.folder + '/voice_quick.wav'; voice.tighten(ffmpeg(), f, g, float(pause or 9), float(speed or 1)); first = r; r = voice.line_up(ffmpeg(), g, lines); r['warnings'] = first['warnings'] + r['warnings']; f = g
        print(f"The voice was {first['seconds']:.1f} s, now {r['seconds']:.1f} s.")
    keep = st.folder + '/voice' + os.path.splitext(f)[1].lower()
    if os.path.abspath(f) != os.path.abspath(keep): shutil.copy(f, keep)
    json.dump({'file': os.path.basename(keep), 'lines': [voice.aloud(l) for l in st.lines], **r}, open(st.folder + '/timing.json', 'w')); st = Story(st.folder).plan()
    print(f"Recording: {r['seconds']:.1f} s, {r['how']}. Video will be {st.total:.1f} s (opening {st.open_len:.1f} s).")
    for s in st.scenes: print(f"  {s['n']:2d}  {s['start']:5.1f} s  for {s['secs']:.1f} s  " + ' | '.join(c[2] for c in s['caps']))
    print('\n'.join('CHECK: ' + w for w in r['warnings']) or 'No problems found.')


def pictures(st):
    import cv2, numpy as np
    from multiprocessing import Pool
    st.plan(); jobs = [(0, 1.2), (0, st.open_len - .3)]; names = ['0 opening', '0 place']
    for s in st.scenes:                                                         # the middle of the scene, or just after its big moment
        big = [at + .45 for k, at in s['fx'] if k in ('crash', 'roar', 'bighit')]; jobs.append((s['n'], min(s['secs'] - .05, max([s['secs'] * .45] + big)))); names.append(str(s['n']))
    with Pool(cores(), _start, (st.folder,)) as p: im = p.map(_small, jobs)
    for i, x in zip(names, im): cv2.rectangle(x, (0, 0), (24 + 17 * len(i), 44), (10, 8, 8), -1); cv2.putText(x, i, (10, 32), cv2.FONT_HERSHEY_SIMPLEX, .9, (240, 220, 180), 2)
    for f in glob.glob(st.folder + '/pictures_*.jpg'): os.remove(f)
    for k in range(0, len(im), 9):
        g = im[k:k + 9]; g += [np.zeros_like(g[0])] * (-len(g) % 3); p = f'{st.folder}/pictures_{k // 9 + 1}.jpg'; cv2.imwrite(p, np.vstack([np.hstack(g[i:i + 3]) for i in range(0, len(g), 3)])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); print('saved', p)


def render(st, out, music, minutes, redo):
    import numpy as np
    from multiprocessing import Pool
    from mixer import BUILT_IN, SR, mix, own_sounds
    from voice import samples
    t0 = time.time(); st.plan(); ff = ffmpeg(); work = st.folder + '/work'; os.makedirs(work, exist_ok=True); known = set(BUILT_IN) | set(own_sounds(ff, st.folder))
    if not (os.path.isfile(music) or music in ('dread', 'sorrow', 'chase', 'none')): raise SystemExit(f'No music file called {music}')
    for s in st.scenes:
        for k, _ in s['fx']:
            if k not in known: raise SystemExit(f"Scene {s['n']}: there is no sound effect called \"{k}\". There is: {', '.join(sorted(known))}")
    jobs, order, redo_n = [], [], None if redo == 'all' else {int(x) for x in redo.split(',') if x}
    for n, secs, key in [(0, st.open_len, [st.spot, st.op.REAL])] + [(s['n'], s['secs'], [s['secs'], s['caps'], s['cues'], [f for f in s['fx'] if 'hit' in f[0]], inspect.getsource(s['fn'])]) for s in st.scenes]:
        h = hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:10]; N = int(round(secs * FPS))
        for f in range(0, N, FPS):
            p = f'{work}/s{n:02d}_{f:04d}_{h}.mp4'; order.append(p)
            if os.path.exists(p) and (redo_n is None or n in redo_n): os.remove(p)
            if not os.path.exists(p): jobs.append((n, f, min(N, f + FPS), p))
    done = 0
    if jobs:
        k = cores(); todo = iter(jobs); busy = []
        with Pool(k, _start, (st.folder,)) as pool:
            while True:
                while len(busy) < k and time.time() - t0 < minutes * 60:
                    j = next(todo, None)
                    if j is None: break
                    busy.append(pool.apply_async(_block, (j,)))
                if not busy: break
                for b in [b for b in busy if b.ready()]: b.get(); busy.remove(b); done += 1
                time.sleep(.05)
        if done < len(jobs): left = len(jobs) - done; print(f'NOT FINISHED: {len(order) - left} of {len(order)} pieces are ready, about {left * (time.time() - t0) / max(done, 1) / 60:.1f} more minutes. Run the SAME command again, without --redo.'); return
    for p in set(glob.glob(work + '/s*.mp4')) - set(order): os.remove(p)
    n = int(st.total * SR); v = None
    if st.timing:
        src = samples(ff, os.path.join(st.folder, st.timing['file']), SR) / 32768; v = np.zeros(n)
        for at, a, b in st.pieces:
            x = src[int(a * SR):int(b * SR)].copy(); f = min(500, len(x) // 4); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); i = int(at * SR); x = x[:n - i]; v[i:i + len(x)] += x
    a = mix(ff, st.folder, st.total, st.op.sound(st.spot, bed=False), [(s['start'], s['secs'], s['fx'], s['dread']) for s in st.scenes], v, music)
    with wave.open(work + '/sound.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype('<i2').tobytes())
    open(work + '/list.txt', 'w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in order))
    subprocess.run([ff, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', work + '/list.txt', '-i', work + '/sound.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-ac', '2', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(f'FINISHED: {out}, {st.total:.1f} seconds, {os.path.getsize(out) / 1e6:.0f} MB, ' + ('with the voice' if st.timing else 'NO VOICE YET (captions only)') + f', music: {music}. NOT REVIEWED YET: run "review", then the five reviewers.')


def review(st, video):
    """Everything about the video that can be measured, and three frames of every scene to look at."""
    import cv2, numpy as np
    from voice import samples, words
    st.plan(); v = cv2.VideoCapture(video); n = int(v.get(7)); size = int(v.get(3)), int(v.get(4)); good, bad = [], []
    def check(ok, yes, no): (good if ok else bad).append(yes if ok else no)
    check(size == (1080, 1920) and abs(n / FPS - st.total) < .2, f'size {size[0]}x{size[1]}, {n / FPS:.1f} s', f'size {size}, {n / FPS:.1f} s, but the plan is 1080x1920 and {st.total:.1f} s: render again')
    check(st.open_len <= 7.05, f'opening {st.open_len:.1f} s', f'opening is {st.open_len:.1f} s: too long'); check(60 <= st.total <= 100, 'length fits 60 to 100 s', f'{st.total:.0f} s long: 75 to 90 is the aim')
    def grab(t): v.set(1, min(n - 1, max(0, int(t * FPS)))); ok, f = v.read(); return f if ok else np.zeros((1920, 1080, 3), np.uint8)
    cells, still, black, quick, wide = [], [], [], [], []
    for s in [dict(n=0, start=0, secs=st.open_len, caps=[])] + st.scenes:
        fr = [grab(s['start'] + s['secs'] * k) for k in (.12, .5, .9)]; sm = [cv2.GaussianBlur(cv2.resize(f[:1300], (135, 162), interpolation=cv2.INTER_AREA), (0, 0), 1).astype(float) for f in fr]
        if max(np.abs(sm[0] - sm[1]).mean(), np.abs(sm[1] - sm[2]).mean()) < .25: still.append(s['n'])
        if max(np.percentile(x, 99) for x in sm) < 40: black.append(s['n'])
        for a, b, text in s['caps']:
            c = text.replace('*', '')
            if b - a < .28 or len(c) / (b - a) > 30: quick.append(f"{s['n']} \"{c}\"")
            if len(c.split()) > 5 or len(c) > 24: wide.append(f"{s['n']} \"{c}\"")
        for k, f in zip('abc', fr): f = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(f, f"{s['n']}{k}", (7, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2); cells.append(f)
    lst = lambda x: ', '.join(map(str, x)); check(not still, 'every scene moves', f'scenes that hardly move: {lst(still)}'); check(not black, 'no scene is too dark to see', f'very dark scenes: {lst(black)}')
    check(not quick, 'captions stay long enough to read', f'captions too quick to read: {lst(quick)}'); check(not wide, 'captions are short', f'captions too long, so the letters get small: {lst(wide)}')
    long_ = [s['n'] for s in st.scenes if s['secs'] > 6.2]; check(not long_, 'the picture changes often', f'scenes longer than 6 s: {lst(long_)}')
    try: y = samples(ffmpeg(), video, 8000) / 32768.0
    except SystemExit: y = np.zeros(8000)
    rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) if len(x) else -99; check(-24 < rms(y) < -11, f'loudness {rms(y):.0f} dB', f'loudness {rms(y):.0f} dB: should be about -18'); check(np.abs(y).max() < .995, 'the sound does not crackle', 'the sound is too loud and may crackle')
    if st.timing:
        src = samples(ffmpeg(), os.path.join(st.folder, st.timing['file']), 8000) / 32768.0; off, weak, gap = [], [], []
        for at, a, b in st.pieces:                                              # find each piece of the voice again inside the finished video
            x = src[int(a * 8000):int(b * 8000)]; i = max(0, int((at - 1.5) * 8000)); z = y[i:int((at + 1.5 + b - a) * 8000)]; m = len(x) + len(z); c = np.fft.irfft(np.fft.rfft(z, m) * np.conj(np.fft.rfft(x, m)), m)[:max(1, len(z) - len(x) + 1)]; k = int(c.argmax())
            w = z[k:k + len(x)]; x = x[:len(w)]; X = np.stack([np.roll(x, j) for j in range(-6, 7)], 1); said = X @ np.linalg.lstsq(X, w, rcond=None)[0]; rest = w - said   # the voice as it sits in the mix, and all the rest
            hear = lambda q: np.fft.irfft(np.fft.rfft(q) * ((np.fft.rfftfreq(len(q), 1 / 8000) > 250)), len(q)); x_, rest = hear(said), hear(rest)   # the range that makes words clear
            e = np.convolve(x_ ** 2, np.ones(400) / 400, 'same'); on = e > e.max() * .03; on = on[:len(rest)]; voice_, rest = rms(x_[:len(on)][on]), rms(rest[on])   # only while words are spoken
            if abs((i + k) / 8000 - at) > .08: off.append(f'{at:.1f} s')
            gap.append(voice_ - rest)
            if voice_ - rest < 9: weak.append(f'{at:.1f} s ({voice_ - rest:+.0f} dB)')
        check(not off, 'the voice is exactly where the captions are', f'voice and captions are apart at {lst(off)}'); check(not weak, f'the voice is at least {min(gap):.0f} dB louder than music and effects', f'the voice may be hard to hear at {lst(weak)}')
        bad += ['from the voice step: ' + w for w in st.timing['warnings']]
    else: bad.append('there is no voice in this video')
    for f in glob.glob(st.folder + '/review_*.jpg'): os.remove(f)
    for k in range(0, len(cells), 18): g = cells[k:k + 18]; g += [np.zeros_like(g[0])] * (-len(g) % 6); p = f'{st.folder}/review_{k // 18 + 1}.jpg'; cv2.imwrite(p, np.vstack([np.hstack(g[i:i + 6]) for i in range(0, len(g), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('sheet', p)
    print('PASSED:\n' + '\n'.join('  ' + x for x in good) + ('\nLOOK AT:\n' + '\n'.join('  ' + x for x in bad) if bad else '\nNothing measured is wrong. Now the five reviewers.'))


def look(video, out, a=0.0, b=None):
    import cv2, numpy as np
    v = cv2.VideoCapture(video); n = v.get(7) / v.get(5); b = min(float(b or n), n) - .06; g = []
    for t in np.linspace(float(a), b, 32):
        v.set(0, t * 1000); ok, f = v.read()
        if not ok: f = np.zeros((1920, 1080, 3), np.uint8)
        f = cv2.resize(f, (240, 427), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{t:.1f}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2); g.append(f)
    cv2.imwrite(out, np.vstack([np.hstack(g[i:i + 8]) for i in range(0, 32, 8)])); print('saved', out)


if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}
    for k in ('--music', '--minutes', '--redo', '--srt', '--pause', '--speed'):
        if k in a: i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    no = '--no-opening' in a; a = [x for x in a if x != '--no-opening']; cmd = a[0] if a else ''
    if cmd == 'setup': setup()
    elif cmd == 'script' and len(a) == 2: script(Story(a[1]))
    elif cmd == 'voice' and len(a) == 3:
        if os.path.exists(a[1] + '/timing.json'): os.remove(a[1] + '/timing.json')
        do_voice(Story(a[1]), a[2], no, opt.get('--srt'), opt.get('--pause'), opt.get('--speed'))
    elif cmd == 'pictures' and len(a) == 2: pictures(Story(a[1]))
    elif cmd == 'render' and len(a) == 3: render(Story(a[1]), a[2], opt.get('--music', 'dread'), float(opt.get('--minutes', 4)), opt.get('--redo', ''))
    elif cmd == 'review' and len(a) == 3: review(Story(a[1]), a[2])
    elif cmd == 'look' and len(a) in (3, 5): look(*a[1:])
    else: print(__doc__)
