from pathlib import Path

import pytest


@pytest.fixture
def fixtures() -> Path:
    return Path(__file__).parent / "fixtures"


def svg_document(body: str, *, width="20mm", height="10mm", viewbox="0 0 20 10") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="{viewbox}" fill="none" stroke="black" stroke-width="0.35">'
        f"{body}</svg>"
    )
