"""Secrets can come from <NAME>_FILE, falling back to <NAME>."""

import pytest

from flights.logo_resolver import read_secret

NAME = "ANTHROPIC_API_KEY"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    monkeypatch.delenv(NAME, raising=False)
    monkeypatch.delenv(f"{NAME}_FILE", raising=False)


def test_env_only(monkeypatch):
    monkeypatch.setenv(NAME, "from-env")
    assert read_secret(NAME) == "from-env"


def test_file_wins_and_is_stripped(monkeypatch, tmp_path):
    f = tmp_path / "key"
    f.write_text("from-file\n")
    monkeypatch.setenv(NAME, "from-env")
    monkeypatch.setenv(f"{NAME}_FILE", str(f))
    assert read_secret(NAME) == "from-file"
    f.write_text("replaced")
    assert read_secret(NAME) == "replaced"


@pytest.mark.parametrize("content", [None, "  \n"])
def test_missing_or_empty_file_falls_back(monkeypatch, tmp_path, content):
    f = tmp_path / "key"
    if content is not None:
        f.write_text(content)
    monkeypatch.setenv(f"{NAME}_FILE", str(f))
    assert read_secret(NAME) is None
    monkeypatch.setenv(NAME, "from-env")
    assert read_secret(NAME) == "from-env"
