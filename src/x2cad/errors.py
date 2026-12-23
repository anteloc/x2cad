"""Errors shared by conversion, preview, and command-line interfaces."""


def install_hint(extra: str) -> str:
    """How to add an extra. From GitHub, as x2cad is not on PyPI."""
    source = f"x2cad[{extra}] @ git+https://github.com/anteloc/x2cad"
    return f"Install the {extra} extra: uv add '{source}'"


class ConversionError(ValueError):
    """The input cannot be converted without losing drawing information."""


class UnsupportedFeatureError(ConversionError):
    """The input uses a feature outside the supported profile."""


class PreviewError(ConversionError):
    """A renderer or its dependencies could not produce a preview."""
