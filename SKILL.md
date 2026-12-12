---
name: arabic-kinetic-video-editor
description: Build a professional Arabic kinetic-typography / motion-graphics edit from user-supplied clips, narration audio, script text, fonts and a brand mark, with Bezier-eased word-by-word animation synced to the voice and directional transitions. Use whenever the user sends Arabic narration plus video clips/fonts/logo and asks for montage, مونتاج, تحريك نصوص, Kinetic Typography, Motion Graphics, Easing/Graph curves, subtitles that animate with the voice, or mentions EffectCraft, After Effects-style projects, or lemo-opuscar for video. Also use when asked to continue or tweak a previous edit of this kind.
---

# Arabic kinetic-typography video editor

Turns (clips + narration mp3 + script text + Arabic fonts + brand mark) into a finished vertical video where every word's motion has its own Bezier curve and scenes/transitions follow the voice. Everything below was learned by actually doing it in a sandbox (1 CPU, ~3 GB RAM, 300 s per bash call, limited network).

## 0. Ground rules
- Read the user's directive literally (curves are the top priority; no random zoom/appear-disappear; hierarchy: bold for key words, light for connectors; no fabricated science visuals).
- Never invent narration text. If the user gave only audio, ask for the script (see §2). Check the script's own claims against itself (the "nine stories" script named TEN people — flag such mismatches, don't silently edit).
- Don't touch the user's existing repo files; add new folders/branches only, and ask before pushing.
- Reply in the user's language (Arabic). Be explicit about what is verified vs. not.

## 1. Inspect inputs (do all of it first)
- `ffprobe` every clip/audio (size, fps, duration); contact sheets (`ffmpeg -vf fps=1,scale=180:-1,tile=5x1`) and *look* at them to assign clips to story beats and find where faces are (keep text off faces: use top/bottom thirds).
- Fonts: `fontTools` → family, weight axis (`fvar`), PostScript names, Arabic glyph coverage, duplicates (`cmp`). Roles: display (ExtraBold) for key words, medium for body, a light/neutral face for connectors, an expressive face only for a few emotional words; skip decorative fonts that don't fit and say why.
- Brand mark: turn black-on-white into ivory-on-alpha (alpha = clip((205-gray)/120)); palette = the mark's black/off-white + hues sampled from the footage (steel-teal, aqua, amber).
- Pillow must have RAQM (`features.check('raqm')`) for correct Arabic shaping; load variable fonts with `set_variation_by_axes([wght])`.

## 2. Sync to the voice (no ASR available offline)
Whisper/faster-whisper model downloads (HuggingFace) are blocked in the sandbox — verify with a quick try, don't assume. Without a model:
1. `ffmpeg -af silencedetect=noise=-32dB:d=0.28` → speech segments.
2. Ask the user for the script. Split it into phrases (commas/ellipses) and map phrases → segments in order; sanity check: ≈2 Arabic words/second per segment. If rates are consistent the mapping is right.
3. Within a segment distribute words by letter-count weights (+ pause weight at phrase ends), then snap boundaries to local minima of the 50 ms-smoothed dB envelope (±0.22 s at phrase pauses, ±0.07 s between words). Accuracy ≈ ±0.1 s — tell the user it is approximate and give them the editable `words.json`.
Reference: `scripts/python_pipeline/align.py`, `script_data.py` (mark key words with `*...*`; put prefixes inside the mark, never use tatweel ـ).

## 3. Design system
- Roles: `key` (112 px ExtraBold + vertical gradient from palette, thin ink outline), `text` (72–84 px medium, ivory), `soft` (connector words ≈44 px, tinted), `emo` (rare). Connector list: في من إلى عن التي الذي ثم بعد قبل ما أن على حول بين مع أي.
- Layout: max line width 600 px, RTL reading order = first word rightmost, centred / right / left alignment varied per phrase, zones top≈300, middle≈560–660, low≈850–880 (keep ≥250 px free at the bottom for reels UI). A soft ink scrim (≈44 % opacity, feathered) behind each phrase.
- Palettes per scene mood (ice / warm / lab / orb) so text colour follows the footage; never default to pure white/black.

## 4. Motion (the priority)
Named cubic-Bezier library (`scripts/python_pipeline/easing.py`): out_expo .16,1,.3,1 · out_cubic .22,1,.36,1 · out_back .34,1.56,.64,1 (overshoot, key words only) · in_cubic .64,0,.78,0 (exits) · in_out .65,0,.35,1 · soft .45,0,.2,1 · whip .76,0,.24,1 · cam .4,0,.2,1.
- Key word: mask-reveal rising from its baseline + scale 1.16→1 with overshoot, 0.52 s. Body word: reveal (up/down/side per phrase) 0.42 s. Connector: blur-fade 0.36 s. Phrase exit: accelerating (in_cubic) 0.30 s, staggered 30 ms from the last word backwards. Slow float/drift of the whole block, +3.5 % drift on key words.
- Scenes start at the first word of a narrative beat; each transition is centred on that time and *both* scenes keep moving through it. Kinds used: bloom/iris (circle reveal), zoom-through, flash dissolve, soft vertical wipe, blur-scale dissolve, diagonal slice, whip left/up with directional motion blur, scale dissolve. Motion blur only when fast.
- Slow-mo of short clips: speed ≥ ~0.3, frame-blend, then hold the last frame under a slow Ken-Burns push (focus clamped inside the frame). A still image = camera path with per-leg curves (e.g. cell → pitch).
- Logo: tiny at top; for the call-to-action it travels to centre with `whip`, ink halo behind it (it is invisible on bright light cores otherwise) and a ring pulse.

## 5. Two ways to render
### A) Python pipeline (verified end-to-end, produced the delivered video)
`scripts/python_pipeline/{timeline,engine,render}.py`: Pillow(RAQM) word sprites, OpenCV Ken-Burns + transitions, ffmpeg raw pipe. ≈0.08 s/frame → render in 35 s chunks (`python3 render.py clip T0 T1 out.mp4`), concat with `-c copy`, add synthesized whooshes (`anoisesrc` bandpassed, volume .16) under the voice with `amix normalize=0`, then re-encode for size (sandbox forces x264 veryfast/crf12 ≈ 150 MB per 35 s; `-b:v 7M` took ~3.5 min for 105 s). Spot-check frames from the *final* file.
### B) EffectCraft (storytold/effectcraft, Rust, MIT/Apache) — real After Effects-style project
- Get it: GitHub release asset `effectcraft-<ver>-linux-x86_64.tar.gz` (v0.26.0 worked via curl from github.com; the API is rate-limited, use the GitHub MCP `get_latest_release`). It contains `bin/effectcraft-cli`. Install fonts to `~/.fonts` + `fc-cache -f`.
- `effectcraft-cli --empty script build.jsx --save-as x.ecproj`, `render-frame --comp NAME --time S --out f.png`, `render --comp NAME --out f.mp4 [--start S --end S] --progress`. Software renderer: ~0.5–0.9 s per test frame at 720×1280 → plan many chunked renders.
- Verified in scripting: `importFile`, `addComp/addText/addSolid`, time-remap (hold after last key), `setTrackMatte(matte, TrackMatteType.ALPHA)` (gradient text), masks with feather (scrims), effects by display name ("Linear Wipe", "Iris Wipe", "Directional Blur", "Gaussian Blur", "Gradient Ramp", "Slider Control", "Drop Shadow", "Glow", "Vignette"), expressions, `setTemporalEaseAtKey`.
- **Bezier → keyframe ease** (matches the Python curves to 3 decimals): for a segment with Δv/Δt and curve (x1,y1,x2,y2): out speed = y1/x1·Δv/Δt, out influence = 100·x1; next key's in speed = (1−y2)/(1−x2)·Δv/Δt, in influence = 100·(1−x2). Pattern used: one slider per animation (P enter, Q exit, D drift) with eased keys; Position/Scale/Opacity/Wipe read it through expressions → one editable graph per word.
- Fonts that resolved: `Beiruti-ExtraBold`, `Beiruti-Medium`, `PlaypenSansArabic-Medium`, `Montserrat-Arabic-Medium` (names like `Beiruti_900wght` did NOT apply).
- Linear Wipe at 50 %: angle 0 keeps top, 90 keeps right, 180 keeps bottom, 270 keeps left → reveal from bottom = 180, right→left (RTL) = 90, from top = 0; Transition Completion = 100·(1−progress).
- Prefix text with U+200F so RTL punctuation lands correctly (set, but not visually verified yet).
- STATUS: `scripts/effectcraft/{gen_ec.py,ec_engine.jsx}` generated a 409-layer project in 8 s; **its frames have not been rendered/reviewed**. Treat as a starting point; render a few stills first and compare to path A before committing to a full render.

### C) HyperFrames (HTML+GSAP → MP4) — best candidate for new episodes
Verified on a 3 s Arabic test (shaping, RTL "!", Black-weight gradient text, CustomEase Bezier, `check`, render 4 s). Recipe and caveats in `references/tools.md` §2b; example in `scripts/hyperframes/`. Full episode not built yet.

## 6. Navigating between tools (read `references/tools.md` before every episode)
It holds the decision table, per-tool fetch recipes, what to take from EffectCraft and lemo-opuscar (methods: treatment-first, pacing, sound design, loudnorm −14 LUFS, review loop), licences, and the start-of-episode protocol. Short version: Python pipeline for fast verified output; EffectCraft for an editable project; lemo-opuscar for method (and as a tool only on the owner's own machine). Always look up the latest release with the GitHub MCP, smoke-test with a 1 s render, and log the version used. Build beside the owner's repo `jfdyl662-ux/AI-Video-Editor`, never over it (the MCP had no write permission in the first session → hand over a zip).

## 7. Delivery checklist
Real sources for scientific/historical visuals only if downloadable and licensed — sandbox can't fetch images; say so, never fabricate. Master the audio (two-pass loudnorm to −14 LUFS), also deliver `.srt`/poster/CREDITS for a YouTube series. Present the mp4 with `present_files`; end with: what was synced approximately, script inconsistencies, what's unverified, and offer to push code to a new branch.
