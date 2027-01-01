"""End-to-end fixtures: run the installed command as a user does, in a separate process.

Nothing here imports ``archi2likec4``. CI points ``ARCHI2LIKEC4_BIN`` at a wheel installed in a
clean virtual environment, so a file missing from the package fails these tests.
"""

import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parents[2] / 'examples' / 'webshop'
Run = Callable[..., subprocess.CompletedProcess[str]]


def command() -> list[str]:
    binary = os.environ.get('ARCHI2LIKEC4_BIN')
    return [binary] if binary else [sys.executable, '-m', 'archi2likec4']


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    """A private copy of examples/webshop: the coArchi model and its config."""
    ignore = shutil.ignore_patterns('output')  # left behind by a manual run in the example directory
    return Path(shutil.copytree(EXAMPLE, tmp_path / 'webshop', ignore=ignore))


@pytest.fixture
def run(workspace: Path) -> Run:
    """Run archi2likec4 in the workspace and return the finished process."""
    def _run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([*command(), *args], cwd=workspace, capture_output=True, text=True, timeout=60)
    return _run


@pytest.fixture
def likec4() -> str:
    """Path to the LikeC4 CLI. Optional locally, required in CI (``REQUIRE_LIKEC4=1``)."""
    binary = os.environ.get('LIKEC4_BIN') or shutil.which('likec4')
    if not binary:
        if os.environ.get('REQUIRE_LIKEC4'):
            pytest.fail('LikeC4 CLI not found, but REQUIRE_LIKEC4 is set')
        pytest.skip('LikeC4 CLI not found: set LIKEC4_BIN or install it with npm')
    return binary
