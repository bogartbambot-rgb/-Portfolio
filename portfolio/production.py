"""Configuration and first-owner setup for hosted deployments."""
import os
import re
from sqlalchemy import select
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from .models import Admin
from .security import hash_password


class ConfigurationError(ValueError):
    """Only fixed, secret-free messages may be used with this exception."""


def unresolved(value):
    return '${{' in value


def placeholder(value):
    return value.upper().startswith(('REPLACE_', 'DITO_ANG_', 'ILAGAY_ANG_', 'YOUR_', 'CHANGE_ME'))


def validated_port(name, value):
    if unresolved(value):
        raise ConfigurationError(f'{name} contains an unresolved Railway reference. Check the MySQL service name and variable.')
    if not re.fullmatch(r'[0-9]{1,5}', value.strip()) or not 1 <= int(value) <= 65535:
        raise ConfigurationError(f'{name} must be an integer from 1 to 65535.')
    return int(value)


def resolve_database_url():
    explicit = os.getenv('DATABASE_URL', '').strip()
    if explicit:
        return explicit
    keys = ('DB_HOST', 'DB_PORT', 'DB_USER', 'DB_PASSWORD', 'DB_NAME')
    values = {key: os.getenv(key, '') for key in keys}
    if not any(values.values()):
        return ''
    missing = [key for key, value in values.items() if not value.strip()]
    if missing:
        raise ConfigurationError('Missing database variables: ' + ', '.join(missing))
    for key, value in values.items():
        if unresolved(value):
            raise ConfigurationError(f'{key} contains an unresolved Railway reference. Check the MySQL service name and variable.')
    port = validated_port('DB_PORT', values['DB_PORT'])
    return URL.create('mysql+pymysql', username=values['DB_USER'],
                      password=values['DB_PASSWORD'], host=values['DB_HOST'].strip(),
                      port=port, database=values['DB_NAME'],
                      query={'charset': 'utf8mb4'}).render_as_string(hide_password=False)


def production_settings():
    """Validate before connecting; never include supplied values in errors."""
    url = resolve_database_url()
    if not url:
        raise ConfigurationError('Set DATABASE_URL to the MySQL service reference or configure all five DB_* variables.')
    if unresolved(url):
        raise ConfigurationError('DATABASE_URL contains an unresolved Railway reference. Check the MySQL service and MYSQL_URL variable.')
    try:
        parsed = make_url(url)
    except (ValueError, TypeError, ArgumentError):
        # SQLAlchemy parsing errors can include the supplied URL; never print them.
        raise ConfigurationError('DATABASE_URL is malformed. Use the MySQL MYSQL_URL reference or the five DB_* variables.') from None
    if parsed.get_backend_name() != 'mysql':
        raise ConfigurationError('Production requires MySQL; SQLite is for local preview only.')
    if not all((parsed.host, parsed.username, parsed.password, parsed.database)):
        raise ConfigurationError('MySQL connection is missing host, username, password or database name.')
    if parsed.port is not None and not 1 <= parsed.port <= 65535:
        raise ConfigurationError('MySQL connection port must be from 1 to 65535.')
    if parsed.drivername not in ('mysql', 'mysql+pymysql'):
        raise ConfigurationError('Use the mysql or mysql+pymysql database URL scheme.')
    parsed = parsed.set(drivername='mysql+pymysql').update_query_dict({'charset':'utf8mb4'})
    secret = os.getenv('SECRET_KEY', '')
    if len(secret.strip()) < 32 or placeholder(secret.strip()) or unresolved(secret) or secret != secret.strip():
        raise ConfigurationError('SECRET_KEY must be a generated random key of at least 32 characters, without placeholders or surrounding whitespace.')
    port = validated_port('PORT', os.getenv('PORT', '8000'))
    return parsed.render_as_string(hide_password=False), port


def bootstrap_admin(sessions, username, password):
    """Only create an owner on an empty admin table; never reset credentials."""
    with sessions.begin() as db:
        if db.scalar(select(Admin.id).limit(1)) is not None:
            return False
        username = username.strip().lower()
        if not re.fullmatch(r'[a-z0-9_.-]{3,80}', username):
            raise ConfigurationError('BOOTSTRAP_ADMIN_USERNAME must be 3–80 valid characters.')
        if placeholder(password.strip()) or unresolved(password) or not 12 <= len(password) <= 128 or len(password.encode()) > 256:
            raise ConfigurationError('BOOTSTRAP_ADMIN_PASSWORD must be a real password of 12–128 characters (max 256 UTF-8 bytes) for the first deployment.')
        db.add(Admin(username=username, password_hash=hash_password(password)))
        return True
