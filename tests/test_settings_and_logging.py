import importlib
import logging

import pytest

from config import settings
from src import logging_config


def _reload_settings(monkeypatch, **env):
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    return importlib.reload(settings)


@pytest.fixture(autouse=True)
def restore_settings():
    yield
    importlib.reload(settings)


def test_settings_defaults(monkeypatch):
    # Blank values fall back to defaults (and stop .env from filling them)
    monkeypatch.setenv("GITHUB_MAX_RETRIES", "")
    monkeypatch.setenv("COMMIT_HISTORY_DAYS", "")

    reloaded = importlib.reload(settings)

    assert reloaded.GITHUB_MAX_RETRIES == 3
    assert reloaded.COMMIT_HISTORY_DAYS == 365


def test_settings_read_environment(monkeypatch):
    reloaded = _reload_settings(
        monkeypatch, COMMIT_HISTORY_DAYS="90", GITHUB_MAX_RETRIES="0"
    )

    assert reloaded.COMMIT_HISTORY_DAYS == 90
    assert reloaded.GITHUB_MAX_RETRIES == 0


def test_settings_reject_invalid_numbers(monkeypatch):
    with pytest.raises(ValueError, match="COMMIT_HISTORY_DAYS"):
        _reload_settings(monkeypatch, COMMIT_HISTORY_DAYS="a year")

    with pytest.raises(ValueError, match="at least 1"):
        _reload_settings(monkeypatch, COMMIT_HISTORY_DAYS="0")


def test_setup_logging_writes_file(tmp_path):
    root = logging_config.setup_logging(level="INFO", log_dir=tmp_path)

    logging.getLogger("gitpulse.test").info("hello log file")

    for handler in root.handlers:
        handler.flush()

    content = (tmp_path / logging_config.LOG_FILE_NAME).read_text()

    assert "INFO" in content
    assert "gitpulse.test: hello log file" in content


def test_setup_logging_is_idempotent(tmp_path):
    logging_config.setup_logging(log_dir=tmp_path)
    logging_config.setup_logging(log_dir=tmp_path)

    ours = [
        handler for handler in logging.getLogger().handlers
        if getattr(handler, "_gitpulse", False)
    ]

    assert len(ours) == 2   # one console + one file, not duplicated
