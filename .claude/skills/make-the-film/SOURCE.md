# Source

- Origin: https://github.com/JamesDimachkie/make-the-film (Apache-2.0, see `LICENSE`)
- Commit: 04f6df4952349a4f6a3abfb4e542f7e1d3817f78
- Copied: `skills/make-the-film/SKILL.md` and `TOOLING.md` unchanged, plus `examples/prompts.md` as `EXAMPLE-PROMPTS.md`.
- Left out: README banner and preview media, CI workflow and its checker script, CHANGELOG, CONTRIBUTING, SECURITY.
- What it is: a short working method (find what happens, test your biggest doubt, build a workprint with synced sound, look and fix, verify the delivered file). It has no code, hooks, installers or auto-updates.
- Here: the cloud container has no GPU and ffmpeg 6.1, so prefer light 2D, vector, pixel or canvas renderers for fast look-and-fix passes (see CLAUDE.md). The agent cannot hear audio: measure levels and sync, and say the mix is unheard.
