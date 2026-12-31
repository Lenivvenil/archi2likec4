"""Smoke tests: the diagnostic scripts in tools/ run on the example model."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(('script', 'expected'), [
    ('stats.py', 'Done.'),
    ('diag_targets.py', 'Subsystem-to-subsystem:   1'),
    ('diag_dupes.py', 'Done.'),
    ('diag_views.py', 'Total solution diagrams found: 3'),
    ('diag_orphan_subsystems.py', 'candidates for promote_children'),
])
def test_script_runs_on_the_example(tmp_path, script, expected):
    shutil.copytree(ROOT / 'examples' / 'webshop' / 'model', tmp_path / 'architectural_repository' / 'model')
    shutil.copy(ROOT / 'examples' / 'webshop' / '.archi2likec4.yaml', tmp_path)
    result = subprocess.run([sys.executable, str(ROOT / 'tools' / script)], cwd=tmp_path, capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    assert expected in result.stdout
