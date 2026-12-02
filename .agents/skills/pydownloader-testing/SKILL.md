---
name: pydownloader-testing
description: Add or run unit tests for PyDownloader's Python source package, especially path handling, resolvers, providers, and converters.
---

# PyDownloader testing

- The installable package lives under `src/pydownloader`; pytest adds `src` to the import path from `pyproject.toml`.
- Put deterministic unit tests in `tests/unit/`. Existing tests outside that folder are experiments, not a maintained suite.
- Run `uv run pytest` for the suite and `uv run ruff check` for linting.
- Keep unit tests offline: use fakes or mocks for YouTube, SoundCloud, network access, and ffmpeg. Use `tmp_path` for filesystem tests.
- Never read, print, copy, or add the credential files under the legacy `tests/` tree. Do not move them into the new suite.
- Check `git status` before editing; preserve existing work and do not restore or delete files as cleanup.
