import hashlib, secrets, hmac, re
from urllib.parse import urlsplit

def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return f'scrypt:{salt}:{digest}'

def verify_password(password, stored):
    try:
        if len(password.encode()) > 256: return False
        method, salt, expected = stored.split(':')
        if method != 'scrypt': return False
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False

def valid_url(value):
    if not value: return True
    if len(value) > 500 or any(c.isspace() or ord(c)<32 for c in value) or '\\' in value: return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme in ('http','https') and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError: return False

def valid_email(value):
    return len(value) <= 254 and bool(re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+', value))

def csrf_token(request):
    if 'csrf' not in request.session:
        request.session['csrf'] = secrets.token_urlsafe(32)
    return request.session['csrf']

def csrf_valid(request, form):
    expected = request.session.get('csrf','')
    received = form.get('csrf','')
    return bool(expected and isinstance(received,str) and hmac.compare_digest(expected,received))
