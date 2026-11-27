from urllib.parse import urljoin, urlsplit
import re
from fastapi.testclient import TestClient
from portfolio.app import create_app


def test_proxy_safe_static_assets(tmp_path):
    app = create_app('sqlite:///'+str(tmp_path/'proxy.db'), 'test-secret-'*5, demo=True, secure=True)
    # Simulate HTTPS termination at a proxy: ASGI receives an HTTP request.
    with TestClient(app, base_url='http://portfolio.example') as client:
        for page in ('/', '/projects', '/resume', '/admin/login'):
            r = client.get(page)
            assert r.status_code == 200
            paths = re.findall(r'(?:href|src)="([^" ]+\.(?:css|js)(?:\?[^" ]*)?)"', r.text)
            assert len(paths) == 3
            for path in paths:
                assert path.startswith('/static/')
                assert urlsplit(urljoin('https://portfolio.example'+page, path)).scheme == 'https'
                asset = client.get(path)
                assert asset.status_code == 200
                assert asset.headers['content-type'].startswith('text/css') if '.css' in path else 'javascript' in asset.headers['content-type']
                assert asset.headers['x-content-type-options'] == 'nosniff'
                assert len(asset.content) > 100
        sw = client.get('/sw.js')
        assert 'folio-public-v3.6.1' in sw.text
        for path in paths:
            assert path in sw.text
