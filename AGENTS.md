# AGENTS.md

Interactive CLI music downloader (YouTube + SoundCloud) with audio format conversion. Banner says "Version 3.0".

## Setup & run

- Python 3.13 venv lives at `venv/` (gitignored). On Windows/PowerShell:
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned; .\venv\Scripts\Activate.ps1`
- Entry point: `app.py` — interactive menu. Downloads go to `Audio/` (gitignored).
- No tests, linter, or typecheck config exists. Smoke-check with `python app.py` or by importing the module.

## Architecture

`app.py:69-98` wires a plugin pattern together:
- List providers at `app.py:21-24`; URL is mapped to a provider by `core/services/provider_resolver.py`.
- `BaseProvider` (ABC: `supports`/`download`/`search`) implemented in `core/providers/`. YouTube uses `pytubefix` (`client="WEB_MUSIC"`); SoundCloud uses `yt_dlp`.
- Download -> pick converter by format via `core/services/converter_resolver.py` -> `convert()` (pydub) -> optional delete of original.

## Gotchas

- `core/providers/soundcloud_provider.py` needs `yt_dlp` — `yt-dlp` is in `requirements.txt` (was missing before).
- Two converter trees: `core/converters/` (used by `app.py`) vs. legacy top-level `converters/` (standalone scripts, Spanish prompts, m4a batch conversion). Extend only `core/converters/`.
- `core/` intentionally has no `__init__.py` — `.gitignore` has `*__init__.py`, and packages work via Python namespace packages. Do not add/commit one.
- On-disk names go through `sanitize_filename()` in `core/services/path_service.py` (Windows-invalid chars, trailing dots/spaces, reserved names). Both providers build the same name in `download()` and `get_filename()`; if you touch naming, keep those in sync or the convert/delete steps in `app.py:76-87` will miss the file.
- `frontend/` is a gitignored Flask stub (`server.py` binds `0.0.0.0:80`, `/download` is unimplemented). Not part of the CLI flow.
- `tests/` and `deprecated/` are experiments, not a suite. `tests/` contains committed real credentials (e.g. `tidal/tidal-oauth.json`, `soundcloud-oauth.json`, `spotify/config.json`, `soundcloud/.env`) — treat as sensitive; do not add new API secrets to the repo.
- `requirements.txt` is a snapshot of the working venv (`pip freeze`); keep pins in sync when deps change.