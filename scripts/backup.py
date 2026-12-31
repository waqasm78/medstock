"""Safe backup of the live MedStock database. Standard library only.

Usage: python scripts/backup.py [second_folder]
"""
import argparse
import os
import re
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFY = Path(__file__).resolve().with_name("verify_backup.py")
NAME = re.compile(r"medstock-\d{4}-\d{2}-\d{2}-\d{4}\.sqlite3")
KEEP = 30


def copy_database(source, target):
    """Online copy, safe while the app is running. Includes data still in the WAL."""
    uri = source.resolve().as_uri() + "?mode=rw"  # rw: never create a missing source
    with closing(sqlite3.connect(uri, uri=True, timeout=20)) as src:
        with closing(sqlite3.connect(target)) as dst:
            src.backup(dst)
            dst.execute("PRAGMA journal_mode=DELETE")  # one self-contained file


def prune(folder):
    """Keep the newest KEEP backups made by this script. Other files are left alone."""
    ours = sorted(p for p in folder.iterdir() if NAME.fullmatch(p.name))
    for old in ours[:-KEEP]:
        old.unlink()


def backup(source, folder, second=None):
    if second and not second.is_dir():
        raise OSError(f"second folder not found: {second}")
    folder.mkdir(parents=True, exist_ok=True)
    final = folder / f"medstock-{datetime.now():%Y-%m-%d-%H%M}.sqlite3"
    partial = final.with_name(final.name + ".partial")
    try:
        copy_database(source, partial)
        check = subprocess.run([sys.executable, str(VERIFY), str(partial)],
                               capture_output=True, text=True)
        if check.returncode != 0:
            raise OSError("verification failed\n" + check.stdout + check.stderr)
        os.replace(partial, final)  # only a verified copy gets the real name
    finally:
        partial.unlink(missing_ok=True)
    print(check.stdout.replace("OK\n", ""), end="")
    print(f"Saved: {final}")
    if second:
        temp = second / (final.name + ".partial")
        shutil.copyfile(final, temp)
        os.replace(temp, second / final.name)
        print(f"Copied: {second / final.name}")
        prune(second)
    prune(folder)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Back up the MedStock database.")
    parser.add_argument("second", nargs="?", type=Path, help="extra folder for a copy")
    parser.add_argument("--source", type=Path, default=ROOT / "db.sqlite3")
    parser.add_argument("--backups", type=Path, default=ROOT / "backups")
    args = parser.parse_args(argv)
    try:
        backup(args.source, args.backups, args.second)
    except (sqlite3.Error, OSError) as exc:
        print(f"FAIL: {exc}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
