"""Week 3 data-quality checks. Run it from the project folder:

    python scripts/run_quality_checks.py              # every check
    python scripts/run_quality_checks.py E4 E6a       # only checks whose id starts with these

Runs each "-- @check" query in db/quality_checks.sql and prints the results under the
date and time they were measured, so every number in docs/data_quality.md can be dated.

Connects as the read-only role (APP_DATABASE_URL), so a check can never change data.
Never prints the connection string.
"""

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

CHECKS_FILE = Path(__file__).resolve().parent.parent / "db" / "quality_checks.sql"
HEADER = re.compile(r"^-- @check (\S+): (.+)$", re.MULTILINE)


def read_checks():
    """Split the SQL file into [(id, title, query), ...] at each '-- @check' line."""
    text = CHECKS_FILE.read_text(encoding="utf-8")
    headers = list(HEADER.finditer(text))
    checks = []
    for i, match in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        body = text[match.end():end]
        # Keep only the statement: drop comment lines and everything after the semicolon.
        sql_lines = [line for line in body.splitlines() if not line.strip().startswith("--")]
        query = "\n".join(sql_lines).split(";")[0].strip()
        checks.append((match.group(1), match.group(2), query))
    return checks


def show(columns, rows):
    """Print a small left-aligned table."""
    cells = [[("" if v is None else str(v)) for v in row] for row in rows]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]
    print("   " + "  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    for row in cells:
        print("   " + "  ".join(v.ljust(w) for v, w in zip(row, widths)))
    if not rows:
        print("   (no rows)")


def main():
    url = os.environ.get("APP_DATABASE_URL")
    if not url:
        sys.exit("[FAIL] APP_DATABASE_URL is not set. Add it to your .env file (see .env.example).")

    wanted = sys.argv[1:]
    checks = [c for c in read_checks() if not wanted or any(c[0].startswith(w) for w in wanted)]
    if not checks:
        sys.exit("[FAIL] no checks match " + " ".join(wanted))

    print(f"Measured {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
    failed = 0
    try:
        with psycopg.connect(url, connect_timeout=10) as conn:
            for check_id, title, query in checks:
                print(f"\n{check_id}: {title}")
                try:
                    cur = conn.execute(query)
                    show([d.name for d in cur.description], cur.fetchall())
                except psycopg.Error as error:
                    conn.rollback()
                    failed += 1
                    print(f"   [FAIL] {str(error).strip().splitlines()[0]}")
    except psycopg.OperationalError as error:
        sys.exit(f"[FAIL] {str(error).strip().splitlines()[0]}")

    if failed:
        sys.exit(f"\n[FAIL] {failed} of {len(checks)} checks did not run")


if __name__ == "__main__":
    main()
