import logging
import sys


def setup_logging(debug: bool = False) -> None:
    
    log_level = logging.DEBUG if debug else logging.INFO

    log_format = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=log_level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )

    if not debug:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

    