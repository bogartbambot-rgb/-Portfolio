"""Non-interactive production entry point; requires a persistent MySQL service."""
import logging
import os
import time
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from portfolio.database import database, initialize
from portfolio.production import resolve_database_url, bootstrap_admin


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    log = logging.getLogger('folio.production')
    engine = None
    try:
        url = resolve_database_url()
        if not url or make_url(url).get_backend_name() != 'mysql':
            raise ValueError('A persistent MySQL database is required; configure DB_* or DATABASE_URL.')
        if len(os.getenv('SECRET_KEY', '')) < 32 or os.getenv('SECRET_KEY', '').startswith('REPLACE_'):
            raise ValueError('Set a random SECRET_KEY of at least 32 characters.')
        port = int(os.getenv('PORT', '8000'))
        if not 1 <= port <= 65535:
            raise ValueError('PORT is outside the allowed range.')
        os.environ['COOKIE_SECURE'] = '1'
        os.environ['DATABASE_URL'] = url
        engine, sessions = database(url)
        for attempt in range(1, 13):
            try:
                initialize(engine, sessions, os.getenv('DEMO_CONTENT', '0') == '1')
                created = bootstrap_admin(sessions, os.getenv('BOOTSTRAP_ADMIN_USERNAME', 'admin'),
                                          os.getenv('BOOTSTRAP_ADMIN_PASSWORD', ''))
                log.info('First admin created; remove the bootstrap password variable after verification.' if created else 'Existing admin retained.')
                break
            except OperationalError as exc:
                # Retry connection errors only, not bad credentials or invalid schema.
                code = getattr(exc.orig, 'args', (None,))[0]
                if code not in (2002, 2003, 2006, 2013, 2055) or attempt == 12:
                    raise
                log.warning('MySQL not ready (attempt %d/12). Retrying in 5 seconds.', attempt)
                time.sleep(5)
        log.info('Database initialized; starting production web server.')
    except (ValueError, SQLAlchemyError, ImportError) as exc:
        if isinstance(exc, ValueError):
            # Do not print driver parsing errors that could contain credentials.
            log.error('Invalid production configuration. Check DB_* / DATABASE_URL, SECRET_KEY, PORT and bootstrap password. (%s)', type(exc).__name__)
        else:
            log.error('Database setup failed (%s). Check MySQL status, private host and credentials.', type(exc).__name__)
        return 1
    finally:
        if engine is not None:
            engine.dispose()
    import uvicorn
    from portfolio.app import create_app
    uvicorn.run(create_app(database_url=url, secure=True), host='0.0.0.0', port=port)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
