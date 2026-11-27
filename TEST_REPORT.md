# Folio v3.3 test report

Executed in Python 3.13.5 with the available installed dependencies:
- `python -m compileall -q portfolio manage.py railway_start.py`: passed.
- `python -m pytest -q`: 29 passed (24 existing tests and 5 production configuration tests).
- Production tests: MySQL URL escaping for reserved password characters, explicit DATABASE_URL priority, missing DB variables, one-time admin bootstrap without credential reset, and refusal to run production with SQLite.
- Existing regression suite uses temporary SQLite databases and includes MySQL schema compilation. No UI or portrait changes in this release.
- Not tested: Docker image build (Docker unavailable), live MySQL/PyMySQL connectivity, actual Railway deployment, device PWA installation. A passing local suite is not proof of production availability.
