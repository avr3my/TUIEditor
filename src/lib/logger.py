import logging
from typing import Any

from src.lib.utils.singleton import Singleton

class Logger(metaclass=Singleton):
    def __init__(self) -> None:
        self._logger: logging.Logger = logging.getLogger("myapp")
        self._logger.setLevel(logging.DEBUG)
        self._configure_logger()

    def _configure_logger(self) -> None:
        """Configure the logger if it hasn't been configured yet."""
        if self._logger.handlers:  # Avoid duplicate handlers
            return

        file_handler = logging.FileHandler("out.log")
        file_handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)

        self._logger.addHandler(file_handler)

    # Proxy methods with type hints
    def debug(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.debug(msg, *args, **kwargs)

    def info(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.info(msg, *args, **kwargs)

    def warning(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.warning(msg, *args, **kwargs)

    def error(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.error(msg, *args, **kwargs)

    def critical(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.critical(msg, *args, **kwargs)

    def exception(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """Logs an exception with traceback information."""
        self._logger.exception(msg, *args, **kwargs)
