"""Cubic-Bezier easing library. Every motion in the film references a named curve here."""
def bezier(x1, y1, x2, y2):
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(26):
            t = (lo + hi) / 2
            cx = 3*(1-t)**2*t*x1 + 3*(1-t)*t*t*x2 + t**3
            if cx < x: lo = t
            else: hi = t
        t = (lo + hi) / 2
        return 3*(1-t)**2*t*y1 + 3*(1-t)*t*t*y2 + t**3
    return f
EASE = {
    "linear":   lambda x: min(1, max(0, x)),
    "out_expo": bezier(.16, 1, .3, 1),        # sharp entrance, long settle  (key words)
    "out_cubic":bezier(.22, 1, .36, 1),       # standard entrance            (normal words)
    "out_quart":bezier(.25, 1, .5, 1),
    "out_back": bezier(.34, 1.56, .64, 1),    # light overshoot              (emphasis only)
    "in_cubic": bezier(.64, 0, .78, 0),       # accelerating exit
    "in_out":   bezier(.65, 0, .35, 1),       # balanced
    "soft":     bezier(.45, 0, .2, 1),        # calm fade (connector words)
    "whip":     bezier(.76, 0, .24, 1),       # violent mid-speed, soft ends (whips / logo move)
    "cam":      bezier(.4, 0, .2, 1),         # camera drift
    "late":     bezier(.7, 0, .15, 1),        # long hold then fast (image pan)
}
