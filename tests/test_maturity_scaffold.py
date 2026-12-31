"""Tests for the deployment.c4 scaffold."""

from archi2likec4.maturity.gaps import Gap, GapCode, Severity
from archi2likec4.maturity.scaffold import generate_scaffold_deployment
from archi2likec4.maturity.scoring import SystemScore


def _score(*codes: str) -> SystemScore:
    gaps = [Gap(code=c, severity=Severity.BLOCKER, element_id='crm', element_name='CRM', remediation=f'fix {c}')
            for c in codes]
    return SystemScore(system_id='crm', system_name='CRM', score=70, tier='partial', gaps=gaps)


def test_undeployed_system_gets_a_commented_out_block():
    text = generate_scaffold_deployment('crm', 'CRM', _score(GapCode.DEPLOY), ['api', 'db'], env='test')
    assert '// MATURITY: 70/100 (PARTIAL)' in text
    assert f'// {GapCode.DEPLOY}: fix {GapCode.DEPLOY}' in text
    assert '//   instanceOf crm.api\n  //   instanceOf crm.db' in text
    assert '// extend test.{dc}.{zone}.{vm} {' in text
    # Only the two block headers are live code, everything inside is a comment.
    live = [line for line in text.splitlines() if line.strip() and not line.strip().startswith('//')]
    assert live == ['deployment {', '}', 'views {', '}']


def test_system_without_subsystems_is_placed_itself():
    assert '//   instanceOf crm\n' in generate_scaffold_deployment('crm', 'CRM', _score(GapCode.DEPLOY), [])


def test_deployed_system_gets_the_header_only():
    text = generate_scaffold_deployment('crm', 'CRM', _score(GapCode.DESC), [])
    assert 'deployment {' not in text
    assert 'See MATURITY.md for details.' in text


def test_header_without_gaps():
    assert 'GAP-' not in generate_scaffold_deployment('crm', 'CRM', _score(), [])
