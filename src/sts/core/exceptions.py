# STS-specific exceptions across files are stored here


class ConfigError(Exception):
    """General Exception for all config-related problems"""


class ConfigFormatError(ConfigError):
    """Raised when either the config file contains invalid data or attempting to create invalid data"""


class ConfigKeyError(ConfigError):
    """Raised when attempting to read a non-existent entry"""


class ConfigPermissionError(ConfigError):
    """Raised when attempting to read/edit/reset a config entry without proper permissions"""


class ConfigValueError(ConfigError):
    """Raised when attempting to assign an invalid value to a config key"""
