# Video series workflow (handoff between AI agents)

The owner makes a YouTube series. Each episode = narration audio + script text + AI-generated clips + shared brand (mark, fonts). One AI starts an episode, another may finish it, so **everything needed to continue lives in the episode folder as notes**.

## Reading order for an agent
1. `AGENTS.md` (repo root) → this file
2. `series/INSTRUCTIONS.md` — how to edit (sync, typography, Bezier motion, transitions, rendering, lessons)
3. `series/TOOLS.md` — registry of tools/repos to navigate to (EffectCraft, lemo-opuscar, owner's repo), decision table, navigation protocol
4. `series/brand/brand.md` — mark, palette, fonts and their roles (shared by all episodes)
5. `series/episodes/<episode>/status.md` — **current state and the NEXT STEP**; then `script.md`, `assets.md`

## When the owner sends a new script
1. Copy `episodes/TEMPLATE` to `episodes/epNN-short-slug/`.
2. Save the script in `script.md` **verbatim** (never rewrite it; list any inconsistencies you notice in `status.md` instead).
3. Fill `assets.md` (which clip/image covers which beat; where each file is stored).
4. Set `status.md` → `script received`, write the next step. Continue with `INSTRUCTIONS.md` if you have the media; otherwise leave the note for the next agent.

## Rules
- Never edit the owner's original files; add folders only. Work on a branch / PR when you can.
- Media (mp4/mp3/fonts/psd) is **not** committed (size). `assets.md` records where it is; the owner places it in `episodes/<ep>/assets/` (git-ignored) or shares a link.
- End every session by updating `status.md`: what is done, what is verified vs. not, commands used, open issues, next step.
- Be honest about uncertainty (word timing is approximate ±0.1 s unless a real ASR was used). Never fabricate scientific/historical imagery or data.
- Reply to the owner in Arabic.

## Layout
```
series/
  README.md  INSTRUCTIONS.md  TOOLS.md
  brand/brand.md
  engine/python_pipeline/   # verified end-to-end renderer (Pillow RAQM + OpenCV + ffmpeg)
  engine/effectcraft/       # EffectCraft project generator (built, frames NOT yet reviewed)
  episodes/TEMPLATE/  episodes/ep01-nine-stories/
```
