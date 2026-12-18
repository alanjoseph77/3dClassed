# Source

- From: https://github.com/pedrambuilds/youtube-agent-skill (`skills/yt-retention`), commit `81ff0e012a2375c3edb882eb546e4f2f8bd9b289`
- Licence: MIT (copied as `LICENSE`), © 2026 pedrambuilds. Part of a pack of twelve `yt-*` skills.
- Left out: the repo's README, plugin manifests and `examples/` sample files.
- Needs here: Python 3 (no packages). `yt-thumb` and `yt-shorts` also need ffmpeg/ffprobe (installed in cloud sessions).
  `yt-retention`, `yt-reply`, `yt-stats` and `yt-plan` read YouTube Studio through the Claude in Chrome connector, so they only work
  where that is connected (Claude desktop app), not in a plain cloud session. Saved voice/channel notes go to `~/.claude/youtube/`,
  which a fresh cloud container does not keep.
- Checked before copying: scripts use only the standard library, make no network calls, and run only ffmpeg/ffprobe on local files.
  Nothing posts to YouTube without the owner's yes.
