import json
from pathlib import Path
from threading import Lock, RLock
from types import TracebackType
from typing import Any, Literal

from ..core.exceptions import ConfigError, ConfigFormatError, ConfigPermissionError

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


class ConfigManager:
    def __init__(
        self,
        file: str | Path | None = None,
        scope: Literal["user", "app"] = "user",
        load_immediately: bool = True,
        save_after_changes: int = 10,
        save_on_exit: bool = True,
    ) -> None:
        self._scope = scope

        if save_after_changes <= 1:
            self._change_threshold = 1
        else:
            self._change_threshold = save_after_changes
        self._changes = 0

        self._save_on_exit = save_on_exit

        if file is None:
            self._fp = CONFIG_PATH
        else:
            self._fp = Path(file)

        if not (self._fp.exists() and self._fp.is_file()):
            raise FileNotFoundError(f"No JSON config file at `{self._fp}`")

        self._config: dict[str, Any] = {}
        self._keys: list[str] = []
        self._categories: list[str] = []

        self._lock = RLock()

        self._loaded = False
        if load_immediately:
            self.load()

    def _changed(self) -> None:
        if self._changes >= self._change_threshold:
            self.save()

    def load(self, reload: bool = False) -> None:
        with self._lock:
            if (not self._loaded) or reload:
                try:
                    with open(self._fp, "r", encoding="utf-8") as config_file:
                        data = json.load(config_file)
                except json.JSONDecodeError:
                    raise ConfigFormatError("Config contains invalid JSON")

                if not isinstance(data, dict):
                    raise ConfigError("Config root must be an object")

                # required sections
                required_sections = ("categories",)
                for section in required_sections:
                    if data.get(section) is None:
                        raise ConfigError(
                            f"Config section `{section}` is required but not present"
                        )

                self._keys = list(data.keys())
                self._config = data.copy()
                self._categories = data.get("categories", [])
                self._loaded = True

    def get(
        self, key: str, error_action: Literal["raise", "return"] = "return"
    ) -> None | Any:
        with self._lock:
            # Existence check
            if key in self._keys:
                entry: dict = self._config.get(key, {})
            elif error_action == "raise":
                raise ConfigError(f"No such config key: {key}")
            else:
                return

            # Permission check
            if self._scope == "user" and "r" not in entry.get("meta", {}).get(
                "user_permissions", ""
            ):
                if error_action == "raise":
                    raise ConfigPermissionError(
                        f"Cannot read entry '{key}' with scope '{self._scope}': Access denied"
                    )
                return
            else:
                return entry.get("value", None)

    def set(
        self, key: str, value: Any, error_action: Literal["raise", "return"] = "return"
    ):
        with self._lock:
            # Existence check
            if key in self._keys:
                entry: dict = self._config.get(key, {})
            elif error_action == "raise":
                raise ConfigError(f"No such config key: {key}")
            else:
                return

            # Permission check
            if self._scope == "user" and "w" not in entry.get("meta", {}).get(
                "user_permissions", ""
            ):
                if error_action == "raise":
                    raise ConfigPermissionError(
                        f"Cannot modify entry '{key}' with scope '{self._scope}': Access denied"
                    )
                return
            # Change check
            if value == entry.get("value"):
                return
            # Type check
            expected_type: str = entry.get("type", NotImplemented)
            if expected_type is not NotImplemented:
                match expected_type:
                    case "choice":
                        if value not in entry.get("choices", []):
                            if error_action == "raise":
                                raise ValueError(
                                    f"'{value}' is not an allowed value for config key '{key}'"
                                )
                            return
                    # black magic wildcard
                    case str() if "path" in expected_type:
                        try:
                            path = Path(value)
                        except:
                            if error_action == "raise":
                                raise TypeError(
                                    f"Could not interpret `{value}` as a path"
                                ) from None
                            return
                        else:
                            if "_dir" in expected_type and not path.is_dir():
                                if error_action == "raise":
                                    raise FileNotFoundError(
                                        f"`{path}` does not point to a directory"
                                    )
                                return
                            if "_file" in expected_type and not path.is_file():
                                if error_action == "raise":
                                    raise FileNotFoundError(
                                        f"`{path}` does not point to a file"
                                    )
                                return
                            if "_exists" in expected_type and not path.exists():
                                if error_action == "raise":
                                    raise FileNotFoundError(
                                        f"Path `{path}` does not exist"
                                    )
                                return
                    case _:
                        new_type = type(value).__name__
                        if new_type != expected_type:
                            if error_action == "raise":
                                raise TypeError(
                                    f"Unsupported type for config key '{key}': expected '{expected_type}', got '{new_type}'"
                                )
                            return

            # Update Config, save if necessary
            self._config[key]["value"] = value
            self._changes += 1
            self._changed()

    def save(self) -> None:
        with self._lock:
            try:
                with open(self._fp, "w", encoding="utf-8") as config_file:
                    json.dump(self._config, config_file)
            except Exception as e:
                raise ConfigError(f"Failed to write changes to config: {e}")
            self._changes = 0

    def __getitem__(self, key: str) -> Any | None:
        return self.get(key, error_action="raise")

    def __setitem__(self, key: str, value: Any) -> None:
        return self.set(key, value, error_action="raise")

    def __getattr__(self, name: str) -> Any | None:
        if name.startswith("_"):
            raise AttributeError(name)
        return self.get(key=name, error_action="raise")

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_"):
            object.__setattr__(self, name, value)
        else:
            self.set(key=name, value=value, error_action="raise")

    def __enter__(self) -> "ConfigManager":
        return self

    def __exit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_value: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        if self._changes > 0 and self._save_on_exit:
            with self._lock:
                self.save()

    def __del__(self) -> None:
        if self._save_on_exit and self._changes > 0:
            with self._lock:
                self.save()


_default_manager: ConfigManager | None = None
_default_manager_lock = Lock()


def get_config_manager() -> ConfigManager:
    """Return the process-wide manager for the default configuration file."""
    global _default_manager

    with _default_manager_lock:
        if _default_manager is None:
            _default_manager = ConfigManager()
        return _default_manager
