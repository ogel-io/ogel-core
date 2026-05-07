"""Custom exceptions for ogel-core."""


class OgelError(Exception):
    """Base exception for ogel-core."""

    pass


class ConfigError(OgelError):
    """Configuration related errors."""

    pass


class ConfigNotFoundError(ConfigError):
    """Config file not found."""

    pass


class ConfigExtendsError(ConfigError):
    """Error resolving extends in config."""

    pass


class ParseError(OgelError):
    """Parsing related errors."""

    pass


class ParseRowError(ParseError):
    """Error parsing a specific row."""

    def __init__(self, row_num: int, message: str):
        self.row_num = row_num
        self.message = message
        super().__init__(f"Row {row_num}: {message}")


class ValidationError(OgelError):
    """Validation related errors."""

    pass


class ValidationRowError(ValidationError):
    """Error validating a specific row."""

    def __init__(self, row_num: int, errors: list[str]):
        self.row_num = row_num
        self.errors = errors
        super().__init__(f"Row {row_num}: {'; '.join(errors)}")


class LoaderError(OgelError):
    """Loader related errors."""

    pass


class NormalizeError(OgelError):
    """Normalization related errors."""

    pass