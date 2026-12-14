"""Run integration checks with the same fixtures in Python and Java."""
import os
import sqlite3
import subprocess

from studio import ROOT, create_demo, evaluate, load_delivery, write_case

CASES = (
    ("T01", 1, 1, ["BLOCKED", "UNEXPECTED draft", "DUPLICATE guide",
                   "MISSING preview", "FORMAT logo", "VERSION logo"]),
    ("T02", 1, 2, ["READY"]),
    ("T03", 1, 3, ["BLOCKED", "MISSING guide", "MISSING logo", "MISSING preview"]),
    ("T04", 2, 1, ["BLOCKED", "NO_APPROVAL"]),
    ("T05", 3, 1, ["BLOCKED", "EMPTY_SPEC"]),
)
REJECTIONS = (
    ("T06", "INSERT INTO delivery_file VALUES (1, 2, 4, 'logo', 'svg', 99)"),
    ("T07", "INSERT INTO delivery_file VALUES (1, 2, 1, 'guide', 'pdf', 2)"),
    ("T08", "UPDATE requirement SET format='exe' WHERE slot='logo'"),
    ("T09", "INSERT INTO delivery_file VALUES (2, 1, 2, 'logo', 'svg', 2)"),
)


def require_equal(actual, expected):
    if actual != expected:
        raise AssertionError(f"Expected {expected!r}; got {actual!r}")


def main():
    java_bin = os.environ.get("JAVA_BIN", "java")
    javac_bin = os.environ.get("JAVAC_BIN", "javac")
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    subprocess.run([javac_bin, "-encoding", "UTF-8", "-d", str(build),
                    str(ROOT / "src" / "Main.java")], check=True)

    db = sqlite3.connect(":memory:")
    try:
        create_demo(db)
        require_equal(db.execute("PRAGMA foreign_keys").fetchone(), (1,))
        print(f"SQLite {sqlite3.sqlite_version}", flush=True)
        for test_id, project, attempt, expected in CASES:
            case = load_delivery(db, project, attempt)
            require_equal(evaluate(*case), expected)
            target = build / f"{test_id}.tsv"
            write_case(target, *case)
            result = subprocess.run(
                [java_bin, "-cp", str(build), "Main", str(target)],
                check=True, capture_output=True, text=True, encoding="utf-8")
            require_equal(result.stdout.splitlines(), expected)
            print(f"{test_id} PASS Python + Java: {' | '.join(expected)}")

        for test_id, sql in REJECTIONS:
            try:
                with db:
                    db.execute(sql)
            except sqlite3.IntegrityError as exc:
                print(f"{test_id} PASS SQLite: {exc}")
            else:
                raise AssertionError(f"{test_id}: invalid data was accepted")
        require_equal(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        require_equal(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
        print("T10 PASS SQLite: foreign_key_check empty; integrity_check ok")

        try:
            load_delivery(db, 1, 99)
        except ValueError as exc:
            print(f"T11 PASS SQLite adapter: {exc}")
        else:
            raise AssertionError("T11: unknown delivery was accepted")
    finally:
        db.close()


if __name__ == "__main__":
    main()
