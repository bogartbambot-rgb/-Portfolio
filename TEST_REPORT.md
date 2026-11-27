# Folio v3.4 Railway repair test report

- Python compileall: passed.
- pytest: 37 passed (29 prior tests + 8 new cases).
- Added tests cover Railway mysql:// URL normalization, unresolved references, malformed URLs, SQLite rejection, placeholder secret, invalid port, and invalid bootstrap password. Validation diagnostics do not echo provided credential values.
- Existing SQLite regression tests passed; UI files and data models unchanged.
- Not tested: live MySQL connection, actual Railway variables, Docker build or Railway deployment. The exact cause of the original generic ValueError is not yet proven. New diagnostic messages identify the failing configuration field or distinguish initialization failures.
