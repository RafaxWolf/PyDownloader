from pathlib import Path

import pytest

from pydownloader.core.services.path_service import (
    existing_path,
    sanitize_filename,
    verify_path,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("song<>:\"/\\|?*name.mp3", "songname.mp3"),
        ("  song.  ", "song"),
        ("CON.txt", "_CON.txt"),
        ("", "_"),
        (None, "_"),
    ],
)
def test_sanitize_filename(value, expected):
    assert sanitize_filename(value) == expected


def test_existing_path_creates_missing_directory(tmp_path):
    directory = tmp_path / "Audio"

    existing_path(directory)

    assert directory.is_dir()


def test_verify_path_uses_requested_directory(tmp_path):
    directory = tmp_path / "downloads"
    directory.mkdir()

    result = verify_path(str(directory))

    assert Path(result) == directory
    assert directory.is_dir()


def test_verify_path_defaults_to_audio_in_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    result = verify_path(None)

    assert Path(result) == tmp_path / "Audio"
    assert (tmp_path / "Audio").is_dir()
