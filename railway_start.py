"""Non-interactive production entry point; requires a persistent MySQL service."""
import logging
import os
import time
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from portfolio.database import database, initialize
from portfolio.production import production_settings, bootstrap_admin, ConfigurationError


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    log = logging.getLogger('folio.production')
    engine = None
    try:
        url, port = production_settings()
        log.info('Production configuration validated; connecting to MySQL.')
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
                args = getattr(exc.orig, 'args', ())
                code = args[0] if args else None
                if code not in (2002, 2003, 2006, 2013, 2055) or attempt == 12:
                    raise
                log.warning('MySQL not ready (attempt %d/12). Retrying in 5 seconds.', attempt)
                time.sleep(5)
        log.info('Database initialized; starting production web server.')
    except ConfigurationError as exc:
        log.error('Configuration: %s', exc)
        return 1
    except OperationalError as exc:
        args = getattr(exc.orig, 'args', ())
        code = args[0] if args and isinstance(args[0], int) else None
        hints = {1045: 'Check MySQL username/password references.', 1049: 'Check DB_NAME / MYSQLDATABASE.', 2003: 'Check MySQL service status and private hostname/port.'}
        log.error('MySQL connection failed (code %s). %s', code, hints.get(code, 'Check the MySQL service and connection settings.'))
        return 1
    except (ValueError, SQLAlchemyError, ImportError) as exc:
        log.error('Database or admin initialization failed (%s). Configuration validation passed; check database schema, driver and password hashing support.', type(exc).__name__)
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
