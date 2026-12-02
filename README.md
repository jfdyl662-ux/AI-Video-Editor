# AI Video Editor

Cloud-first Arabic short-form video editing workspace built around the open-source [EffectCraft](https://github.com/storytold/effectcraft) rendering engine.

## Cloud development (GitHub Codespaces)

1. Open this repository on GitHub.
2. Select **Code → Codespaces → Create codespace on main**.
3. The dev container installs Rust tooling and the native libraries needed to build EffectCraft.
4. In the terminal, run:

```bash
git clone --depth 1 https://github.com/storytold/effectcraft.git /tmp/effectcraft
cd /tmp/effectcraft
cargo build --release -p effectcraft-cli
cargo run --release -p effectcraft-cli -- render --out /tmp/effectcraft-demo.mp4
```

The final command renders EffectCraft's built-in demo headlessly. It is an engine smoke test, not the user's finished edit.

## Current scope

- Cloud development container configuration.
- GitHub Actions build check for the EffectCraft CLI.
- Next stage: a repeatable render pipeline that accepts narration, script, visual assets and an edit brief, then exports a vertical MP4.

## Important

EffectCraft is an actively developed alpha project. This repository does not yet contain a finished editing interface or an automated AI editing agent. Do not upload private or sensitive media to public workflows.
