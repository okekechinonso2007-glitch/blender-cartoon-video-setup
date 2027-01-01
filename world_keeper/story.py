"""Turns a story's scenes into a moving draft with captions and scary sound.

python3 story.py stories/japan_1915 OUT.mp4 [OPENING.mp4]     OPENING is joined on the front
"""
import importlib.util, math, os, subprocess, sys, wave
from multiprocessing import Pool
import cv2, numpy as np
from scene import H, W, drawn, over
from stage import caption

FPS, SR = 24, 44100
spec_ = importlib.util.spec_from_file_location('scenes', os.path.join(sys.argv[1], 'scenes.py')); scenes = importlib.util.module_from_spec(spec_); sys.modules['scenes'] = scenes; spec_.loader.exec_module(scenes)
STORY = scenes.STORY; STARTS = np.cumsum([0] + [s[2] for s in STORY])


def captions(line, secs):
    """Shares a scene's time between its captions: longer words stay longer."""
    parts = [p.strip() for p in line.split('/') if p.strip()]; w = [len(p) + 7 for p in parts]; t = .06; out = []
    # a *star pair* may run over several captions
    hot = False
    for p, k in zip(parts, w):
        q = ('*' if hot else '') + p; hot = (hot + p.count('*')) % 2 == 1; q += '*' if hot else ''
        d = (secs - .1) * k / sum(w); out.append((t, t + d, q)); t += d
    return out


def frame(a):
    i, t = a; cv2.setNumThreads(1); fn, line, secs, punch, _ = STORY[i]; scenes.now(t); img = np.clip(fn(), 0, 1)
    if punch and t < .5:                                                        # the cut hits: shake, and for 2 a red flash
        k = 22 * punch * math.exp(-t * 9); z = 1.05 if t < .5 else 1; z = 1 + .05 * math.exp(-t * 5)
        img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z) + k * math.sin(t * 97)], [0, z, 960 * (1 - z) + k * math.cos(t * 83)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        if punch > 1: img = 1 - (1 - img) * (1 - .55 * math.exp(-t * 13) * np.array([1, .12, .05], np.float32))
    for a_, b_, s in captions(line, secs):
        if a_ <= t < b_: img = over(img, drawn(lambda c: caption(c, s, 1480, grow=1 - .22 * math.exp(-(t - a_) * 26))))
    img = img + np.random.default_rng(int(t * FPS) % 7).normal(0, .009, (H, W, 1)).astype(np.float32)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes()


# ---- scary sound made from scratch: a stand-in until the owner gives theirs ----
def sound(path):
    total = STARTS[-1]; n = int(total * SR); tt = np.arange(n) / SR; r = np.random.default_rng(5); out = np.zeros(n)
    X = lambda d: np.arange(int(d * SR)) / SR
    def band(x, lo, hi):
        f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * np.exp(-(q / hi) ** 4) * (1 - np.exp(-(q / lo) ** 4)), len(x))
    def noise(d, lo, hi): x = band(r.normal(0, 1, int(d * SR)), lo, hi); return x / (np.abs(x).max() + 1e-9)
    def put(t, s, v):
        i = int(t * SR); s = s[:max(0, n - i)]; out[i:i + len(s)] += s * v
    def growl(d, f0=58, rough=1.0):
        x = X(d); f = f0 * (1 + .10 * np.sin(x * 9) + .05 * np.sin(x * 31)) * (1 - .25 * x / d); ph = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(k * ph + k) / k ** .8 for k in range(1, 15)) * (.55 + .45 * rough * np.sign(np.sin(2 * np.pi * 27 * x + 3 * np.sin(x * 11)))) + 2.2 * noise(d, 120, 900)
        s = band(np.tanh(s * .9), 45, 1500); return s / np.abs(s).max() * np.sin(np.pi * np.clip(x / d, 0, 1)) ** .6
    def thud(f=40, d=1.3):
        x = X(d); s = np.sin(2 * np.pi * (f * x + 8 * (1 - np.exp(-x * 12)))) * np.exp(-x * 3); return s + .9 * np.tanh(6 * s) * np.exp(-x * 8)   # the second part is heard on a phone
    # the bed: two low notes that rub against each other, and a far scrape that gets closer
    dread = np.interp(tt, [0, 12, STARTS[10], STARTS[11], STARTS[17], STARTS[17] + .5, total], [.35, .55, .8, 1, 1.15, .45, .5])
    out += dread * (.075 * np.sin(2 * np.pi * 43.6 * tt) + .065 * np.sin(2 * np.pi * 46.3 * tt) + .045 * np.sin(2 * np.pi * 65.4 * tt + 2 * np.sin(tt * .7)))
    out += dread * .085 * sum(np.sin(2 * np.pi * f * tt + 1.5 * np.sin(tt * .5 + f)) / k for k, f in enumerate((174.6, 185, 233.1, 349.2), 1))  # phone speakers can play these
    out += .26 * dread * noise(total, 150, 600) * (.7 + .3 * np.sin(tt * .9))
    out += .020 * dread ** 3 * sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(tt * 5 + f)) * tt) for f in (523, 554, 587))      # high strings, out of tune on purpose
    for i, (fn, line, secs, punch, fx) in enumerate(STORY):
        t0 = STARTS[i]
        if punch: put(t0, thud(46), .7); [put(t0, np.sin(2 * np.pi * f * X(1.2)) * np.exp(-X(1.2) * 3), .09 * punch) for f in (311, 330, 466, 494)]
        for e in fx.split():
            k, _, at = e.partition('@'); t = t0 + float(at or 0)
            if k == 'wind': x = X(secs); put(t, noise(secs, 250, 900) * np.sin(np.pi * x / secs) * (.6 + .4 * np.sin(x * 2.1)), .17)
            if k == 'growl': put(t, growl(1.7, 52), .36)
            if k == 'roar': put(t, growl(1.9, 92), .85); put(t, noise(1.5, 300, 2600) * np.exp(-X(1.5) * 2.2), .30); put(t, thud(38), .6)
            if k == 'breath':
                for j in range(2): put(t + j * 1.35, noise(.75, 160, 1100) * np.sin(np.pi * X(.75) / .75) ** 1.5, .42); put(t + j * 1.35, growl(.75, 44), .16)
            if k == 'swipe': put(t, noise(.35, 600, 5000) * np.exp(-((X(.35) - .09) / .06) ** 2), .5)
            if k == 'crash':
                put(t, thud(60, .8), .9); put(t, noise(.5, 500, 7000) * np.exp(-X(.5) * 12), .9)
                for j in range(26): f = r.uniform(1400, 5200); put(t + r.exponential(.16), np.sin(2 * np.pi * f * X(.14)) * np.exp(-X(.14) * 45), r.uniform(.04, .16))
            if k == 'shot': put(t, noise(.9, 60, 7000) * np.exp(-X(.9) * 16), 1.5); put(t, thud(55, 1.2), 1.0); [put(t + d, noise(.8, 150, 1400) * np.exp(-X(.8) * 6), v) for d, v in ((.28, .22), (.62, .12))]
            if k == 'fire': [put(t + r.uniform(0, secs - .1), noise(.03, 900, 6000) * np.exp(-X(.03) * 130), r.uniform(.1, .4)) for _ in range(45)]; put(t, noise(secs, 80, 500), .10)
            if k == 'scratch': [put(t + .06 + 1.6 * (j / 20) ** .9, noise(.07, 1500, 6000) * np.sin(np.pi * X(.07) / .07), .20) for j in range(20)]
            if k == 'heart':
                b, q = 0, .72
                while b < secs - .3: put(t + b, thud(50, .28) * np.exp(-X(.28) * 9), .62); put(t + b + .2, thud(44, .28) * np.exp(-X(.28) * 11), .42); b += q
    # silence just before the bear's face: the quiet makes the roar hurt
    q = STARTS[10]; out *= 1 - .93 * np.clip((tt - q + .5) / .12, 0, 1) * (tt < q)
    q = STARTS[20] + .4; out *= 1 - .9 * np.clip((tt - q + .4) / .1, 0, 1) * (tt < q)
    out = np.tanh(out * 1.5); out *= .84 / np.abs(out).max(); out *= np.clip((total - tt) / .5, 0, 1)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    out = sys.argv[2]; wav = out[:-4] + '.wav'; body = out[:-4] + '_body.mp4'; sound(wav)
    jobs = [(i, k / FPS - STARTS[i]) for k in range(int(round(STARTS[-1] * FPS))) for i in [int(np.searchsorted(STARTS, k / FPS + 1e-6, 'right') - 1)]]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', body], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(frame, jobs, 4): ff.stdin.write(f)
    ff.stdin.close(); ff.wait()
    if len(sys.argv) > 3:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[3], '-i', body, '-filter_complex', '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '24', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True); os.remove(body)
    else: os.replace(body, out)
