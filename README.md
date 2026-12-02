# AI Video Editor

Cloud-first Arabic short-form video editing workspace combining [EffectCraft](https://github.com/storytold/effectcraft) for compositing/rendering experiments with [Freefield](https://github.com/neuregex/freefield) for open-weight image, video, VFX and audio workflows built on ComfyUI.

## Cloud development (GitHub Codespaces)

1. Open this repository on GitHub.
2. Select **Code → Codespaces → Create codespace on main**.
3. The dev container installs Rust, FFmpeg, Node.js 22 and Python, then clones Freefield to `/workspaces/freefield` and installs its Node dependencies.
4. Freefield's source is available in the Codespace at `/workspaces/freefield`. Its app catalog and workflows can be inspected and validated there.
5. EffectCraft can be built separately using the commands below.

## Freefield integration

Freefield is an external engine dependency, not copied into this repository. The `.github/workflows/freefield-integration.yml` workflow checks out the upstream project on every push/PR and runs its catalog validation, tests and TypeScript type-check.

**The Freefield source integration is validated.** The workflow completed successfully: catalog validation, all 86 tests, and TypeScript type-check passed.

Actual AI generation requires a separate GPU backend, model storage, and any required Hugging Face license/token access. Codespaces and ordinary GitHub-hosted Actions runners do not provide the dedicated GPU environment required for its video models.

**Next deployment step:** follow [our Freefield GPU setup guide](docs/FREEFIELD-CLOUD-SETUP.md). It documents the official RunPod deployment, GPU/storage requirements, video model packs and safe handling of tokens. GPU rental is paid and is not started automatically.

## EffectCraft smoke test

```bash
git clone --depth 1 https://github.com/storytold/effectcraft.git /tmp/effectcraft
cd /tmp/effectcraft
cargo build --release -p effectcraft-cli
cargo run --release -p effectcraft-cli -- render --out /tmp/effectcraft-demo.mp4
```

This renders EffectCraft's built-in demo headlessly. It is an engine smoke test, not the user's finished edit.

## Current scope and limitations

- Codespaces setup for EffectCraft plus Freefield source/dependencies.
- GitHub Actions validation of the upstream Freefield catalog, tests and types.
- EffectCraft CLI smoke-test workflow.
- GPU inference and model weights are not installed by these checks.
- A unified editing agent that automatically turns narration, a script and reference footage into a finished MP4 is still a separate development stage.

Never upload private or sensitive media to public workflows.
