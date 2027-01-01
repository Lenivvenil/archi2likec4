"""Start ``archi2likec4 web`` and use it over HTTP the way a browser does."""

import http.cookiejar
import re
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

import pytest

from .conftest import command


class Browser:
    """Minimal client: keeps cookies, follows redirects, sends the CSRF token of the last page."""

    def __init__(self, base: str):
        self.base = base
        self.token = ''
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def get(self, path: str) -> str:
        return self._read(urllib.request.Request(self.base + path))

    def post(self, path: str, **form: str) -> str:
        data = urllib.parse.urlencode({'_csrf_token': self.token, **form}).encode()
        return self._read(urllib.request.Request(self.base + path, data=data))

    def _read(self, request: urllib.request.Request) -> str:
        with self.opener.open(request, timeout=10) as response:
            page = response.read().decode('utf-8')
        found = re.search(r'name="_csrf_token" value="([0-9a-f]+)"', page)
        if found:
            self.token = found.group(1)
        return page


@pytest.fixture
def browser(workspace):
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
    log = (workspace / 'web.log').open('w')
    server = subprocess.Popen([*command(), 'web', 'model', '--port', str(port)], cwd=workspace,
                              stdout=log, stderr=subprocess.STDOUT)
    client = Browser(f'http://127.0.0.1:{port}')
    try:
        for _ in range(100):
            try:
                client.get('/')
                break
            except (urllib.error.URLError, ConnectionError):
                if server.poll() is not None:
                    break
                time.sleep(0.1)
        else:
            pytest.fail('web UI did not start')
        assert server.poll() is None, (workspace / 'web.log').read_text()
        yield client
    finally:
        server.terminate()
        server.wait(timeout=10)
        log.close()


def test_pages_show_the_model(browser):
    assert 'QA-' in browser.get('/')
    hierarchy = browser.get('/hierarchy')
    for name in ('Webshop', 'Warehouse', 'CRM', 'Identity Provider', 'Payment Provider'):
        assert name in hierarchy
    assert 'Legacy Shop' not in hierarchy  # lives in the trash folder


def test_assigning_a_domain_is_saved_and_used_by_the_next_conversion(browser, run, workspace):
    page = browser.post('/assign-domain', name='CRM', domain='operations', redirect='/remediations')
    assert 'CRM' in page
    assert 'CRM: operations' in (workspace / '.archi2likec4.yaml').read_text(encoding='utf-8')

    assert run('model', 'output').returncode == 0
    assert "crm = system 'CRM'" in (workspace / 'output' / 'domains' / 'operations.c4').read_text(encoding='utf-8')


def test_post_without_a_csrf_token_is_rejected(browser, workspace):
    before = (workspace / '.archi2likec4.yaml').read_text(encoding='utf-8')
    browser.token = ''
    with pytest.raises(urllib.error.HTTPError) as error:
        browser.post('/assign-domain', name='CRM', domain='operations')
    assert error.value.code == 403
    assert (workspace / '.archi2likec4.yaml').read_text(encoding='utf-8') == before
