"""Week 3 golden-question check. Run it from the project folder:

    python evals/check_reference.py            # run every reference query, save a snapshot
    python evals/check_reference.py --compare  # same, then compare with the previous snapshot

For each row in evals/golden_questions.csv that has reference_sql, it runs the query
as app_reader (APP_DATABASE_URL) inside a READ ONLY transaction that is always rolled
back, so a reference query can never change the data. should_decline questions have
no SQL and are skipped.

A query passes when it runs without error and returns at least one row.
Every run saves the answers to evals/reference_runs/<UTC time>.json. With --compare,
it prints which answers changed since the previous snapshot (Part G).
Exit code 1 if any query fails, so a broken reference query is visible.
"""

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

import psycopg
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
QUESTIONS = HERE / "golden_questions.csv"
RUNS_DIR = HERE / "reference_runs"
TIMEOUT_MS = 15_000  # a reference query should never take longer than this


def to_json(value):
    """Make database values (dates, decimals, intervals) safe to save as JSON."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if value is None or isinstance(value, (int, float, str, bool)):
        return value
    return str(value)  # e.g. timedelta for "age"


def run_all(conn, questions):
    results = {}
    for q in questions:
        sql = q["reference_sql"].strip()
        if not sql:
            continue
        try:
            with conn.transaction():
                conn.execute("set transaction read only")
                conn.execute(f"set local statement_timeout = {TIMEOUT_MS}")
                cur = conn.execute(sql)
                columns = [d.name for d in cur.description]
                rows = [[to_json(v) for v in row] for row in cur.fetchall()]
                raise psycopg.Rollback()  # never keep anything
        except psycopg.Error as error:
            results[q["id"]] = {"ok": False, "error": str(error).strip().splitlines()[0]}
            continue
        results[q["id"]] = {"ok": len(rows) > 0, "row_count": len(rows),
                            "columns": columns, "rows": rows}
    return results


def answer_key(result):
    """The part of a result that counts as 'the answer' when comparing runs.
    Columns that always change (the data's age) are left out."""
    if not result.get("ok"):
        return None
    cols = result["columns"]
    keep = [i for i, c in enumerate(cols) if c != "age"]
    return [[row[i] for i in keep] for row in result["rows"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--compare", action="store_true",
                        help="compare with the previous saved snapshot")
    args = parser.parse_args()

    load_dotenv()
    url = os.environ.get("APP_DATABASE_URL")
    if not url:
        sys.exit("[FAIL] APP_DATABASE_URL is not set. Add it to your .env file (see .env.example).")

    with QUESTIONS.open(newline="", encoding="utf-8") as f:
        questions = list(csv.DictReader(f))

    previous = sorted(RUNS_DIR.glob("*.json")) if args.compare else []

    try:
        conn = psycopg.connect(url, connect_timeout=10)
    except psycopg.OperationalError as error:
        print("[FAIL] Could not connect using APP_DATABASE_URL.")
        sys.exit(f"       {str(error).strip().splitlines()[0]}")

    with conn:
        user = conn.execute("select current_user").fetchone()[0]
        conn.rollback()
        checked_at = datetime.now(timezone.utc)
        results = run_all(conn, questions)

    print(f"Golden-question check at {checked_at:%Y-%m-%d %H:%M} UTC, connected as {user}\n")
    failures = 0
    for q in questions:
        r = results.get(q["id"])
        if r is None:
            print(f"  {q['id']}  skip  ({q['category']}, no reference SQL)")
        elif r["ok"]:
            print(f"  {q['id']}  ok    {r['row_count']:>4} rows")
        else:
            failures += 1
            reason = r.get("error") or "returned no rows"
            print(f"  {q['id']}  FAIL  {reason}")

    RUNS_DIR.mkdir(exist_ok=True)
    out = RUNS_DIR / f"{checked_at:%Y%m%dT%H%MZ}.json"
    out.write_text(json.dumps({"checked_at": checked_at.isoformat(), "user": user,
                               "results": results}, indent=1), encoding="utf-8")
    ran = len(results)
    print(f"\n{ran - failures} of {ran} reference queries passed. Snapshot saved to "
          f"{out.relative_to(HERE.parent)}")

    if args.compare:
        if not previous:
            print("\nNo earlier snapshot to compare with.")
        else:
            before = json.loads(previous[-1].read_text(encoding="utf-8"))
            print(f"\nCompared with {previous[-1].name} (checked {before['checked_at'][:16]} UTC):")
            for qid, r in results.items():
                old = before["results"].get(qid)
                if old is None:
                    print(f"  {qid}  new question")
                elif answer_key(old) == answer_key(r):
                    print(f"  {qid}  same answer")
                else:
                    old_n = old.get("row_count", "error")
                    print(f"  {qid}  CHANGED  (rows {old_n} -> {r.get('row_count', 'error')})")

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
