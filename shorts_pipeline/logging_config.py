import logging


def setup_logging(verbose: bool = False) -> None:
    """Configures logging for pipeline visibility."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%H:%M:%S",
    )
