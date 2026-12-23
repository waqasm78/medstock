import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verify_backup.py"


@pytest.mark.parametrize("quantities,code", [((5, -5), 0), ((5, -6), 1), ((5, 0), 1)])
def test_verify_backup(tmp_path, quantities, code):
    path = tmp_path / "copy.sqlite3"
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE inventory_product (id)")
    db.execute("CREATE TABLE inventory_batch (id)")
    db.execute("CREATE TABLE inventory_stockmovement (batch_id, quantity)")
    db.executemany("INSERT INTO inventory_stockmovement VALUES (1, ?)", [(q,) for q in quantities])
    db.commit()
    db.close()
    assert subprocess.run([sys.executable, str(SCRIPT), str(path)]).returncode == code
