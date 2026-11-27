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
