"""Procedural checks and the SQLite adapter for the studio prototype."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]


def check_inventory(requirements, files):
    grouped = {slot: [] for slot in requirements}
    issues = []
    if not requirements:
        issues.append("EMPTY_SPEC")
    for slot, fmt, version in files:
        if slot in grouped:
            grouped[slot].append((fmt, version))
        else:
            issues.append(f"UNEXPECTED {slot}")
    for slot, candidates in grouped.items():
        if not candidates:
            issues.append(f"MISSING {slot}")
        elif len(candidates) > 1:
            issues.append(f"DUPLICATE {slot}")
    return grouped, issues


def check_metadata(requirements, grouped, approved):
    issues = []
    if approved is None:
        issues.append("NO_APPROVAL")
    for slot, candidates in grouped.items():
        if len(candidates) != 1:
            continue
        fmt, version = candidates[0]
        if fmt != requirements[slot]:
            issues.append(f"FORMAT {slot}")
        if approved is not None and version != approved:
            issues.append(f"VERSION {slot}")
    return issues


def evaluate(requirements, files, approved):
    grouped, inventory = check_inventory(requirements, files)
    metadata = check_metadata(requirements, grouped, approved)
    return ["BLOCKED", *inventory, *metadata] if inventory or metadata else ["READY"]


def load_delivery(db, project, attempt):
    params = (project, attempt)
    if db.execute("SELECT 1 FROM delivery WHERE project_id=? AND attempt=?", params
                  ).fetchone() is None:
        raise ValueError(f"Unknown delivery {project}/{attempt}")
    approval = db.execute("SELECT version FROM approval WHERE project_id=?",
                          (project,)).fetchone()
    requirements = dict(db.execute(
        "SELECT slot, format FROM requirement WHERE project_id=? ORDER BY slot",
        (project,)))
    files = list(db.execute(
        "SELECT slot, format, version FROM delivery_file "
        "WHERE project_id=? AND attempt=? ORDER BY ordinal", params))
    return requirements, files, approval[0] if approval else None


def create_demo(db):
    for name in ("schema.sql", "demo.sql"):
        db.executescript((ROOT / "db" / name).read_text(encoding="utf-8"))


def write_case(target, requirements, files, approved):
    rows = [f"A\t{approved if approved is not None else '-'}"]
    rows.extend(f"R\t{slot}\t{fmt}" for slot, fmt in requirements.items())
    rows.extend(f"F\t{slot}\t{fmt}\t{version}" for slot, fmt, version in files)
    target.write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as connection:
        create_demo(connection)
        for attempt in (1, 2):
            print(f"PROJECT 1 / DELIVERY {attempt}")
            print(*evaluate(*load_delivery(connection, 1, attempt)), sep="\n")
