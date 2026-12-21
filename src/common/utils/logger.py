import logging
from logging import Formatter, StreamHandler, getLogger


class Logger:
    def __init__(self, name: str) -> None:
        self.name = name
        self.logger = self.setup_logger()

    def setup_logger(self) -> logging.Logger:
        logger = getLogger(self.name)
        logger.setLevel(logging.INFO)

        formatter = Formatter(
            "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        stream_handler = StreamHandler()
        stream_handler.setFormatter(formatter)

        logger.addHandler(stream_handler)
        return logger

    def debug(self, msg: str) -> None:
        self.logger.debug(msg)

    def info(self, msg: str) -> None:
        self.logger.info(msg)

    def warning(self, msg: str) -> None:
        self.logger.warning(msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)

    def exception(self, msg: str) -> None:
        self.logger.exception(msg)

    def critical(self, msg: str) -> None:
        self.logger.critical(msg)
