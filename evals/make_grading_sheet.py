"""Turn an evaluation results CSV into a readable grading sheet (Markdown).

    python evals/make_grading_sheet.py                       # evals/results/m5.csv
    python evals/make_grading_sheet.py evals/results/m5.csv

Writes evals/results/<name>_grading_sheet.md: for each question, the chatbot's answer next
to the expected behavior and the correct result from the reference SQL, with blanks for
your grade and reason. It only reformats the CSV; it never grades anything.
"""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOWN_ROWS = 12  # reference rows shown per question; the CSV keeps more

GRADES = ("correct, partial, wrong, declined_correctly, should_have_declined, "
          "declined_wrongly")


def table(rows):
    columns = list(rows[0])
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        lines.append("| " + " | ".join(str(row[c]) for c in columns) + " |")
    return "\n".join(lines)


def reference_block(row):
    text = row["reference_result"]
    if not text.startswith("["):
        return text
    data = json.loads(text.split(" ... (")[0])
    total = int(row["reference_rows"])
    if not data:
        return "(the query returned no rows)"
    shown = table(data[:SHOWN_ROWS])
    if total > SHOWN_ROWS:
        shown += f"\n\n*Showing {SHOWN_ROWS} of {total} rows.*"
    return shown


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evals/results/m5.csv"
    rows = list(csv.DictReader(open(source, encoding="utf-8")))
    out = source.with_name(source.stem + "_grading_sheet.md")
    parts = [
        f"# Grading sheet for {source.name}",
        "",
        "For each question, compare **the chatbot's answer** with **what a correct answer "
        "does** and **the correct result** (from the reference SQL, run at the same time). "
        "Then fill in the grade and a one-line reason.",
        "",
        f"Grades: {GRADES}.",
        "",
    ]
    for row in rows:
        calls = json.loads(row["tool_calls"])
        call_text = "; ".join(
            f"`{c['tool']}({', '.join(f'{k}={v!r}' for k, v in c['arguments'].items())})` "
            f"-> {c['error'] or str(c['rows']) + ' rows'}" for c in calls) or "none"
        answer = "\n".join("> " + line for line in row["answer"].splitlines())
        parts += [
            "---",
            "",
            f"## {row['id']} ({row['category']}): {row['question']}",
            "",
            f"**What a correct answer does:** {row['correct_behavior']}",
            "",
            "**The chatbot's answer:**",
            "",
            answer,
            "",
            f"**Tools it used:** {call_text}  ",
            f"**Cost and time:** ${float(row['cost_usd']):.4f}, {row['seconds']} s",
            "",
            "**Correct result (reference SQL):**",
            "",
            reference_block(row),
            "",
            "**My grade:** ",
            "",
            "**My reason:** ",
            "",
        ]
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"Wrote {out.resolve().relative_to(ROOT)}")


if __name__ == "__main__":
    main()
