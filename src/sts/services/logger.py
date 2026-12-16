import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..config import get_config_manager

__all__ = ["LoggingService"]

config = get_config_manager()


class LoggingService:
    """Centralized logging service for STS."""

    LOG_MODES = {"file", "terminal", "both"}

    def __init__(self, name: Optional[str] = None) -> None:
        self.log_mode = str(config.logMode).lower()
        self.log_min_level = self._get_log_level(str(config.logMinLevel))

        if self.log_mode not in self.LOG_MODES:
            raise ValueError(
                f"Invalid log mode: {self.log_mode!r}. "
                f"Expected one of {self.LOG_MODES}."
            )

        self.logger = logging.getLogger(name or "STS")
        self.logger.setLevel(self.log_min_level)
        self.logger.propagate = False

        self._configure_handlers()

    @staticmethod
    def _get_log_level(level: str | int) -> int:
        """Convert a logging level name or integer into a logging level."""

        if isinstance(level, int) and not isinstance(level, bool):
            if level < 0:
                raise ValueError("Log level cannot be negative.")
            return level

        if isinstance(level, str):
            result = logging.getLevelNamesMapping().get(level.upper())

            if result is not None:
                return result

        raise ValueError(f"Invalid log level: {level!r}")

    def _configure_handlers(self) -> None:
        """Configure the output handlers."""

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Remove existing handlers to prevent duplicate output.
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()

        if self.log_mode in {"terminal", "both"}:
            terminal_handler = logging.StreamHandler()
            terminal_handler.setFormatter(formatter)
            self.logger.addHandler(terminal_handler)

        if self.log_mode in {"file", "both"}:
            log_directory = Path(__file__).resolve().parents[1] / "logs"
            log_directory.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

            log_file = log_directory / f"{timestamp}.log"

            file_handler = logging.FileHandler(
                log_file,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def debug(self, message: str, *args, **kwargs) -> None:
        self.logger.debug(message, *args, **kwargs)

    def info(self, message: str, *args, **kwargs) -> None:
        self.logger.info(message, *args, **kwargs)

    def warning(self, message: str, *args, **kwargs) -> None:
        self.logger.warning(message, *args, **kwargs)

    def error(self, message: str, *args, **kwargs) -> None:
        self.logger.error(message, *args, **kwargs)

    def critical(self, message: str, *args, **kwargs) -> None:
        self.logger.critical(message, *args, **kwargs)

    def exception(self, message: str, *args, **kwargs) -> None:
        self.logger.exception(message, *args, **kwargs)

    def close(self) -> None:
        """Flush and close all logging handlers."""

        for handler in self.logger.handlers[:]:
            handler.flush()
            handler.close()
            self.logger.removeHandler(handler)
