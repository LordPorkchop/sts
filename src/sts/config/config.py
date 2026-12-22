from __future__ import annotations

import json
import os
import tempfile

from pathlib import Path
from threading import Lock, RLock
from types import TracebackType
from typing import Any, Literal, Optional

from ..core.exceptions import (
    ConfigError,
    ConfigFormatError,
    ConfigKeyError,
    ConfigPermissionError,
    ConfigValueError,
)

_CONFIG_PATH = Path(__file__).parent / "config.json"

ErrorAction = Literal["raise", "return"]
ConfigScope = Literal["app", "user"]


class ConfigManager:
    """Manages a shared configuration for STS"""

    def __init__(
        self,
        file: Optional[str | Path] = None,
        scope: ConfigScope = "user",
        load_immediately: bool = True,
        save_after_changes: int = 10,
        save_on_exit: bool = True,
    ) -> None:
        if scope not in ("app", "user"):
            raise ValueError(
                f"Invalid config scope: Expected 'app' | 'user', got '{scope}'"
            )

        if save_after_changes < 0:
            raise ValueError("Parameter `save_after_changes` must hold an integer >=0")

        self._scope = scope
        self._fp = Path(file) if file is not None else _CONFIG_PATH

        self._save_threshold = save_after_changes
        self._save_on_exit = save_on_exit
        self._changes = 0

        self._config: dict[str, Any] = {}
        self._sections: list[str] = []
        self._section_attributes: dict[str, Any] = {}

        self._loaded = False
        self._closed = False

        self._lock = RLock()

        if load_immediately:
            self.load()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _ensure_loaded(self) -> None:
        if not self._loaded:
            raise ConfigError("Config has not been loaded")
        return

    def _ensure_open(self) -> None:
        if self._closed:
            raise ConfigError("Config is not open")

    def _get_entry(self, key: str) -> dict[str, Any]:
        if key not in self._config.keys():
            raise ConfigKeyError(f"No such config key: '{key}'")

        entry = self._config[key]

        if not isinstance(entry, dict):
            raise ConfigFormatError(f"Config entry '{key}' must be an object")

        return entry

    def _has_permission(
        self, entry: dict[str, Any], permission: Literal["r", "w", "x", "d"]
    ) -> bool:
        if self._scope == "app":
            return True

        meta = entry.get("meta", {})

        if not isinstance(meta, dict):
            raise ConfigFormatError("Entry metadata must be an object")

        permissions = meta.get("userPermissions")

        if permissions is None:
            permissions = self._section_attributes.get(meta.get("section", ""), {}).get(
                "userPermissions"
            )

        if not isinstance(permissions, str):
            raise ConfigFormatError("userPermissions must be a string")

        return permission in permissions

    @staticmethod
    def _handle_error(error: Exception, error_action: ErrorAction) -> None:
        if error_action == "raise":
            raise error
        return

    def _validate_value(self, key: str, value: Any, entry: dict[str, Any]) -> None:
        expected_type = entry.get("type")

        if expected_type is None:
            return

        if not isinstance(expected_type, str):
            raise ConfigFormatError(f"Invalid type declaration for config key '{key}'")

        # Choice validation
        if expected_type == "choice":
            choices = entry.get("choices")

            if not isinstance(choices, list):
                raise ConfigFormatError(
                    f"Invalid choice declaration for config key '{key}'"
                )

            if value not in choices:
                raise ConfigValueError(
                    f"'{value}' is not allowed for config key '{key}'"
                )

            return

        # Path validation of suffices _file/_dir and _exists
        if "path" in expected_type:
            if not isinstance(value, str):
                raise TypeError(
                    f"Expected a string path for '{key}', "
                    f"got '{type(value).__name__}'"
                )

            path = Path(value)

            if "_dir" in expected_type and not path.is_dir():
                raise FileNotFoundError(f"'{path}' does not point to a directory")

            if "_file" in expected_type and not path.is_file():
                raise FileNotFoundError(f"'{path}' does not point to a file")

            if "_exists" in expected_type and not path.exists():
                raise FileNotFoundError(f"Path '{path}' does not exist")

            return

        # Standard type validation
        expected_types = {
            "str": str,
            "int": int,
            "float": float,
            "bool": bool,
            "list": list,
            "dict": dict,
            "tuple": list,
            "NoneType": type(None),
        }

        python_type = expected_types.get(expected_type)

        if python_type is None:
            raise ConfigFormatError(
                f"Unsupported type declaration '{expected_type}' "
                f"for config key '{key}'"
            )

        if not isinstance(value, python_type):
            raise TypeError(
                f"Unsupported type for config key '{key}': "
                f"expected '{expected_type}', "
                f"got '{type(value).__name__}'"
            )

        # bool is a subclass of int, so explicitly distinguish them.
        if expected_type == "int" and isinstance(value, bool):
            raise TypeError(f"Expected 'int' for config key '{key}', got 'bool'")

    def _mark_changed(self) -> None:
        self._changes += 1

        if self._save_threshold > 0 and self._changes >= self._save_threshold:
            self.save()

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------
    def load(self, reload: bool = False) -> None:
        with self._lock:
            self._ensure_open()

            if self._loaded and not reload:
                return

            if self._changes > 0:
                raise ConfigError("Cannot reload configuration with unsaved changes")

            if not self._fp.is_file():
                raise FileNotFoundError(f"No JSON config file at '{self._fp}'")

            try:
                with self._fp.open("r", encoding="utf-8") as config_file:
                    data = json.load(config_file)

            except json.JSONDecodeError as error:
                raise ConfigFormatError(
                    f"Config contains invalid JSON: {error}"
                ) from error

            except OSError as error:
                raise ConfigError(f"Failed to read configuration: {error}") from error

            if not isinstance(data, dict):
                raise ConfigFormatError("Config root must be an object")

            sections = data.get("$sections")

            if not isinstance(sections, dict):
                raise ConfigFormatError("Config must contain a '$sections' object")

            config = data.get("$config")

            if not isinstance(config, dict):
                raise ConfigFormatError("Config must contain a '$config' object")

            self._config = config
            self._section_attributes = sections
            self._sections = list(sections.keys())

            self._loaded = True
            self._changes = 0

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------
    def get(
        self,
        key: str,
        error_action: ErrorAction = "return",
    ) -> Any:
        with self._lock:
            try:
                self._ensure_open()

                entry = self._get_entry(key)

                if not self._has_permission(entry, "r"):
                    raise ConfigPermissionError(
                        f"Cannot read entry '{key}' "
                        f"with scope '{self._scope}': Access denied"
                    )

                return entry.get("value")

            except (ConfigError, ConfigPermissionError) as error:
                self._handle_error(error, error_action)
                return None

    # ------------------------------------------------------------------
    # Writing
    # ------------------------------------------------------------------
    def set(
        self,
        key: str,
        value: Any,
        error_action: ErrorAction = "return",
    ) -> None:
        with self._lock:
            try:
                self._ensure_open()

                entry = self._get_entry(key)

                if not self._has_permission(entry, "w"):
                    raise ConfigPermissionError(
                        f"Cannot modify entry '{key}' "
                        f"with scope '{self._scope}': Access denied"
                    )

                if value == entry.get("value"):
                    return

                self._validate_value(key, value, entry)

                # Ensure the value can actually be serialized.
                try:
                    json.dumps(value)
                except (TypeError, ValueError) as error:
                    raise TypeError(
                        f"Value for '{key}' is not JSON serializable"
                    ) from error

                entry["value"] = value

                self._mark_changed()

            except (ConfigError, TypeError, ValueError, OSError) as error:
                self._handle_error(error, error_action)

    # ------------------------------------------------------------------
    # Saving
    # ------------------------------------------------------------------
    def save(self) -> None:
        with self._lock:
            self._ensure_open()
            self._ensure_loaded()

            if self._changes == 0:
                return

            temporary_path: Path | None = None

            try:
                self._fp.parent.mkdir(parents=True, exist_ok=True)

                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self._fp.parent,
                    prefix=f".{self._fp.name}.",
                    suffix=".tmp",
                    delete=False,
                ) as temporary_file:
                    temporary_path = Path(temporary_file.name)

                    json.dump(
                        {
                            "$sections": self._section_attributes,
                            "$config": self._config,
                        },
                        temporary_file,
                        indent=4,
                        ensure_ascii=False,
                    )

                    temporary_file.write("\n")
                    temporary_file.flush()
                    os.fsync(temporary_file.fileno())

                os.replace(temporary_path, self._fp)

            except (OSError, TypeError, ValueError) as error:
                raise ConfigError(
                    f"Failed to write changes to config: {error}"
                ) from error

            finally:
                if temporary_path is not None:
                    try:
                        temporary_path.unlink(missing_ok=True)
                    except OSError:
                        pass

            self._changes = 0

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    @property
    def sections(self) -> list[str]:
        with self._lock:
            self._ensure_loaded()
            return self._sections.copy()

    @property
    def keys(self) -> tuple[str, ...]:
        with self._lock:
            self._ensure_loaded()

            return tuple(self._config.keys())

    @property
    def scope(self) -> ConfigScope:
        return self._scope  # type: ignore

    @property
    def changes(self) -> int:
        return self._changes

    # ------------------------------------------------------------------
    # Dunder methods
    # ------------------------------------------------------------------

    def __getitem__(self, key: str) -> Any:
        return self.get(key, error_action="raise")

    def __setitem__(self, key: str, value: Any) -> None:
        self.set(key, value, error_action="raise")

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)

        return self.get(name, error_action="raise")

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_"):
            object.__setattr__(self, name, value)
            return

        self.set(name, value, error_action="raise")

    def __enter__(self) -> ConfigManager:
        self._ensure_open()
        return self

    def __exit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_value: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        if self._save_on_exit and self._changes > 0:
            self.save()

        self._closed = True


# ----------------------------------------------------------------------
# Default config manager
# ----------------------------------------------------------------------

_default_manager: ConfigManager | None = None
_default_manager_lock = Lock()


def get_config_manager() -> ConfigManager:
    """Return the process-wide manager for the default config file."""

    global _default_manager

    with _default_manager_lock:
        if _default_manager is None:
            _default_manager = ConfigManager()

        return _default_manager
