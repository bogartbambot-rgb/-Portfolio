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
        assert 'folio-public-v3.8.3' in sw.text
        for path in paths:
            assert path in sw.text


def test_native_cursor_without_halo(tmp_path):
    app = create_app('sqlite:///'+str(tmp_path/'cursor.db'), 'test-secret-'*5, demo=True, secure=True)
    with TestClient(app) as client:
        for page in ('/', '/projects', '/skills', '/about', '/achievements', '/trainings', '/resume', '/contact'):
            html = client.get(page).text
            assert 'pointer-halo' not in html
            assert 'particle-field' in html
            assert 'folio-loader' in html
        js = client.get('/static/app.js?v=3.8.3').text
        css = client.get('/static/editorial.css?v=3.8.3').text
        assert 'pointer-halo' not in js + css
        assert 'magnetic-target' in js and 'magnetic-target' in css
        assert 'pointer={x:e.clientX,y:e.clientY}' in js


def test_hero_github_matches_resume_and_magnetic_controls(tmp_path):
    app = create_app('sqlite:///'+str(tmp_path/'github.db'), 'test-secret-'*5, demo=True, secure=True)
    with TestClient(app) as client:
        from portfolio.models import Profile
        from sqlalchemy import select
        with app.state.sessions.begin() as db:
            db.scalar(select(Profile)).github = 'https://github.com/example'
        html = client.get('/').text
        actions = re.search(r'<div class="actions">(.*?)</div>', html, re.S).group(1)
        assert '<a class="button secondary" href="#resume">' in actions
        assert re.search(r'<a class="button secondary" href="https://github\.com/[^" ]+" target="_blank" rel="noopener noreferrer">GitHub</a>', actions)
        js = client.get('/static/app.js?v=3.8.3').text
        css = client.get('/static/editorial.css?v=3.8.3').text
        assert '.actions .button' in js
        assert '.editorial-site .button{border-radius:30px' in css


def test_circular_theme_transition_assets(tmp_path):
    app = create_app('sqlite:///'+str(tmp_path/'theme.db'), 'test-secret-'*5, demo=True, secure=True)
    with TestClient(app) as client:
        html = client.get('/').text
        assert 'theme-toggle-label' in html and 'theme-toggle-icon' in html
        js = client.get('/static/app.js?v=3.8.3').text
        css = client.get('/static/editorial.css?v=3.8.3').text
        assert 'document.startViewTransition(commit)' in js
        assert 'Math.hypot(Math.max(x, innerWidth - x)' in js
        assert 'theme-reveal-fallback' in js and 'layer?.remove()' in js
        assert 'reducedThemeMotion.matches' in js
        assert "localStorage.setItem('folio-theme', theme)" in js
        assert '::view-transition-new(root)' in css
        assert 'clip-path: var(--theme-reveal-end)' in css
        assert '.theme-reveal-fallback.to-light { background: #dedfe1; }' in css
