import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from config import settings


LOG_FILE_NAME = "gitpulse.log"


def setup_logging(level=None, log_dir=None):
    """
    Console output stays as plain messages (like the old print output);
    the log file adds timestamps, levels and module names.

    Safe to call more than once.
    """

    level = level or settings.LOG_LEVEL
    log_dir = Path(log_dir or settings.LOG_DIR)

    root = logging.getLogger()
    root.setLevel(level)

    for handler in list(root.handlers):
        if getattr(handler, "_gitpulse", False):
            root.removeHandler(handler)
            handler.close()

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(message)s"))
    console._gitpulse = True
    root.addHandler(console)

    log_dir.mkdir(parents=True, exist_ok=True)

    file_handler = RotatingFileHandler(
        log_dir / LOG_FILE_NAME,
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s: %(message)s"
    ))
    file_handler._gitpulse = True
    root.addHandler(file_handler)

    # Keep third-party chatter out of the console
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    return root
