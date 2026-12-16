import subprocess
import sys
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


def run(*args, **kwargs) -> subprocess.CompletedProcess:
    """Run the command-line interface in a subprocess."""
    return subprocess.run(
        [sys.executable, "-m", "svg2hpgl", *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
        **kwargs,
    )
