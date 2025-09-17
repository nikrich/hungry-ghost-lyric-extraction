import logging
import sys

_LEVELS = [logging.WARNING, logging.INFO, logging.DEBUG]

def setup_logging(verbosity: int = 1) -> None:
    verbosity = 1 if verbosity is None else verbosity
    level = _LEVELS[min(max(int(verbosity), 0), 2)]
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
