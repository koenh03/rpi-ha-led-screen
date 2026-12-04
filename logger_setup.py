import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "ledscreen.log"

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def get_logger(name):
    """Use in every file:  log = get_logger("spotify")"""
    logger = logging.getLogger(name)
    if logger.handlers:          # already set up, don't add handlers twice
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(_FORMAT, _DATE_FORMAT)

    # File: max 1 MB per file, keeps 5 old files (so the SD card never fills up)
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console (also shows up in journalctl if you run it as a service)
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    logger.propagate = False
    return logger