"""Errors shared by conversion, preview, and command-line interfaces."""


class ConversionError(ValueError):
    """The input cannot be converted without losing drawing information."""


class UnsupportedFeatureError(ConversionError):
    """The input uses a feature outside the supported profile."""


class PreviewError(ConversionError):
    """A renderer or its dependencies could not produce a preview."""
