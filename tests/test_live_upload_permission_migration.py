import sqlite3
from pathlib import Path

import pytest


def test_upgrade_preserves_old_jobs_and_denies_existing_accounts():
    db = sqlite3.connect(':memory:')
    db.executescript('CREATE TABLE automation_accounts(user_id INTEGER PRIMARY KEY);'
                     'CREATE TABLE live_comp_upload_jobs(id TEXT PRIMARY KEY);'
                     "INSERT INTO automation_accounts VALUES(1); INSERT INTO live_comp_upload_jobs VALUES('old');")
    db.executescript(Path('migrations/0033_automation_live_comp_uploads.sql').read_text(encoding='utf8'))
    assert db.execute('SELECT * FROM automation_accounts').fetchone() == (1, 'none', '[]', 1)
    assert db.execute('SELECT * FROM live_comp_upload_jobs').fetchone() == ('old', 'admin', None, None)
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE automation_accounts SET live_comp_upload_access='admin'")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE live_comp_upload_jobs SET source='token'")


@pytest.mark.parametrize('upgraded', [False, True])
def test_job_import_keeps_ownership_and_legacy_defaults(upgraded):
    from scripts.migrate_sqlite_to_postgres import IDENTITY_TABLES, TABLE_ORDER, migrate_table

    source = sqlite3.connect(':memory:')
    source.row_factory = sqlite3.Row
    target = sqlite3.connect(':memory:')
    migration = Path('migrations/0033_automation_live_comp_uploads.sql').read_text(encoding='utf8')
    for connection in (source, target):
        connection.executescript('CREATE TABLE automation_accounts(user_id INTEGER PRIMARY KEY);'
                                 'CREATE TABLE live_comp_upload_jobs(id TEXT PRIMARY KEY,created_by INTEGER);')
    target.executescript(migration)
    source.execute("INSERT INTO live_comp_upload_jobs VALUES('job',7)")
    if upgraded:
        source.executescript(migration)
        source.execute("UPDATE live_comp_upload_jobs SET source='automation',automation_session_version=4,"
                       "automation_grant_version=2")

    class Cursor:
        def executemany(self, sql, rows):
            target.executemany(sql.replace('%s', '?'), rows)

    assert TABLE_ORDER.index('users') < TABLE_ORDER.index('live_comp_upload_jobs')
    assert 'live_comp_upload_jobs' not in IDENTITY_TABLES
    assert migrate_table(source, Cursor(), 'live_comp_upload_jobs') == 1
    expected = ('automation', 4, 2) if upgraded else ('admin', None, None)
    assert target.execute('SELECT * FROM live_comp_upload_jobs').fetchone() == ('job', 7, *expected)
