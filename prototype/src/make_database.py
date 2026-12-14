"""Initialize a new file-based SQLite database for viewing in a database client."""
import argparse
from pathlib import Path
import sqlite3

from studio import create_demo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    target = parser.parse_args().database
    with target.open("xb"):
        pass
    db = sqlite3.connect(target)
    try:
        create_demo(db)
        db.commit()
        check = db.execute("PRAGMA integrity_check").fetchone()
        if check != ("ok",) or db.execute("PRAGMA foreign_key_check").fetchone():
            raise RuntimeError("Demo database failed integrity checks")
    finally:
        db.close()
    print(target.resolve())


if __name__ == "__main__":
    main()
