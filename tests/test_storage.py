from concurrent.futures import ThreadPoolExecutor
import sqlite3

import pytest
from app.main import db


def test_concurrent_storage(tmp_path, monkeypatch):
    path = tmp_path / 'concurrent.sqlite'
    monkeypatch.setenv('CHEMSTOCH_DB', str(path))

    def insert(i):
        with db() as c:
            return c.execute(
                'INSERT INTO runs(created,request,result) VALUES(?,?,?)',
                (str(i), '{}', '{}'),
            ).lastrowid

    with ThreadPoolExecutor(max_workers=16) as pool:
        ids = list(pool.map(insert, range(100)))
    assert len(set(ids)) == 100
    with db() as c:
        assert c.execute('SELECT COUNT(*) FROM runs').fetchone()[0] == 100
        assert c.execute('PRAGMA journal_mode').fetchone()[0].lower() == 'wal'

    with pytest.raises(RuntimeError):
        with db() as c:
            c.execute('INSERT INTO runs(created,request,result) VALUES(?,?,?)', ('rollback', '{}', '{}'))
            raise RuntimeError('test rollback')
    with db() as c:
        assert c.execute('SELECT COUNT(*) FROM runs').fetchone()[0] == 100

    # Confirm that committed results are visible to a fresh connection.
    c = sqlite3.connect(path)
    try:
        assert c.execute('SELECT COUNT(*) FROM runs').fetchone()[0] == 100
    finally:
        c.close()
