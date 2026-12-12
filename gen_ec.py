# -*- coding: utf-8 -*-
"""Builds DATA (scenes, phrases, word layout, timings) for EffectCraft from the same timeline/layout used earlier."""
import sys, json, numpy as np, cv2
sys.path.insert(0, "/home/claude/proj")
import timeline as TL, engine as E
from PIL import Image
SC = TL.build()
def pal_at(t):
    cur = SC[0]
    for s in SC:
        if s["b"] <= t + .3: cur = s
    return cur["pal"]
PH = E.build_phrases("/home/claude/proj/words.json", TL.ZONES, pal_at)
FONT = {"key": "Beiruti-ExtraBold", "emo": "PlaypenSansArabic-Medium", "text": "Beiruti-Medium", "soft": "Montserrat-Arabic-Medium"}
f3 = lambda c: [round(x/255, 4) for x in c]
phr = []
for p in PH:
    items = []
    for it in p["items"]:
        w = it["w"]; sp = it["spr"]
        items.append(dict(t=w["text"], role=it["role"], size=it["size"], font=FONT[it["role"]], cx=round(it["x"]+sp["ox"]+sp["adv"]/2, 1),
                          base=round(it["y"]+sp["oy"], 1), adv=round(sp["adv"], 1), t0=w["t0"], t1=w["t1"]))
    phr.append(dict(seg=p["key"][0], pi=p["key"][1], tin=round(p["tin"], 3), texit=round(p["texit"], 3), tend=round(p["tend"], 3), cy=p["cy"], bh=round(p["bh"]),
                    mode=p["mode"], k0=f3(p["pal"]["key"][0]), k1=f3(p["pal"]["key"][1]), tc=f3(p["pal"]["text"]), sc=f3(p["pal"]["soft"]), items=items))
scenes = []
for s in SC:
    d = dict(s["d"]); scenes.append(dict(kind=d["kind"], src=d["src"], s0=d.get("s0"), s1=d.get("s1"), speed=d.get("speed"), kb=d.get("kb"), path=d.get("path"),
                                         t0=round(s["t0"], 3), t1=round(s["t1"], 3), b=round(s["b"], 3), trans=s["trans"], td=s["td"], ease=s["ease"], pal=s["pal"]))
tm = TL.anchor(14, 0) - .1
# assets with alpha
g = np.asarray(Image.open(E.U + "1000411325.jpg").convert("L"), np.float32); a = np.clip((205 - g) / 120, 0, 1); ys, xs = np.where(a > .3)
a = a[ys.min():ys.max()+1, xs.min():xs.max()+1]
logo = np.dstack([np.full(a.shape + (3,), E.IVORY, np.float32), a[..., None] * 255]).astype(np.uint8)
Image.fromarray(logo, "RGBA").save("logo.png")
n = 560; yy, xx = np.mgrid[:n, :n] - n/2; al = np.exp(-(xx**2 + yy**2) / (2 * 120**2)) * .62
Image.fromarray(np.dstack([np.full((n, n, 3), E.INK, np.uint8), (al[..., None]*255).astype(np.uint8)]), "RGBA").save("halo.png")
r = np.zeros((420, 420), np.float32); cv2.circle(r, (210, 210), 200, 1.0, 3, cv2.LINE_AA)
Image.fromarray(np.dstack([np.full((420, 420, 3), (205, 240, 240), np.uint8), (r[..., None]*255).astype(np.uint8)]), "RGBA").save("ring.png")
DATA = dict(scenes=scenes, phrases=phr, logoW=int(logo.shape[1]), tm=round(tm, 3), end=TL.END, img=E.U + "1000411551.jpg")
open("data.js", "w").write("var DATA = " + json.dumps(DATA, ensure_ascii=False) + ";\n")
print(len(scenes), "scenes", len(phr), "phrases", sum(len(p["items"]) for p in phr), "words; logo", logo.shape)
