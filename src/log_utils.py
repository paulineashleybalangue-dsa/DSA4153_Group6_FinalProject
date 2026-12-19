"""Logging setup shared by ``main.py``, the notebook, and the benchmark."""

import logging
from pathlib import Path

LOGGER_NAME = "dsa4153"
_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def setup_logging(log_file: Path | None = None, level: int = logging.INFO) -> logging.Logger:
    """Configure the project logger to write to the console and, optionally, a file.

    Parameters
    ----------
    log_file : Path or None
        File that receives a copy of every message. Parent folders are created.
    level : int
        Minimum level to record, e.g. ``logging.INFO`` or ``logging.DEBUG``.

    Returns
    -------
    logging.Logger
        The configured ``dsa4153`` logger. Modules log through child loggers
        such as ``dsa4153.cleaning``.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.propagate = False
    # Remove handlers from an earlier call so messages are not duplicated.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    if log_file is not None:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    return logger


def get_logger(module_name: str) -> logging.Logger:
    """Return a child logger, e.g. ``get_logger("cleaning")`` -> ``dsa4153.cleaning``."""
    return logging.getLogger(f"{LOGGER_NAME}.{module_name}")
