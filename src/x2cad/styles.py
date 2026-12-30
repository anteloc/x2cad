"""Resolve the supported SVG presentation properties before geometry processing."""

import math

import tinycss2
from cssselect2 import Matcher, SelectorError, compile_selector_list

from .errors import ConversionError, UnsupportedFeatureError

INITIAL = {
    "fill": "black",
    "fill-rule": "nonzero",
    "clip-rule": "nonzero",  # Has no effect, as clip paths are unsupported.
    "font-family": "sans-serif",
    "font-size": "16",
    "font-weight": "normal",
    "font-style": "normal",
    "text-anchor": "start",
    "stroke": "none",
    "stroke-width": "1",
    "color": "black",
    "fill-opacity": "1",
    "stroke-opacity": "1",
    "opacity": "1",
    "display": "inline",
    "visibility": "visible",
    "stroke-linecap": "butt",
    "stroke-linejoin": "miter",
    "stroke-miterlimit": "4",
    "stroke-dasharray": "none",
    "stroke-dashoffset": "0",
}
_NON_INHERITED = {"display", "opacity"}
_STROKE_KEYWORDS = {
    "stroke-linecap": {"butt", "round", "square"},
    "stroke-linejoin": {"miter", "round", "bevel"},
}


def _declarations(source):
    normal, important = {}, {}
    for item in tinycss2.parse_declaration_list(source, skip_comments=True, skip_whitespace=True):
        if item.type != "declaration":
            raise ConversionError("Invalid CSS declaration")
        if item.lower_name not in INITIAL:
            raise UnsupportedFeatureError(f"Unsupported style property {item.name}")
        values = important if item.important else normal
        values[item.lower_name] = tinycss2.serialize(item.value).strip()
    return normal, important


def stylesheet(elements) -> Matcher:
    matcher = Matcher()
    for element in elements:
        if element.get("type", "text/css").lower() != "text/css":
            raise UnsupportedFeatureError("Only CSS stylesheets are supported")
        if element.get("media", "all").strip().lower() not in {"", "all"}:
            raise UnsupportedFeatureError("Conditional CSS stylesheets are unsupported")
        if len(element):
            raise ConversionError("Expected CSS text inside <style>")
        rules = tinycss2.parse_stylesheet(
            element.text or "", skip_comments=True, skip_whitespace=True
        )
        for rule in rules:
            if rule.type == "at-rule":
                raise UnsupportedFeatureError(f"Unsupported CSS @{rule.at_keyword} rule")
            if rule.type != "qualified-rule":
                raise ConversionError("Invalid CSS rule")
            try:
                selectors = compile_selector_list(rule.prelude)
            except SelectorError as exc:
                raise ConversionError(f"Invalid or unsupported CSS selector: {exc}") from exc
            declarations = _declarations(rule.content)
            for selector in selectors:
                if selector.pseudo_element or selector.never_matches:
                    raise UnsupportedFeatureError("Unsupported CSS selector for static SVG")
                matcher.add_selector(selector, declarations)
    return matcher


def computed_style(node, matcher: Matcher, parent: dict[str, str]) -> dict[str, str]:
    attributes = node.etree_element.attrib
    normal = {k: v for k, v in attributes.items() if k in INITIAL}
    important = {}
    # Matcher returns rules in ascending specificity and source order.
    for _, _, _, (values, overrides) in matcher.match(node):
        normal.update(values)
        important.update(overrides)
    if "style" in attributes:
        values, overrides = _declarations(attributes["style"])
        normal.update(values)
        important.update(overrides)

    style = parent.copy()
    for key in _NON_INHERITED:
        style[key] = INITIAL[key]
    for key, raw in (normal | important).items():
        value = raw.strip().lower()
        if value == "unset":
            continue
        if value == "inherit" or (key == "color" and value == "currentcolor"):
            value = parent[key]
        elif value == "initial":
            value = INITIAL[key]
        style[key] = value
    if style["display"] not in {"inline", "block", "none"}:
        raise UnsupportedFeatureError(f"Unsupported SVG display value {style['display']!r}")
    return style


def opaque(style: dict[str, str], key: str, label: str) -> bool:
    raw = style[key]
    try:
        value = float(raw[:-1]) / 100 if raw.endswith("%") else float(raw)
    except ValueError as exc:
        raise ConversionError(f"Invalid {key} on {label}") from exc
    if value not in (0, 1):
        raise UnsupportedFeatureError(f"Partial {key} on {label}")
    return value == 1


def stroke_attributes(style: dict[str, str], label: str) -> dict[str, str]:
    for key, keywords in _STROKE_KEYWORDS.items():
        if style[key] not in keywords:
            raise UnsupportedFeatureError(f"Unsupported {key} on {label}")
    limit = tinycss2.parse_one_component_value(style["stroke-miterlimit"])
    if limit.type != "number" or not math.isfinite(limit.value) or limit.value < 1:
        raise UnsupportedFeatureError(f"Invalid stroke-miterlimit on {label}")
    keys = ("stroke-linecap", "stroke-linejoin", "stroke-miterlimit")
    return {key: style[key] for key in keys if style[key] != INITIAL[key]}
