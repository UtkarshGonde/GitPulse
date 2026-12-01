"""
Central settings. Each value can be overridden with an environment
variable (or a line in .env) of the same name.
"""

import os

from dotenv import load_dotenv


load_dotenv()


def _int_setting(name, default, minimum=0):

    raw = os.getenv(name)

    if raw is None or raw.strip() == "":
        return default

    try:
        value = int(raw)
    except ValueError as error:
        raise ValueError(
            f"Setting {name} must be a whole number, got {raw!r}."
        ) from error

    if value < minimum:
        raise ValueError(f"Setting {name} must be at least {minimum}.")

    return value


# GitHub API
GITHUB_TIMEOUT_SECONDS = _int_setting("GITHUB_TIMEOUT_SECONDS", 15, 1)
GITHUB_MAX_RETRIES = _int_setting("GITHUB_MAX_RETRIES", 3, 0)
GITHUB_MAX_WAIT_SECONDS = _int_setting("GITHUB_MAX_WAIT_SECONDS", 60, 0)

# How far back commits are collected and analysed
COMMIT_HISTORY_DAYS = _int_setting("COMMIT_HISTORY_DAYS", 365, 1)

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_DIR = os.getenv("LOG_DIR", "logs")

# Dashboard
DASHBOARD_CACHE_TTL_SECONDS = _int_setting(
    "DASHBOARD_CACHE_TTL_SECONDS", 300, 0
)
