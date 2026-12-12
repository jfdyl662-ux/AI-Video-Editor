# -*- coding: utf-8 -*-
import numpy as np, cv2, json, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from easing import EASE
W, H, FPS = 720, 1280, 24
U = "/mnt/user-data/uploads/"
BEIRUTI, MONT, PLAYPEN = U+"Beiruti-VF.ttf", U+"Montserrat-Arabic-Medium.ttf", U+"PlaypenSansArabic-VF.ttf"
INK = (8, 14, 20); IVORY = (246, 243, 234)
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
PALETTES = {  # key-word gradient (top, bottom), body text, connector text  -- derived from the footage grade + identity
    "ice":  dict(key=(hexc("D6FAF4"), hexc("5CC3E6")), text=IVORY, soft=hexc("A9CBD3")),
    "warm": dict(key=(hexc("FFE7BC"), hexc("F2A25A")), text=hexc("FBF1E1"), soft=hexc("DDBE95")),
    "lab":  dict(key=(hexc("A8F5E4"), hexc("F4E6BF")), text=IVORY, soft=hexc("A9CBD3")),
    "orb":  dict(key=(hexc("FFE9C2"), hexc("7FD6E6")), text=IVORY, soft=hexc("B5C9CF")),
}
SOFT = set("في من إلى عن التي الذي ثم بعد قبل ما أن على حول بين مع أي".split())
EMO = {"حياتهم", "حياة", "ابنته،", "سجنه،", "أُسرت", "خيبة", "أملها", "تؤرقه.", "تؤرقه"}
_fc = {}
def font(role, size):
    k = (role, size)
    if k not in _fc:
        path, wg = {"key": (BEIRUTI, 900), "text": (BEIRUTI, 520), "soft": (MONT, None), "emo": (PLAYPEN, 560)}[role]
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        if wg: f.set_variation_by_axes([wg])
        _fc[k] = f
    return _fc[k]
def strip(t): return "".join(c for c in t if c not in "،,…؟!.\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652")

def make_sprite(text, role, size, pal):
    f = font(role, size); l, t, r, b = f.getbbox(text, anchor="ls"); adv = f.getlength(text)
    pad = int(size * .4); w = int(max(r, adv) - min(l, 0)) + 2*pad; h = int(b - t) + 2*pad
    ox = pad - min(l, 0); oy = pad - t
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((ox, oy), text, font=f, fill=255, anchor="ls")
    ma = np.asarray(m, np.float32) / 255
    # fill: vertical gradient for key words, soft vertical tint for text, flat for connectors
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    if role in ("key", "emo"):
        c0, c1 = np.array(pal["key"][0], np.float32), np.array(pal["key"][1], np.float32)
        top, bot = (oy - size*.8) / h, (oy + size*.35) / h
        k = np.clip((yy - top) / (bot - top), 0, 1); fill = c0 * (1-k) + c1 * k
    elif role == "text":
        c = np.array(pal["text"], np.float32); fill = np.broadcast_to(c * (1 - .06*yy), (h, w, 3))
    else:
        fill = np.broadcast_to(np.array(pal["soft"], np.float32), (h, w, 3))
    sw = max(2, size // 34)  # thin ink outline for clarity, no heavy shadow
    mo = Image.fromarray((ma*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*sw+1))
    outline = np.asarray(mo, np.float32) / 255 * .55
    shadow = np.asarray(Image.fromarray((ma*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(size*.07)), np.float32) / 255 * .38
    sh = np.zeros_like(shadow); d = int(size*.04); sh[d:] = shadow[:h-d]
    a_bg = np.clip(np.maximum(outline, sh), 0, 1); 
    # compose: ink layer then fill
    rgb = np.array(INK, np.float32)[None, None, :] * (1 - ma[..., None]) + fill * ma[..., None]
    alpha = np.clip(a_bg + ma - a_bg*ma, 0, 1)
    spr = np.dstack([rgb, alpha*255]).astype(np.uint8)
    return dict(img=spr, adv=adv, ox=ox, oy=oy, size=size)

def blit(frame, spr, x, y, alpha=1.0):
    h, w = spr.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x+w), min(H, y+h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    s = spr[y0-y:y1-y, x0-x:x1-x]
    a = (s[..., 3:4].astype(np.float32) / 255) * alpha
    roi = frame[y0:y1, x0:x1]
    roi[:] = roi * (1 - a) + s[..., :3].astype(np.float32) * a

def shift_rise(img, s):  # mask-reveal: content rises from below its own box
    h = img.shape[0]; s = int(max(0, min(h, s)))
    if s == 0: return img
    out = np.zeros_like(img); out[s:] = img[:h-s]; return out
def shift_drop(img, s):
    h = img.shape[0]; s = int(max(0, min(h, s)))
    if s == 0: return img
    out = np.zeros_like(img); out[:h-s] = img[s:]; return out

# ---------------------------------------------------------------- phrases / layout
ZONES = None
def build_phrases(words_json, zones, scene_pal_at):
    ws = json.load(open(words_json, encoding="utf-8")); phrases = {}
    for w in ws: phrases.setdefault((w["seg"], w["phrase"]), []).append(w)
    keys = sorted(phrases); out = []
    for idx, k in enumerate(keys):
        words = phrases[k]; cy, align = zones[k[0]][k[1]]
        pal = PALETTES[scene_pal_at(words[0]["t0"])]
        has_key = any(w["key"] for w in words); nkey = sum(w["key"] for w in words)
        items = []
        for w in words:
            tok = strip(w["text"])
            if tok in SOFT and not w["key"]: role, size = "soft", 44
            elif w["key"]: role, size = ("emo", 92) if (strip(w["text"]) in {strip(e) for e in EMO}) else ("key", 112 if nkey <= 2 else 96)
            else: role, size = "text", (72 if has_key else 84)
            items.append(dict(w=w, role=role, spr=make_sprite(w["text"], role, size, pal), size=size))
        # greedy line breaking, RTL reading order = first word rightmost
        maxw = 600; lines = []; cur = []; curw = 0
        for it in items:
            gap = it["size"] * .26 if cur else 0
            if cur and curw + gap + it["spr"]["adv"] > maxw: lines.append(cur); cur = []; curw = 0; gap = 0
            cur.append(it); curw += gap + it["spr"]["adv"]
        lines.append(cur)
        lh = [max(i["size"] for i in ln) * 1.2 for ln in lines]; block_h = sum(lh)
        y = cy - block_h / 2
        for ln, hgt in zip(lines, lh):
            lw = sum(i["spr"]["adv"] for i in ln) + sum(max(a["size"], b["size"]) * .26 for a, b in zip(ln, ln[1:]))
            xr = {"c": W/2 + lw/2, "r": W-60, "l": 60 + lw}[align]
            base = y + max(i["size"] for i in ln) * .95
            for j, it in enumerate(ln):
                if j: xr -= max(ln[j-1]["size"], it["size"]) * .26
                it["x"] = xr - it["spr"]["adv"] - it["spr"]["ox"]; it["y"] = base - it["spr"]["oy"]; xr -= it["spr"]["adv"]
            y += hgt
        out.append(dict(key=k, items=items, cy=cy, bh=block_h, pal=pal, mode=["up", "side", "up", "down"][k[1] % 4]))
    for i, p in enumerate(out):
        nxt = out[i+1]["items"][0]["w"]["t0"] if i+1 < len(out) else 1e9
        last = p["items"][-1]["w"]
        p["tin"] = p["items"][0]["w"]["t0"] - .06
        hold_end = max(last["t0"] + .22, min(last["t1"] + .22, nxt - .30))
        p["texit"] = hold_end; p["tend"] = hold_end + .30 + .03*len(p["items"])
    return out

DUR = {"key": .52, "emo": .52, "text": .42, "soft": .36}
def draw_phrase(frame, p, t):
    if t < p["tin"] - .02 or t > p["tend"]: return
    life = np.clip((t - p["tin"]) / max(.5, p["texit"] - p["tin"]), 0, 1)
    drift = -14 * EASE["in_out"](life)                         # slow parallax float of the whole block
    # soft scrim behind the block for legibility (identity ink), fades with the phrase
    fa = EASE["soft"](np.clip((t - p["tin"]) / .4, 0, 1)) * (1 - EASE["in_cubic"](np.clip((t - p["texit"]) / .3, 0, 1)))
    if fa > 0:
        hh = int(p["bh"] + 330); y0 = int(p["cy"] - hh/2); ys = np.arange(y0, y0+hh)
        prof = np.sin(np.clip((ys - y0) / hh, 0, 1) * np.pi) ** 1.6 * .46 * fa
        a0, a1 = max(0, y0), min(H, y0+hh)
        if a1 > a0:
            f = frame[a0:a1]; f *= (1 - prof[a0-y0:a1-y0])[:, None, None]
            f += np.array([6, 18, 26], np.float32) * prof[a0-y0:a1-y0][:, None, None] * .5
    n = len(p["items"])
    for i, it in enumerate(p["items"]):
        w = it["w"]; role = it["role"]; tin = w["t0"] - (.05 if role in ("key", "emo") else .03)
        u = (t - tin) / DUR[role]
        if u <= 0: continue
        spr = it["spr"]["img"]; alpha = 1.0; dx = 0; dy = 0; sc = 1.0; blur = 0
        if role in ("key", "emo"):
            pe = EASE["out_expo"](u); sc = 1 + .16 * (1 - EASE["out_back"](u)) + .035 * EASE["out_cubic"](np.clip((t - tin) / max(.6, p["texit"] - tin), 0, 1))
            spr = shift_rise(spr, (1 - pe) * spr.shape[0] * .95); alpha = min(1, u * 5)
            if u < 1: dy = -(EASE["out_back"](u) - 1) * 0 + (1 - EASE["out_back"](u)) * 10
        elif role == "text":
            pe = EASE["out_cubic"](u); alpha = EASE["out_cubic"](min(1, u * 1.7))
            if p["mode"] == "up": spr = shift_rise(spr, (1 - pe) * spr.shape[0] * .8)
            elif p["mode"] == "down": spr = shift_drop(spr, (1 - pe) * spr.shape[0] * .8)
            else: dx = 42 * (1 - pe)
        else:
            pe = EASE["soft"](u); alpha = pe; dy = 14 * (1 - pe); blur = (1 - pe) * 5
        # exit (accelerating, staggered from the last word backwards)
        v = (t - (p["texit"] + .03 * (n - 1 - i))) / .30
        if v > 0:
            e = EASE["in_cubic"](v); alpha *= (1 - e); dy -= 30 * e
            if p["mode"] == "side": dx -= 30 * e
        if alpha <= .004: continue
        if blur > .3: spr = cv2.GaussianBlur(spr, (0, 0), blur)
        cx = it["x"] + spr.shape[1] / 2; cy_ = it["y"] + spr.shape[0] / 2
        if abs(sc - 1) > .002:
            spr = cv2.resize(spr, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        blit(frame, spr, cx + dx - spr.shape[1]/2, cy_ + dy + drift - spr.shape[0]/2, alpha)

# ---------------------------------------------------------------- sources
class Clip:
    cache = {}
    def __init__(self, path):
        if path not in Clip.cache:
            if len(Clip.cache) >= 3: Clip.cache.pop(next(iter(Clip.cache)))
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            Clip.cache[path] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        self.fr = Clip.cache[path]
    def at(self, ts):
        i = max(0, ts * FPS); n = len(self.fr) - 1
        if i >= n: return self.fr[n].astype(np.float32)
        i0 = int(i); a = i - i0
        return self.fr[i0] * (1 - a) + self.fr[i0+1] * a if a > .02 else self.fr[i0].astype(np.float32)

def kb(img, z, fx, fy):  # Ken-Burns crop with sub-pixel affine
    vw, vh = W / z, H / z
    x0 = min(max(fx * W - vw/2, 0), W - vw); y0 = min(max(fy * H - vh/2, 0), H - vh)
    M = np.float32([[z, 0, -x0*z], [0, z, -y0*z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

class Scene:
    def __init__(self, d): self.d = d; self.t0 = 0; self.t1 = 0
    def frame(self, t):
        d = self.d; tl = t - self.t0; dur = max(.1, self.t1 - self.t0)
        if d["kind"] == "clip":
            src = Clip(d["src"]).at(min(d["s1"], d["s0"] + d["speed"] * max(0, tl)))
            z0, z1, (fx, fy) = d["kb"]; z = z0 + (z1 - z0) * EASE["cam"](tl / dur)
            return kb(src, z, fx, fy)
        # image with keyframed camera path (each leg has its own bezier)
        img = self.img(); ks = d["path"]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= tl <= b[0] or b is ks[-1]:
                u = EASE[b[4]]((tl - a[0]) / max(1e-3, b[0] - a[0])); u = min(max(u, -.2), 1.2)
                z = a[1] + (b[1]-a[1]) * u; fx = a[2] + (b[2]-a[2]) * u; fy = a[3] + (b[3]-a[3]) * u
                if tl > ks[-1][0]: z, fx, fy = ks[-1][1:4]
                vel = abs(u - EASE[b[4]](((tl-1/FPS) - a[0]) / max(1e-3, b[0]-a[0]))) * FPS * abs(b[3]-a[3]) * 1.0
                fr = kb(img, z, fx, fy)
                k = int(min(60, vel * 90))
                if k > 2: fr = cv2.blur(fr, (1, k))        # vertical motion blur only at high pan speed
                return fr
        return kb(self.img(), *ks[0][1:4])
    def img(self):
        if not hasattr(self, "_img"):
            self._img = cv2.resize(np.asarray(Image.open(self.d["src"]).convert("RGB")), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        return self._img

# ---------------------------------------------------------------- transitions (A,B float32 frames, p eased 0..1)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def mix(A, B, m): return A * (1 - m[..., None]) + B * m[..., None]
def T_bloom(A, B, p, cx=W/2, cy=560):
    r = p * 1150; dist = np.hypot(XX-cx, YY-cy); m = smooth((r - dist) / 90 + .5)
    out = mix(A, B, m); ring = np.exp(-((dist - r) / 55) ** 2) * (1 - p*.4) * .55
    return out + ring[..., None] * np.array([190, 235, 235], np.float32)
def T_zoom(A, B, p):
    a = kb(A, 1 + .45 * p, .5, .5); b = kb(B, 1.35 - .35 * p, .5, .5)
    s = 10 * math.sin(math.pi * p) ; 
    if s > .5: a = cv2.GaussianBlur(a, (0, 0), s); b = cv2.GaussianBlur(b, (0, 0), s)
    m = np.full((H, W), smooth((p - .25) / .5), np.float32); return mix(a, b, m)
def T_flash(A, B, p):
    m = np.full((H, W), smooth((p - .3) / .4), np.float32)
    return mix(A, B, m) + 120 * math.sin(math.pi * p) ** 2 * np.array([.9, 1, 1], np.float32)
def T_wipe_up(A, B, p, glow=False):
    edge = H * (1.25 - 1.35 * p); m = smooth((YY - edge) / 260 + .0)
    Ao = np.roll(A, int(-70 * p), 0); Bo = np.roll(B, int(90 * (1 - p)), 0)
    out = mix(Ao, Bo, m)
    if glow: out += (np.exp(-((YY - edge - 130) / 70) ** 2) * 70)[..., None] * np.array([1, .96, .85], np.float32)
    return out
def T_blurscale(A, B, p):
    s = 9 * math.sin(math.pi * p)
    a = cv2.GaussianBlur(A, (0, 0), s) if s > .5 else A; b = kb(cv2.GaussianBlur(B, (0, 0), s) if s > .5 else B, 1.07 - .07 * p, .5, .5)
    return mix(a, b, np.full((H, W), smooth(p), np.float32))
def T_slice(A, B, p):
    ang = XX * .35 + YY * 1.0; thr = -200 + p * (W*.35 + H + 400)
    m = smooth((thr - ang) / 36); Bo = np.roll(B, int(60 * (1 - p)), 1)
    out = mix(A, Bo, m); out += (np.exp(-((ang - thr) / 18) ** 2) * 90)[..., None] * np.array([.8, 1, 1], np.float32)
    return out
def T_whip(A, B, p, axis):
    n = W if axis == 1 else H; off = p * n
    k = int(1 + 150 * math.sin(math.pi * p) ** 1.2)
    a = np.roll(A, int(-off), axis); b = np.roll(B, int(n - off), axis)
    if k > 2:
        a = cv2.blur(a, (k, 1) if axis == 1 else (1, k)); b = cv2.blur(b, (k, 1) if axis == 1 else (1, k))
    m = (np.arange(n)[None, :] if axis == 1 else np.arange(n)[:, None]) >= (n - off)
    m = np.broadcast_to(m, (H, W)).astype(np.float32); return mix(a, b, m)
def T_scale(A, B, p):
    b = kb(B, 1.12 - .12 * p, .5, .5); return mix(A, b, np.full((H, W), smooth(p), np.float32))
def T_iris(A, B, p, cx=W/2, cy=830):
    r = p * 1250; dist = np.hypot(XX-cx, YY-cy); m = smooth((r - dist) / 5 + .5)
    ring = np.exp(-((dist - r) / 9) ** 2) * (1 - p) * .9
    return mix(A, kb(B, 1.1 - .1 * p, .5, .5), m) + ring[..., None] * np.array([210, 240, 240], np.float32) * .6
def transition(kind, A, B, p):
    return {"bloom": T_bloom, "zoom": T_zoom, "flash": T_flash, "wipe": T_wipe_up, "lightwipe": lambda a, b, q: T_wipe_up(a, b, q, True),
            "blurscale": T_blurscale, "slice": T_slice, "whipleft": lambda a, b, q: T_whip(a, b, q, 1), "whipup": lambda a, b, q: T_whip(a, b, q, 0),
            "scale": T_scale, "iris": T_iris}[kind](A, B, p)
