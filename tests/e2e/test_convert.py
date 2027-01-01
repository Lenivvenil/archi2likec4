"""Convert examples/webshop with the installed command and check what LikeC4 makes of the result."""

import json
import subprocess
from pathlib import Path

EXPECTED_FILES = {
    '.archi2likec4-output', 'CLAUDE.md', 'MATURITY.md', 'maturity.json', 'specification.c4',
    'domains/operations.c4', 'domains/sales.c4',
    'infrastructure/dc_north.c4', 'infrastructure/environments.c4', 'infrastructure/spare_01.c4',
    'systems/warehouse/deployment.c4', 'systems/webshop/deployment.c4', 'systems/webshop/model.c4',
    'views/landscape.c4',
    'views/domains/operations/functional.c4', 'views/domains/operations/integration.c4',
    'views/domains/sales/functional.c4', 'views/domains/sales/integration.c4',
}


def _tree(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): p.read_text(encoding='utf-8') for p in root.rglob('*') if p.is_file()}


class TestConvert:
    def test_writes_the_documented_layout(self, run, workspace):
        result = run('model', 'output')
        assert result.returncode == 0, result.stderr
        assert 'Conversion complete: 5 systems, 4 integrations' in result.stderr
        assert set(_tree(workspace / 'output')) == EXPECTED_FILES

    def test_second_run_replaces_the_first_and_is_identical(self, run, workspace):
        assert run('model', 'output').returncode == 0
        first = _tree(workspace / 'output')
        (workspace / 'output' / 'stale.c4').write_text('model {}', encoding='utf-8')
        assert run('model', 'output').returncode == 0
        assert _tree(workspace / 'output') == first

    def test_maturity_report_has_no_false_gaps(self, run, workspace):
        """Webshop sits in a subdomain, is deployed and has integrations: nothing to report."""
        assert run('model', 'output').returncode == 0
        report = json.loads((workspace / 'output' / 'maturity.json').read_text(encoding='utf-8'))
        gaps = {s['id']: sorted(g['code'] for g in s['gaps']) for s in report['systems']}
        assert gaps == {
            'webshop': [],
            'warehouse': ['GAP-SHALLOW'],
            'crm': ['GAP-DEPLOY', 'GAP-DESC', 'GAP-SHALLOW'],
            'identity_provider': ['GAP-DEPLOY', 'GAP-SHALLOW'],
            'payment_provider': ['GAP-DEPLOY', 'GAP-SHALLOW'],
        }

    def test_reports_follow_the_configured_language(self, run, workspace):
        assert run('model', 'output').returncode == 0
        assert '# Architecture Model Maturity Report' in (workspace / 'output' / 'MATURITY.md').read_text('utf-8')


class TestLikeC4AcceptsTheOutput:
    def test_validate(self, run, workspace, likec4):
        assert run('model', 'output').returncode == 0
        result = subprocess.run([likec4, 'validate', 'output'], cwd=workspace, capture_output=True, text=True,
                                timeout=120)
        assert result.returncode == 0, result.stdout + result.stderr

    def test_model_keeps_what_archi_had(self, run, workspace, likec4):
        """Read the model back through LikeC4 and compare it with examples/webshop/README.md."""
        assert run('model', 'output').returncode == 0
        subprocess.run([likec4, 'export', 'json', '--skip-layout', '-o', 'model.json', 'output'], cwd=workspace,
                       check=True, capture_output=True, timeout=120)
        model = json.loads((workspace / 'model.json').read_text(encoding='utf-8'))

        elements = {name: e['kind'] for name, e in model['elements'].items()}
        assert elements == {
            'sales': 'domain',
            'sales.online': 'subdomain',
            'sales.online.webshop': 'system',
            'sales.online.webshop.cart': 'subsystem',
            'sales.online.webshop.checkout': 'subsystem',
            'sales.online.webshop.place_order': 'appFunction',
            'sales.online.webshop.search_products': 'appFunction',
            'sales.crm': 'system',
            'sales.payment_provider': 'system',
            'operations': 'domain',
            'operations.warehouse': 'system',
            'operations.identity_provider': 'system',
        }
        assert 'external' in model['elements']['sales.payment_provider']['tags']

        relations = {(r['source']['model'], r['target']['model'], r['title']) for r in model['relations'].values()}
        assert relations == {
            ('sales.online.webshop', 'sales.payment_provider', 'Charge card'),
            ('sales.online.webshop', 'operations.warehouse', 'Reserve stock'),
            ('sales.online.webshop', 'sales.crm', 'New order'),
            ('sales.online.webshop', 'operations.identity_provider', 'Sign in'),
        }

        instances = {name: e['element'] for name, e in model['deployments']['elements'].items() if 'element' in e}
        assert instances == {
            'prod.dc_north.shop_cluster.webshop': 'sales.online.webshop',
            'prod.dc_north.shop_cluster.checkout': 'sales.online.webshop.checkout',
            'prod.dc_north.shop_db_01.warehouse': 'operations.warehouse',
        }


class TestOptions:
    def test_version(self, run):
        result = run('--version')
        assert result.returncode == 0
        assert result.stdout.startswith('archi2likec4 ')

    def test_dry_run_writes_nothing(self, run, workspace):
        result = run('model', 'output', '--dry-run')
        assert result.returncode == 0
        assert 'Dry run complete' in result.stderr
        assert not (workspace / 'output').exists()

    def test_missing_model_exits_2(self, run):
        result = run('no-such-model', 'output')
        assert result.returncode == 2
        assert 'Model root directory does not exist' in result.stderr

    def test_missing_config_exits_2(self, run):
        result = run('model', 'output', '--config', 'no-such.yaml')
        assert result.returncode == 2
        assert 'Config file not found' in result.stderr

    def test_strict_turns_a_warning_into_exit_1(self, run, workspace):
        config = workspace / '.archi2likec4.yaml'
        config.write_text('quality_gates:\n  max_unassigned_systems_warn: 0\n', encoding='utf-8')
        assert run('model', 'output').returncode == 0
        result = run('model', 'strict', '--strict')
        assert result.returncode == 1
        assert not (workspace / 'strict').exists()

    def test_refuses_to_delete_a_directory_it_did_not_create(self, run, workspace):
        mine = workspace / 'mine'
        mine.mkdir()
        (mine / 'notes.txt').write_text('keep me', encoding='utf-8')
        result = run('model', 'mine')
        assert result.returncode == 2
        assert 'Refusing to delete' in result.stderr
        assert (mine / 'notes.txt').read_text(encoding='utf-8') == 'keep me'

    def test_sync_target_keeps_protected_files(self, run, workspace):
        target = workspace / 'portal'
        target.mkdir()
        (target / 'README.md').write_text('ours', encoding='utf-8')
        assert run('model', 'output', '--sync-target', 'portal').returncode == 0
        assert (target / 'README.md').read_text(encoding='utf-8') == 'ours'
        assert (target / 'systems' / 'webshop' / 'model.c4').is_file()
