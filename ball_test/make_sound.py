"""Soft rubber thuds, timed from the same maths as the picture."""
import math, wave, array, random
import ball_motion as M
SR = 48000; N = SR*M.FRAMES//M.FPS; out = [0.0]*N; random.seed(1)
for t0, v in M.HITS:
    amp = (v/M.HITS[0][1])**1.3*.75; lp = 0.0; ph = 0.0
    for i in range(int(.35*SR)):
        t = i/SR; k = int(t0*SR)+i
        if k >= N: break
        ph += 2*math.pi*(85 + 110*math.exp(-t*28))/SR          # falling "boomp"
        lp += .12*(random.uniform(-1, 1) - lp)                 # dull slap
        out[k] += amp*min(1, t/.002)*(math.sin(ph)*math.exp(-t*15) + .9*lp*math.exp(-t*70))
w = wave.open("thuds.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(array.array("h", [int(32000*max(-1, min(1, s))) for s in out]).tobytes()); w.close()
