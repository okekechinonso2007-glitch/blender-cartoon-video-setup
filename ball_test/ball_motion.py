"""Motion of the bouncing ball (plain maths; shared by the picture and sound scripts)."""
import math
FPS, FRAMES = 24, 120
R = 0.30            # ball radius (metres)
DROP = 1.75         # height of the drop
G = 6.5             # slightly gentle gravity: reads better in a cartoon
KEEP = [0.76, 0.68, 0.52]   # share of speed kept after each of the 3 bounces
CONTACT = 0.09      # seconds the ball stays squashed on the floor
VX = [0.62, 0.52, 0.44, 0.38]  # sideways speed in each air phase
X0 = -1.25
ROLL = 1.1          # seconds to roll to a stop

def _phases():
    v = math.sqrt(2*G*DROP); t = 0.0; x = X0
    out = [("air", 0.0, v/G, DROP, 0.0, x, VX[0])]
    t = v/G; x += VX[0]*t
    for i, k in enumerate(KEEP):
        out.append(("hit", t, CONTACT, v, v*k, x, VX[i+1])); t += CONTACT; x += VX[i+1]*CONTACT
        v *= k; d = 2*v/G
        out.append(("air", t, d, 0.0, v, x, VX[i+1])); t += d; x += VX[i+1]*d
    out.append(("land", t, CONTACT*1.3, v, 0.0, x, VX[-1]))
    return out
PHASES = _phases()
# (time, impact speed) of every touch with the floor
HITS = [(p[1], p[3]) for p in PHASES if p[0] in ("hit", "land")]
STRETCH = 0.022     # stretch per m/s
SQUASH = 0.062      # squash per m/s

def state(t):
    """time -> x, z of the centre, vertical scale"""
    for kind, t0, d, a, b, x, vx in reversed(PHASES):
        if t >= t0: break
    u = t - t0
    if kind == "air":
        h = max(0.0, a + b*u - G*u*u/2); sz = 1 + STRETCH*abs(b - G*u); px = x + vx*u
    elif kind == "hit":
        q = u/d; h = 0.0; px = x + vx*u
        sz = 1 + STRETCH*(a*(1-q) + b*q) - (SQUASH+STRETCH)*a*math.sin(math.pi*q)
    else:
        h = 0.0; q = min(1, u/d)
        sz = 1 + STRETCH*a*(1-q) - (SQUASH+STRETCH)*a*math.sin(math.pi*q)
        w = min(u, ROLL); px = x + vx*(w - w*w/(2*ROLL))
    return px, h + R*sz, sz
