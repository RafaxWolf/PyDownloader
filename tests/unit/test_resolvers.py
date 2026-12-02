import pytest

from pydownloader.core.services.converter_resolver import get_converter
from pydownloader.core.services.provider_resolver import get_provider


class Match:
    def __init__(self, value):
        self.value = value

    def supports(self, value):
        return value == self.value


def test_get_provider_returns_first_matching_provider():
    first = Match("other")
    expected = Match("url")

    assert get_provider("url", [first, expected]) is expected


def test_get_provider_raises_when_no_provider_matches():
    with pytest.raises(ValueError, match="No provider found for URL: url"):
        get_provider("url", [Match("other")])


def test_get_converter_returns_first_matching_converter():
    first = Match("wav")
    expected = Match("mp3")

    assert get_converter("mp3", [first, expected]) is expected


def test_get_converter_raises_when_no_converter_matches():
    with pytest.raises(ValueError, match="No converter found for Format: mp3"):
        get_converter("mp3", [Match("wav")])
