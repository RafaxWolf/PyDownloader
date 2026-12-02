---
name: pydownloader-review
description: Review PyDownloader changes for Python packaging, download-provider, converter, and filename consistency issues.
---

# PyDownloader code review

Review the changed code in the context of `src/pydownloader` and report actionable findings before stylistic suggestions.

- The app wires providers to converters; provider and converter resolvers choose the first object whose `supports()` returns true.
- `sanitize_filename()` defines on-disk names. Keep provider `download()` output and `get_filename()` consistent so conversion and deletion address the downloaded file.
- YouTube uses `pytubefix`; SoundCloud uses `yt_dlp`; converters use `pydub` and require ffmpeg. Keep network and media-tool behavior out of unit tests unless explicitly requested.
- Check packaging too: the console-script target must exist, `src` imports must use the `pydownloader` package, and runtime imports must be declared in `pyproject.toml`.
- This checkout has a user-maintained, uncommitted source-layout reorganization. Inspect `git status` and the actual import paths before suggesting moves or restoring files.
- Legacy experiments and credential-bearing files under `tests/` and `deprecated/` are not production modules. Never expose or copy their secrets.
- The project memory documents a separate Node/TypeScript migration checkout. Keep this Python checkout separate unless the user explicitly changes that direction.
