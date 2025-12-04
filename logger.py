# logger.py

import logging

def setup_logger():
    logger = logging.getLogger("crawler")
    logger.setLevel(logging.INFO)

    # Log format
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        "%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # File handler
    fh = logging.FileHandler("crawler.log")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


LOGGER = setup_logger()
