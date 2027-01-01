"""Tests for scripts/federate_template.py against real local git repositories."""

import runpy
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from archi2likec4.scripts import federate_template as federation


def _git(repo: Path, *args: str) -> str:
    identity = ['-c', 'user.name=Test', '-c', 'user.email=test@example.com', '-c', 'commit.gpgsign=false']
    return subprocess.run(['git', '-C', str(repo), *identity, *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _commit(repo: Path, files: dict[str, str]) -> str:
    for name, content in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(content, encoding='utf-8')
    _git(repo, 'add', '-A')
    _git(repo, 'commit', '-q', '-m', 'update')
    return _git(repo, 'rev-parse', 'HEAD')


@pytest.fixture
def payments(tmp_path: Path) -> Path:
    """A project repository that publishes docs/system.c4 and docs/system.yaml."""
    repo = tmp_path / 'payments-repo'
    repo.mkdir()
    _git(repo, 'init', '-q', '-b', 'main')
    _commit(repo, {'docs/system.c4': 'model { v1 }\n', 'docs/system.yaml': 'name: payments\n'})
    return repo


@pytest.fixture
def portal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The central repository, which is also the current directory."""
    root = tmp_path / 'portal'
    (root / 'scripts').mkdir(parents=True)
    monkeypatch.chdir(root)
    return root


def _register(portal: Path, *projects) -> None:
    (portal / federation.REGISTRY_PATH).write_text(yaml.safe_dump({'projects': list(projects)}), encoding='utf-8')


def _entry(repo: Path, name: str = 'payments', **extra: str) -> dict[str, str]:
    return {'name': name, 'repo': repo.as_uri(), **extra}


class TestFederate:
    def test_pulls_both_files_and_marks_their_origin(self, portal, payments, capsys):
        _register(portal, _entry(payments))
        federation.federate()
        c4 = (portal / 'systems' / 'payments.c4').read_text(encoding='utf-8')
        assert c4.startswith(f'// Federated from: {payments.as_uri()}\n// Source: docs/system.c4 (branch: main)\n')
        assert c4.endswith('model { v1 }\n')
        assert (portal / 'systems' / 'payments.yaml').read_text(encoding='utf-8').endswith('name: payments\n')
        assert 'Federated: 1 projects, 0 errors' in capsys.readouterr().out

    def test_second_run_picks_up_new_commits(self, portal, payments):
        _register(portal, _entry(payments))
        federation.federate()
        _commit(payments, {'docs/system.c4': 'model { v2 }\n'})
        federation.federate()
        assert (portal / 'systems' / 'payments.c4').read_text(encoding='utf-8').endswith('model { v2 }\n')

    def test_sha_pins_an_older_commit(self, portal, payments):
        old = _git(payments, 'rev-parse', 'HEAD')
        _commit(payments, {'docs/system.c4': 'model { v2 }\n'})
        _register(portal, _entry(payments, sha=old))
        federation.federate()
        c4 = (portal / 'systems' / 'payments.c4').read_text(encoding='utf-8')
        assert f'(branch: main) @ {old[:12]}' in c4
        assert c4.endswith('model { v1 }\n')
        yaml_text = (portal / 'systems' / 'payments.yaml').read_text(encoding='utf-8')
        assert f'(branch: main) @ {old[:12]}' in yaml_text

    def test_yaml_is_optional(self, portal, payments):
        _register(portal, _entry(payments, yaml_path='docs/none.yaml'))
        federation.federate()
        assert (portal / 'systems' / 'payments.c4').exists()
        assert not (portal / 'systems' / 'payments.yaml').exists()

    def test_filter_skips_other_projects(self, portal, payments):
        _register(portal, _entry(payments), _entry(payments, name='orders'))
        federation.federate('order')
        assert {p.name for p in (portal / 'systems').iterdir()} == {'orders.c4', 'orders.yaml'}


class TestStaleFiles:
    def test_removes_only_files_it_created(self, portal, payments):
        _register(portal, _entry(payments), _entry(payments, name='orders'))
        federation.federate()
        (portal / 'systems' / 'manual.c4').write_text('model { by hand }\n', encoding='utf-8')
        (portal / 'systems' / 'logo.png').write_bytes(b'\x89PNG\xff\xfe')
        _register(portal, _entry(payments))
        federation.federate()
        assert {p.name for p in (portal / 'systems').iterdir()} == {
            'payments.c4', 'payments.yaml', 'manual.c4', 'logo.png'}

    def test_filtered_run_removes_nothing(self, portal, payments):
        _register(portal, _entry(payments), _entry(payments, name='orders'))
        federation.federate()
        _register(portal, _entry(payments))
        federation.federate('payments')
        assert (portal / 'systems' / 'orders.c4').exists()


class TestErrors:
    @pytest.mark.parametrize(('project', 'message'), [
        ('just a string', 'Invalid project entry'),
        ({'name': 'x'}, "missing required 'name' or 'repo'"),
        ({'name': '../x', 'repo': 'r'}, 'Invalid project name'),
        ({'name': 'x', 'repo': 'r', 'c4_path': '../secret'}, 'Invalid path in registry'),
        ({'name': 'x', 'repo': 'r', 'c4_path': '..\\secret'}, 'Invalid path in registry'),
        ({'name': 'x', 'repo': 'r', 'yaml_path': '/etc/passwd'}, 'Invalid path in registry'),
        ({'name': 'x', 'repo': 'file:///no/such/repository'}, 'ERROR Git'),
    ])
    def test_bad_project_is_reported_and_exits_1(self, portal, capsys, project, message):
        _register(portal, project)
        with pytest.raises(SystemExit) as error:
            federation.federate()
        assert error.value.code == 1
        assert message in capsys.readouterr().out
        assert list((portal / 'systems').iterdir()) == []

    def test_one_bad_project_does_not_stop_the_others(self, portal, payments):
        _register(portal, {'name': 'x'}, _entry(payments))
        with pytest.raises(SystemExit):
            federation.federate()
        assert (portal / 'systems' / 'payments.c4').exists()

    def test_missing_c4_file_is_an_error(self, portal, payments, capsys):
        _register(portal, _entry(payments, c4_path='docs/none.c4'))
        with pytest.raises(SystemExit):
            federation.federate()
        assert 'docs/none.c4 not found in repo' in capsys.readouterr().out

    def test_deleted_branch_is_an_error_on_the_next_run(self, portal, payments, capsys):
        _register(portal, _entry(payments))
        federation.federate()
        _git(payments, 'branch', '-m', 'main', 'trunk')
        with pytest.raises(SystemExit):
            federation.federate()
        assert 'ERROR Git' in capsys.readouterr().out

    def test_missing_registry(self, portal, capsys):
        with pytest.raises(SystemExit):
            federation.federate()
        assert 'Registry not found' in capsys.readouterr().out

    def test_registry_must_be_a_mapping(self, portal, capsys):
        (portal / federation.REGISTRY_PATH).write_text('- payments\n', encoding='utf-8')
        with pytest.raises(SystemExit):
            federation.federate()
        assert 'must be a YAML mapping' in capsys.readouterr().out

    def test_empty_registry_is_not_an_error(self, portal, capsys):
        _register(portal)
        federation.federate()
        assert 'No projects in registry' in capsys.readouterr().out


def test_runs_as_a_script(portal, payments, monkeypatch):
    _register(portal, _entry(payments), _entry(payments, name='orders'))
    monkeypatch.setattr(sys, 'argv', ['federate.py', '--repo', 'payments'])
    runpy.run_path(federation.__file__, run_name='__main__')
    assert {p.name for p in (portal / 'systems').iterdir()} == {'payments.c4', 'payments.yaml'}
