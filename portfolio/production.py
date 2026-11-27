"""Configuration and first-owner setup for hosted deployments."""
import os
import re
from sqlalchemy import select
from sqlalchemy.engine import URL
from .models import Admin
from .security import hash_password


def resolve_database_url():
    explicit = os.getenv('DATABASE_URL', '').strip()
    if explicit:
        return explicit
    keys = ('DB_HOST', 'DB_PORT', 'DB_USER', 'DB_PASSWORD', 'DB_NAME')
    values = {key: os.getenv(key, '') for key in keys}
    if not any(values.values()):
        return ''
    missing = [key for key, value in values.items() if not value]
    if missing:
        raise ValueError('Missing database variables: ' + ', '.join(missing))
    port = int(values['DB_PORT'])
    if not 1 <= port <= 65535:
        raise ValueError('DB_PORT must be in the range 1–65535.')
    return URL.create('mysql+pymysql', username=values['DB_USER'],
                      password=values['DB_PASSWORD'], host=values['DB_HOST'],
                      port=port, database=values['DB_NAME'],
                      query={'charset': 'utf8mb4'}).render_as_string(hide_password=False)


def bootstrap_admin(sessions, username, password):
    """Only create an owner on an empty admin table; never reset credentials."""
    with sessions.begin() as db:
        if db.scalar(select(Admin.id).limit(1)) is not None:
            return False
        username = username.strip().lower()
        if not re.fullmatch(r'[a-z0-9_.-]{3,80}', username):
            raise ValueError('BOOTSTRAP_ADMIN_USERNAME must be 3–80 valid characters.')
        if password.startswith('REPLACE_WITH_') or not 12 <= len(password) <= 128 or len(password.encode()) > 256:
            raise ValueError('Set BOOTSTRAP_ADMIN_PASSWORD to 12–128 characters (max 256 UTF-8 bytes) for the first deployment.')
        db.add(Admin(username=username, password_hash=hash_password(password)))
        return True
