import logging
import sys

logger = logging.getLogger("app")


def setup_logger(verbose: bool = False) -> None:
    if verbose:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    else:
        logger.addHandler(logging.NullHandler())
