"""Milestone 5 evaluation runner: ask the chatbot every golden question and record the outcome.

    python evals/run_evals.py                 # all questions -> evals/results/m5.csv
    python evals/run_evals.py --only Q01 Q15  # just these (handy for re-checking one fix)
    python evals/run_evals.py --out evals/results/m5_rerun.csv

For each question in evals/golden_questions.csv it:
  * calls chatbot.ask(), the same function the website uses (not the web page);
  * records the answer, the tool calls, input/output tokens, cost, and response time;
  * runs the question's reference_sql as app_reader and records the correct result;
  * leaves two empty columns, grade and grade_reason, for YOU to fill in.
Grades: correct, partial, wrong, declined_correctly, should_have_declined, declined_wrongly.

Each question costs a few cents (claude-opus-5-5 prices are in app/chatbot.py), so a full run
of 18 questions is roughly $0.50-$1.00. It pauses between questions and, if rate-limited,
waits and retries.
"""

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import chatbot  # noqa: E402  (needs the path above)

load_dotenv(ROOT / ".env")

GOLDEN = ROOT / "evals" / "golden_questions.csv"
DEFAULT_OUT = ROOT / "evals" / "results" / "m5.csv"
PAUSE_SECONDS = 2          # between questions
RATE_LIMIT_WAIT = 30       # seconds to wait after a rate-limit error
MAX_ATTEMPTS = 3
REFERENCE_ROW_CAP = 60     # rows of the reference result saved per question

COLUMNS = ["id", "category", "question", "correct_behavior", "answer", "tool_calls",
           "input_tokens", "output_tokens", "cost_usd", "seconds", "ok", "error_kind",
           "reference_rows", "reference_result", "grade", "grade_reason"]


def reference_result(sql):
    """Run the golden question's reference SQL as the read-only role."""
    if not sql.strip():
        return 0, "(no reference SQL: the correct behavior is to decline)"
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        cur = conn.execute(sql)
        columns = [c.name for c in cur.description]
        rows = [dict(zip(columns, r)) for r in cur.fetchall()]
    shown = rows[:REFERENCE_ROW_CAP]
    text = json.dumps(shown, default=str)
    if len(rows) > REFERENCE_ROW_CAP:
        text += f" ... ({len(rows) - REFERENCE_ROW_CAP} more rows not saved)"
    return len(rows), text


def ask_with_retry(question):
    for attempt in range(1, MAX_ATTEMPTS + 1):
        result = chatbot.ask(question)
        if result["error_kind"] != "rate_limit":
            return result
        print(f"    rate-limited; waiting {RATE_LIMIT_WAIT}s (attempt {attempt})")
        time.sleep(RATE_LIMIT_WAIT)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="question IDs to run, e.g. Q01 Q15")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    with open(GOLDEN, newline="", encoding="utf-8") as f:
        questions = list(csv.DictReader(f))
    if args.only:
        questions = [q for q in questions if q["id"] in set(args.only)]

    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    total_cost = 0.0
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for i, q in enumerate(questions, 1):
            print(f"[{i}/{len(questions)}] {q['id']}: {q['question'][:70]}")
            result = ask_with_retry(q["question"])
            try:
                ref_rows, ref_text = reference_result(q["reference_sql"])
            except psycopg.Error as error:
                ref_rows, ref_text = 0, f"(reference SQL failed: {type(error).__name__})"
            calls = [{"tool": c["tool"], "arguments": c["arguments"], "rows": c["rows"],
                      "error": c["error"]} for c in result["tool_calls"]]
            writer.writerow({
                "id": q["id"], "category": q["category"], "question": q["question"],
                "correct_behavior": q["correct_behavior"], "answer": result["answer"],
                "tool_calls": json.dumps(calls), "input_tokens": result["input_tokens"],
                "output_tokens": result["output_tokens"], "cost_usd": result["cost_usd"],
                "seconds": result["seconds"], "ok": result["ok"],
                "error_kind": result["error_kind"] or "", "reference_rows": ref_rows,
                "reference_result": ref_text, "grade": "", "grade_reason": "",
            })
            f.flush()
            total_cost += result["cost_usd"]
            print(f"    {len(calls)} tool calls, ${result['cost_usd']:.4f}, {result['seconds']}s")
            time.sleep(PAUSE_SECONDS)
    print(f"\nSaved {len(questions)} rows to {out.relative_to(ROOT)}. "
          f"Total cost about ${total_cost:.2f}.")


if __name__ == "__main__":
    main()
