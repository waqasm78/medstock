import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def make_db(path, quantities):
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("CREATE TABLE inventory_product (id)")
    db.execute("CREATE TABLE inventory_batch (id)")
    db.execute("CREATE TABLE inventory_stockmovement (batch_id, quantity)")
    db.executemany("INSERT INTO inventory_stockmovement VALUES (1, ?)", [(q,) for q in quantities])
    db.commit()
    return db  # left open, like a running server


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True)


def run_backup(source, backups, *args):
    return run("backup.py", *args, "--source", source, "--backups", backups)


@pytest.mark.parametrize("quantities,code", [((5, -5), 0), ((5, -6), 1), ((5, 0), 1)])
def test_verify_backup(tmp_path, quantities, code):
    path = tmp_path / "copy.sqlite3"
    make_db(path, quantities).close()
    assert run("verify_backup.py", path).returncode == code


def test_backup_of_open_database_is_created_and_verified(tmp_path):
    with closing(make_db(tmp_path / "live.sqlite3", (5, -2))):
        second = tmp_path / "second"
        second.mkdir()
        result = run_backup(tmp_path / "live.sqlite3", tmp_path / "backups", second)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip().endswith("OK") and "Movements: 2" in result.stdout
    (copy,) = (tmp_path / "backups").iterdir()
    assert [p.name for p in second.iterdir()] == [copy.name]


def test_missing_source_fails_and_is_not_created(tmp_path):
    result = run_backup(tmp_path / "none.sqlite3", tmp_path / "backups")
    assert result.returncode == 1 and "FAIL" in result.stdout
    assert not (tmp_path / "none.sqlite3").exists()
    assert list((tmp_path / "backups").iterdir()) == []


@pytest.mark.parametrize("content", ["not a database", None])
def test_bad_source_leaves_no_backup(tmp_path, content):
    source = tmp_path / "bad.sqlite3"
    if content:
        source.write_text(content * 100)
    else:
        make_db(source, (5, -6)).close()  # negative stock fails verification
    assert run_backup(source, tmp_path / "backups").returncode == 1
    assert list((tmp_path / "backups").iterdir()) == []


def test_missing_second_folder_fails(tmp_path):
    make_db(tmp_path / "live.sqlite3", (5,)).close()
    result = run_backup(tmp_path / "live.sqlite3", tmp_path / "backups", tmp_path / "gone")
    assert result.returncode == 1 and "second folder not found" in result.stdout


def test_keeps_newest_30_and_leaves_other_files(tmp_path):
    make_db(tmp_path / "live.sqlite3", (5,)).close()
    backups = tmp_path / "backups"
    backups.mkdir()
    for day in range(1, 32):
        (backups / f"medstock-2020-01-{day:02d}-0900.sqlite3").touch()
    (backups / "medstock-2020-01-01.sqlite3").touch()  # old hand-made copy
    assert run_backup(tmp_path / "live.sqlite3", backups).returncode == 0
    names = {p.name for p in backups.iterdir()}
    assert len(names) == 31
    assert "medstock-2020-01-01.sqlite3" in names
    assert "medstock-2020-01-02-0900.sqlite3" not in names
    assert "medstock-2020-01-03-0900.sqlite3" in names
