import logging
import threading
from functools import wraps
from typing import Callable, TypeVar, Any

F = TypeVar("F", bound=Callable[..., Any])


def setup_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    fmt   = "%(asctime)s  %(levelname)-8s  %(name)s — %(message)s"

    logging.basicConfig(
        filename="reader.log",
        filemode="a",
        level=level,
        format=fmt,
        datefmt="%H:%M:%S",
    )

    if debug:
        console = logging.StreamHandler()
        console.setLevel(logging.DEBUG)
        console.setFormatter(logging.Formatter(fmt, datefmt="%H:%M:%S"))
        logging.getLogger().addHandler(console)


def log_call(fn: F) -> F:
    logger = logging.getLogger(fn.__module__)

    @wraps(fn)
    def wrapper(*args, **kwargs):
        logger.debug("ENTER %s", fn.__qualname__)
        try:
            result = fn(*args, **kwargs)
            logger.debug("EXIT  %s", fn.__qualname__)
            return result
        except Exception:
            logger.exception("ERROR in %s", fn.__qualname__)
            raise

    return wrapper  # type: ignore


def threaded(fn: F) -> F:
    @wraps(fn)
    def wrapper(*args, **kwargs):
        t = threading.Thread(target=fn, args=args, kwargs=kwargs, daemon=True)
        t.start()
    return wrapper  # type: ignore
