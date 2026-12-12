# -*- coding: utf-8 -*-
import sys, math, subprocess, numpy as np, cv2
from PIL import Image
import engine as E
from engine import W, H, FPS, EASE
import timeline as TL
SC = TL.build()
for s in SC: s["obj"] = E.Scene(s["d"]); s["obj"].t0, s["obj"].t1 = s["t0"], s["t1"]
def pal_at(t):
    cur = SC[0]
    for s in SC:
        if s["b"] <= t + .3: cur = s
    return cur["pal"]
PH = E.build_phrases("/home/claude/proj/words.json", TL.ZONES, pal_at)
# identity mark -> ivory glyph with alpha
g = np.asarray(Image.open(E.U+"1000411325.jpg").convert("L"), np.float32)
a = np.clip((205 - g) / 120, 0, 1); ys, xs = np.where(a > .3)
a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
LOGO = np.dstack([np.full(a.shape + (3,), E.IVORY, np.float32), a[..., None] * 255]).astype(np.uint8)
def logo_sprite(w): return cv2.resize(LOGO, (int(w), int(w * LOGO.shape[0] / LOGO.shape[1])), interpolation=cv2.INTER_AREA)
rng = np.random.RandomState(7)
HALO = None
def halo():
    global HALO
    if HALO is None:
        n = 560; yy_, xx_ = np.mgrid[:n, :n] - n/2; al = np.exp(-(xx_**2 + yy_**2) / (2 * 120**2)) * .62
        HALO = np.dstack([np.full((n, n, 3), E.INK, np.float32), al[..., None]*255]).astype(np.uint8)
    return HALO
PART = [dict(x=rng.rand()*W, y=rng.rand()*H, v=rng.uniform(14, 60), r=rng.uniform(2, 7), ph=rng.rand()*6.28, a=rng.uniform(.10, .28)) for _ in range(18)]
DOTS = {}
def dot(r):
    r = int(round(r*2)) 
    if r not in DOTS:
        n = r*4; yy, xx = np.mgrid[:n, :n] - n/2; al = np.exp(-(xx**2+yy**2) / (2*(r*.9)**2))
        DOTS[r] = np.dstack([np.full((n, n, 3), 235, np.float32), al[..., None]*255]).astype(np.uint8)
    return DOTS[r]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .30 * (((xx-W/2)/(W/2))**2 * .6 + ((yy-H/2)/(H/2))**2 * .9)).clip(.55, 1)[..., None]
GR = [rng.normal(0, 2.6, (H, W, 1)).astype(np.float32) for _ in range(6)]
def base(t):
    j = 0
    for i, s in enumerate(SC):
        if t >= s["b"] + s["td"]/2: j = i
    nxt = SC[j+1] if j+1 < len(SC) else None
    if nxt and t >= nxt["b"] - nxt["td"]/2:
        p = EASE[nxt["ease"]]((t - (nxt["b"] - nxt["td"]/2)) / nxt["td"])
        return E.transition(nxt["trans"], SC[j]["obj"].frame(t), nxt["obj"].frame(t), p)
    return SC[j]["obj"].frame(t)
def logo(f, t):
    TOP = (W/2, 92, 56); MID = (W/2, 620, 176); t_m = TL.anchor(14, 0) - .1
    if t < .5: return
    if t < t_m: x, y, w, al = TOP[0], TOP[1], TOP[2], .72 * EASE["soft"]((t-.5)/.7)
    else:
        u = (t - t_m) / 1.0; e = EASE["whip"](u); x = TOP[0]; y = TOP[1] + (MID[1]-TOP[1]) * e
        w = TOP[2] + (MID[2]-TOP[2]) * e + 12 * math.sin(min(1, u) * math.pi) * (1 if u < 1 else 0) ; al = .72 + .28 * e
        if u > 1: w = MID[2] * (1 + .018 * math.sin((t - t_m - 1) * 2.2)); y = MID[1]
        if u > .95 and u < 2.0:   # landing ring pulse (shape-based accent)
            q = (u - .95) / 1.05; r = 40 + 190 * EASE["out_expo"](q)
            ov = np.zeros((H, W), np.float32); cv2.circle(ov, (int(x), int(y)), int(r), 1.0, 2, cv2.LINE_AA)
            f += ov[..., None] * (1 - q) * 150 * np.array([.8, 1, 1], np.float32)
    if t >= t_m: E.blit(f, halo(), x - 280, y - 280, min(1, (t - t_m) / .8))
    s = logo_sprite(w); E.blit(f, s, x - s.shape[1]/2, y - s.shape[0]/2, al)
def render(t):
    f = base(t).astype(np.float32)
    for q in PART:
        x = (q["x"] + 10 * math.sin(.4*t + q["ph"])) % W; y = (q["y"] - q["v"] * t) % (H + 40) - 20
        E.blit(f, dot(q["r"]), x - q["r"]*2, y - q["r"]*2, q["a"] * (.6 + .4 * math.sin(1.3*t + q["ph"])))
    f *= VIG
    for p in PH: E.draw_phrase(f, p, t)
    logo(f, t)
    f += GR[int(t * FPS) % 6]
    fade = EASE["soft"](min(1, t / .4)) * (1 - EASE["in_cubic"](max(0, (t - (TL.END - .45)) / .45)))
    f *= fade
    return np.clip(f, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        ts = [float(x) for x in sys.argv[3:]]; ims = [Image.fromarray(render(t)).resize((270, 480)) for t in ts]
        cols = 6; rows = math.ceil(len(ims)/cols); sh = Image.new("RGB", (270*cols, 480*rows))
        for i, im in enumerate(ims): sh.paste(im, ((i % cols)*270, (i//cols)*480))
        sh.save(sys.argv[2])
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(int(round(t0*FPS)), int(round(t1*FPS))): enc.stdin.write(render(i / FPS).tobytes())
        enc.stdin.close(); enc.wait()
