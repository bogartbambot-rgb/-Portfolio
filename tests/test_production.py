import pytest
from sqlalchemy import select
from sqlalchemy.engine import make_url
from portfolio.database import database, initialize
from portfolio.models import Admin
from portfolio.production import resolve_database_url, bootstrap_admin
from portfolio.security import verify_password

@pytest.fixture
def config(monkeypatch):
    for key in ('DATABASE_URL','DB_HOST','DB_PORT','DB_USER','DB_PASSWORD','DB_NAME'):
        monkeypatch.delenv(key, raising=False)
    return monkeypatch


def test_mysql_url_reserved_characters(config):
    for k,v in dict(DB_HOST='mysql.railway.internal', DB_PORT='3306', DB_USER='root', DB_PASSWORD='p@ss:/?#%+', DB_NAME='railway').items():
        config.setenv(k,v)
    url = make_url(resolve_database_url())
    assert url.drivername == 'mysql+pymysql'
    assert url.password == 'p@ss:/?#%+'
    assert url.host == 'mysql.railway.internal'
    assert url.database == 'railway'
    assert url.query['charset'] == 'utf8mb4'


def test_explicit_database_url_priority(config):
    config.setenv('DATABASE_URL','sqlite:///local.db')
    config.setenv('DB_HOST','mysql.railway.internal')
    assert resolve_database_url() == 'sqlite:///local.db'


def test_missing_database_variables(config):
    config.setenv('DB_HOST','mysql.railway.internal')
    with pytest.raises(ValueError, match='DB_PASSWORD'):
        resolve_database_url()


def test_bootstrap_never_resets_owner(tmp_path):
    engine,sessions=database('sqlite:///'+str(tmp_path/'production.db'))
    initialize(engine,sessions)
    with pytest.raises(ValueError): bootstrap_admin(sessions,'admin','short')
    assert bootstrap_admin(sessions,'admin','strong-password-123')
    assert not bootstrap_admin(sessions,'another','different-password-123')
    assert not bootstrap_admin(sessions,'admin','')
    with sessions() as db:
        admins=db.scalars(select(Admin)).all()
        assert len(admins)==1 and admins[0].username=='admin'
        assert verify_password('strong-password-123',admins[0].password_hash)
    engine.dispose()


def test_production_refuses_sqlite(config, monkeypatch):
    import railway_start
    config.setenv('DATABASE_URL','sqlite:///not-created.db')
    assert railway_start.main()==1

@pytest.fixture
def production_config(config):
    config.setenv('DATABASE_URL', 'mysql://root:example-password@mysql.railway.internal:3306/railway')
    config.setenv('SECRET_KEY', 'random-test-key-only-not-production-123456789')
    config.setenv('PORT', '8080')
    return config


def test_railway_mysql_url_normalized(production_config):
    from portfolio.production import production_settings
    raw, port = production_settings()
    url = make_url(raw)
    assert url.drivername == 'mysql+pymysql'
    assert url.host == 'mysql.railway.internal'
    assert url.query['charset'] == 'utf8mb4'
    assert port == 8080


@pytest.mark.parametrize('key,value,message', [
    ('DATABASE_URL', '${{MySQL.MYSQL_URL}}', 'DATABASE_URL contains an unresolved'),
    ('DATABASE_URL', 'not a URL private-example-secret', 'DATABASE_URL is malformed'),
    ('DATABASE_URL', 'sqlite:///local.db', 'Production requires MySQL'),
    ('SECRET_KEY', 'DITO_ANG_GENERATED_KEY'*3, 'SECRET_KEY must'),
    ('PORT', 'not-a-port', 'PORT must'),
])
def test_specific_safe_config_errors(production_config, key, value, message, caplog):
    import railway_start
    production_config.setenv(key, value)
    assert railway_start.main() == 1
    assert message in caplog.text
    assert value not in caplog.text
    assert 'example-password' not in caplog.text


def test_unresolved_db_port(config):
    from portfolio.production import ConfigurationError
    for key, value in dict(DB_HOST='mysql.railway.internal', DB_PORT='${{MySQL.MYSQLPORT}}', DB_USER='root', DB_PASSWORD='test-password', DB_NAME='railway').items():
        config.setenv(key,value)
    with pytest.raises(ConfigurationError, match='DB_PORT contains an unresolved'):
        resolve_database_url()


def test_bootstrap_rejects_long_placeholder(tmp_path):
    from portfolio.production import ConfigurationError
    engine,sessions=database('sqlite:///'+str(tmp_path/'bootstrap.db'))
    initialize(engine,sessions)
    with pytest.raises(ConfigurationError, match='BOOTSTRAP_ADMIN_PASSWORD'):
        bootstrap_admin(sessions,'admin','DITO_ANG_GENERATED_PASSWORD')
    engine.dispose()
