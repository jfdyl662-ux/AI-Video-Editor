# -*- coding: utf-8 -*-
"""Editable timeline: scenes, transitions, text zones. Times come from anchors in the aligned narration (words.json)."""
import json
U = "/mnt/user-data/uploads/"
C = lambda n: f"{U}10004115{n}.mp4"
WORDS = json.load(open("/home/claude/proj/words.json", encoding="utf-8"))
def anchor(seg, ph): return next(w["t0"] for w in WORDS if w["seg"] == seg and w["phrase"] == ph)
END = 105.3
# (anchor, transition kind, duration, transition easing, pal, scene dict)
SCENES = [
 (None,   None,        0,   None,    "ice",  dict(kind="clip", src=C(46), s0=0, s1=4.03, speed=.62, kb=(1.04, 1.14, (.5, .5)))),
 ((2, 0), "bloom",     .70, "in_out","ice",  dict(kind="clip", src=C(47), s0=0, s1=5.03, speed=.80, kb=(1.05, 1.15, (.5, .55)))),
 ((2, 4), "zoom",      .60, "in_out","orb",  dict(kind="clip", src=C(53), s0=0, s1=4.03, speed=1.0, kb=(1.02, 1.10, (.5, .6)))),
 ((3, 0), "flash",     .60, "in_out","warm", dict(kind="clip", src=C(48), s0=0, s1=5.03, speed=.75, kb=(1.05, 1.17, (.5, .42)))),
 ((4, 0), "wipe",      .70, "in_out","ice",  dict(kind="clip", src=C(55), s0=0, s1=5.03, speed=.60, kb=(1.04, 1.13, (.5, .6)))),
 ((5, 0), "blurscale", .60, "in_out","lab",  dict(kind="clip", src=C(49), s0=0, s1=3.4,  speed=.55, kb=(1.05, 1.15, (.45, .5)))),
 ((6, 0), "slice",     .50, "in_out","lab",  dict(kind="clip", src=C(49), s0=3.0, s1=5.03, speed=.42, kb=(1.06, 1.16, (.55, .5)))),
 ((7, 0), "whipleft",  .45, "whip",  "lab",  dict(kind="clip", src=C(50), s0=0, s1=2.2,  speed=.32, kb=(1.04, 1.12, (.5, .55)))),
 ((7, 3), "scale",     .45, "in_out","lab",  dict(kind="clip", src=C(50), s0=2.2, s1=3.7, speed=.30, kb=(1.04, 1.13, (.5, .5)))),
 ((8, 0), "scale",     .45, "in_out","lab",  dict(kind="clip", src=C(50), s0=3.6, s1=5.03, speed=.28, kb=(1.04, 1.13, (.5, .55)))),
 ((9, 0), "whipup",    .50, "whip",  "warm", dict(kind="image", src=U+"1000411551.jpg", path="tyson")),
 ((11, 0),"lightwipe", .60, "in_out","lab",  dict(kind="clip", src=C(52), s0=0, s1=4.03, speed=.60, kb=(1.05, 1.15, (.5, .45)))),
 ((12, 0),"iris",      .70, "in_out","orb",  dict(kind="clip", src=C(54), s0=0, s1=4.03, speed=.62, kb=(1.03, 1.12, (.5, .6)))),
 ((14, 0),"bloom",     .80, "in_out","ice",  dict(kind="clip", src=C(46), s0=0, s1=4.03, speed=.80, kb=(1.03, 1.10, (.5, .5)))),
]
# text zones per speech segment: (center-y, alignment) per phrase. Faces (548, 552) keep text in top/bottom thirds.
ZONES = {
 0:[(560,'c'),(700,'c')], 1:[(540,'c'),(700,'c')],
 2:[(330,'r'),(850,'l'),(560,'c'),(330,'l'),(660,'c')],
 3:[(300,'r'),(850,'c'),(300,'l'),(870,'r')],
 4:[(330,'r'),(600,'c'),(850,'l'),(600,'c')],
 5:[(330,'r'),(860,'c'),(330,'l')], 6:[(330,'r'),(860,'r'),(330,'l'),(860,'c')],
 7:[(330,'c'),(860,'r'),(330,'l'),(860,'c'),(330,'r')], 8:[(860,'c'),(330,'l'),(860,'r')],
 9:[(840,'c'),(840,'r'),(840,'c'),(840,'r')], 10:[(300,'c'),(300,'r'),(300,'c'),(300,'l')],
 11:[(300,'r'),(870,'c'),(300,'l'),(870,'r'),(870,'c')],
 12:[(420,'c'),(560,'c')], 13:[(420,'c'),(560,'c')],
 14:[(290,'c'),(400,'c'),(520,'c')], 15:[(880,'c'),(880,'c')],
}
def build():
    b = []; 
    for a, *_ in SCENES: b.append(0.0 if a is None else anchor(*a))
    d = [s[2] for s in SCENES]
    scenes = []
    for i, s in enumerate(SCENES):
        t0 = 0.0 if i == 0 else b[i] - d[i]/2
        t1 = END if i == len(SCENES)-1 else b[i+1] + d[i+1]/2
        dd = dict(s[5])
        if dd.get("path") == "tyson":
            br = anchor(10, 0); ps = br - .95 - t0; pe = ps + 1.35; tot = t1 - t0
            dd["path"] = [(0, 1.30, .38, .28, "cam"), (ps, 1.40, .38, .30, "cam"), (pe, 1.34, .56, .82, "late"), (pe + 4.4, 1.26, .55, .80, "cam"), (tot, 1.05, .5, .6, "cam")]
        scenes.append(dict(d=dd, t0=t0, t1=t1, pal=s[4], b=b[i], trans=s[1], td=s[2], ease=s[3]))
    return scenes
