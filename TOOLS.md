# Tools registry and how to navigate between them
Use this before every episode. Each entry says what to take, how to fetch it, what was verified, and what to avoid. Record the version/commit you used in the episode's `status.md`.

## Decision table
| Situation | Use |
|---|---|
| Low-resource sandbox (≈1 CPU, 3 GB), clips already exist, need a finished video now | **Python pipeline** (`series/engine/python_pipeline`) — verified end-to-end |
| Owner wants an editable After Effects-style project (graph editor, layers) | **EffectCraft** (project generator in `series/engine/effectcraft`) — built, frames not yet reviewed |
| Method: treatment-first, pacing, sound design, mastering, review loop | **lemo-opuscar** DIRECTOR.md / TECHNIQUE.md — read and borrow *methods* |
| Whole film drawn from scratch in code (no owner clips), on the owner's own machine with Claude Code | **lemo-opuscar** as a tool (not tested here) |
| Final audio | ffmpeg two-pass `loudnorm` to −14 LUFS (technique from lemo-opuscar) |

## 1. Owner's repo — `jfdyl662-ux/AI-Video-Editor`
- Read with the GitHub MCP (`get_file_contents`). Contents seen: `.devcontainer/ .github/ README.md assistant-motion/ (render.py: PIL, 720×1280@24) colab/ docs/`.
- Rules: never overwrite those; new work goes under `series/`. In the first session the MCP connection had **no write permission** (403 on branch creation) — deliver a zip or ask the owner to grant write access.

## 2. EffectCraft — `storytold/effectcraft` (Rust, MIT OR Apache-2.0, alpha)
- Latest release: GitHub MCP `get_latest_release` (the REST API is rate-limited from the sandbox). Seen: v0.26.0.
- Fetch (worked): `curl -sL -o ec.tgz https://github.com/storytold/effectcraft/releases/download/v<ver>/effectcraft-<ver>-linux-x86_64.tar.gz` (≈100 MB) → `bin/effectcraft-cli`. Other formats: AppImage/deb/rpm/flatpak, macOS dmg + CLI zip, Windows msi/zip, web build.
- Read next (raw URLs under `https://raw.githubusercontent.com/storytold/effectcraft/main/`): `README.md`, `docs/effects.md` (308 effects, ids `ec.<category>.<name>`, addable by display name), `docs/agents.md`, `docs/control-protocol.md`, `docs/gaps.md`, `ROADMAP.md`; repo ships `.mcp.json`; `effectcraft-cli mcp` is an MCP server.
- CLI: `info | commands | exec | run | props | get | set | render-frame | render | script FILE.jsx | replay | mcp`. Scripting uses an After Effects-style object model (see INSTRUCTIONS §5B for verified calls and the Bezier→ease formula).
- Caveats: project says it is alpha, ~45 % to production-ready, macOS best tested, Linux/Windows had basic interaction bugs; `.aep` import exists but unverified here. Software render ≈0.5–0.9 s/frame in the sandbox.

## 3. lemo-opuscar — `lemomo-ai/lemo-opuscar` (verified to exist; not installed)
- What: library of code-rendered film styles + director method + shared tools, built to be driven by Claude Code (plugin marketplace "lemolab", or `git clone` and run `claude` inside). Star count/style count differ by source (43 vs 99 styles) — don't quote a number.
- Reading order: `DIRECTOR.md` (method) → `TECHNIQUE.md` (pipeline) → `core/README.md` (every command/flag) → `AGENTS.md` (workflow) → one `styles/<slug>/STYLE.md` and its `DEMO.md`. Fetch via GitHub MCP `get_file_contents` (read at the time of writing: DIRECTOR.md, TECHNIQUE.md).
- **Take (methods, rewritten in our own words):**
  - Write a `TREATMENT.md` *before* animating: 3 candidate structures, logline, benchmark (what to learn / what not to take), shot list with reasons, beat sheet, cue map, sound-design table.
  - Pacing: hold each subtitle ≥1.8 s and ≥ spoken line + 0.6 s; hold titles ≥4 s; vary pace (accelerate/decelerate, give one breath); at least two near-silences before the turn; use sound as transition (J/L-cuts). Their reading-time formulas are for English/Chinese — don't apply them to Arabic unchanged.
  - One timeline file as the single source of truth for picture, sound, subtitles; deterministic frames (no unseeded randomness).
  - Review loop: contact sheets every 1–2 s, 0.2 s strips of key actions, one full-speed viewing with sound; `ebur128`, `blackdetect` on the final file.
  - Delivery: `<name>.mp4` + `poster.jpg` + `.srt` + `TREATMENT.md` + `CREDITS` (every third-party asset and licence) + a one-command `build.sh`; loudness ≈ −14 LUFS via two-pass `loudnorm`.
  - Rights: references teach grammar only; no copying characters/designs/melodies; use the user's logos/footage only when they have the right.
- **Don't expect to run it in a restricted sandbox:** needs Node 20+, ffmpeg 7+, Python 3.11+, a headless browser (npm) and model downloads (Kokoro/Whisper from Hugging Face; edge-tts needs internet). HF was unreachable in the first sandbox. Verify before promising.
- **Licence:** code MIT; docs CC BY-NC 4.0 (non-commercial) — paraphrase and link, don't paste its docs into a commercial channel's repo; demo films CC BY 4.0. Their "no sign-off" grep rule is irrelevant to our films.

## 4. Navigation protocol (what an agent does at the start of an episode)
1. Read `series/episodes/<ep>/status.md` (state + NEXT STEP).
2. Check what the environment can do (CPU/RAM, network allow-list, ffmpeg, Pillow RAQM, GitHub write access) and pick from the decision table.
3. If a tool is chosen: look up its latest version (GitHub MCP), fetch it as above, read its docs in the listed order, smoke-test with a 1-second render before planning a long one.
4. Write the treatment (§3) in the episode folder, then build.
5. Log in `status.md`: tool + version/commit, what ran, what was verified, what failed, loudness measurements, next step.

## 5. Known gaps in the first delivery
- ep01 audio was **not** loudness-normalized (voice + quiet whooshes only). Run two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` on the final and check with `ebur128`.
- No `.srt`, `poster.jpg`, `TREATMENT.md` or `CREDITS` were produced for ep01 yet (the YouTube series needs them).
