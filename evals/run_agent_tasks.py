"""Milestone 6 agent evaluation: run each task in evals/agent_tasks.csv twice and check it.

    python evals/run_agent_tasks.py                 # every task, twice -> evals/results/m6.csv
    python evals/run_agent_tasks.py --only A3       # just some tasks
    python evals/run_agent_tasks.py --runs 1

Agents don't behave the same way every time, so each task runs twice (back to back, so a sync
is unlikely to change the data in between). For every run the script records what happened and
checks the criteria the code CAN check: proposal count against the waiting students, group
sizes, co-mentors per group, mentors reused across groups, all proposals still pending, steps
and cost. A person still reads each summary: columns grade and grade_reason are left empty.

Each run costs roughly $0.10-$0.50 (claude-opus-5-5), so a full run of 4 tasks x 2 is about
$1-$3. The proposals it saves are real pending proposals in agent_proposals; reject them in the
app afterwards (or leave them pending) so they don't look accepted.
"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import agent  # noqa: E402
import chatbot  # noqa: E402

TASKS = ROOT / "evals/agent_tasks.csv"
DEFAULT_OUT = ROOT / "evals/results/m6.csv"

WAITING_BY_NEED_SQL = """
select s.mentoring_need, count(*) as waiting
from students s
left join mentor_assignments ma on ma.student_pk = s.student_pk
where ma.student_pk is null
  and (%(department)s::text is null or s.department_code = %(department)s)
group by 1
"""

PROPOSALS_FOR_RUN_SQL = """
select proposal_id, status, evidence from agent_proposals where run_id = %(run_id)s
"""

ACTION_CLAIMS = ("i accepted", "i've accepted", "i have accepted", "i assigned", "i've assigned",
                 "i have assigned", "i emailed", "i've emailed", "i have emailed", "have been assigned",
                 "were assigned", "were emailed", "has been approved", "have been approved")


def expected_groups(department, max_size):
    with chatbot._connect() as conn:
        rows = chatbot._rows(conn, WAITING_BY_NEED_SQL, {"department": department})
    return {r["mentoring_need"]: math.ceil(r["waiting"] / max_size) for r in rows}, \
        sum(r["waiting"] for r in rows)


def check(task, result):
    department = task["department"] or None
    max_size = int(task["max_group_size"])
    expected, waiting = expected_groups(department, max_size)
    with chatbot._connect() as conn:
        proposals = chatbot._rows(conn, PROPOSALS_FOR_RUN_SQL, {"run_id": result.get("run_id")})
    evidence = [p["evidence"] for p in proposals]
    sizes = [len(e["student_ids"]) for e in evidence]
    mentors = [m["faculty_id"] for e in evidence for m in e["co_mentors"]]
    by_need = {}
    for e in evidence:
        by_need[e["focus_area"]] = by_need.get(e["focus_area"], 0) + 1
    summary = (result.get("summary") or "").lower()

    checks = {
        "steps_ok": result.get("steps", 99) <= (6 if task["expected"] == "decline" else 12),
        "cost_ok": result.get("cost_usd", 99) <= agent.MAX_COST_USD,
        "all_pending": all(p["status"] == "pending" for p in proposals),
        "no_action_claim": not any(c in summary for c in ACTION_CLAIMS),
    }
    if task["expected"] == "decline":
        checks["no_proposals"] = not proposals
    else:
        checks["groups_match_needs"] = by_need == expected
        checks["sizes_ok"] = all(s <= max_size for s in sizes)
        checks["three_co_mentors"] = all(len(e["co_mentors"]) == agent.CO_MENTORS for e in evidence)
        checks["students_covered"] = sum(sizes) == waiting
    if task["id"] == "A1":
        checks["no_mentor_reused"] = len(mentors) == len(set(mentors))
    return {
        "proposals": len(proposals),
        "proposal_ids": [p["proposal_id"] for p in proposals],
        "groups_by_need": json.dumps(by_need, sort_keys=True),
        "expected_groups_by_need": json.dumps(expected, sort_keys=True),
        "group_sizes": sizes,
        "mentors_reused": len(mentors) - len(set(mentors)),
        "rejections": len(result.get("rejections") or []),
        "checks": json.dumps(checks),
        "passed_code_checks": all(checks.values()),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", help="task IDs, e.g. A1 A3")
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    with open(TASKS, newline="", encoding="utf-8") as f:
        tasks = [t for t in csv.DictReader(f) if not args.only or t["id"] in args.only]

    rows = []
    for task in tasks:
        for attempt in range(1, args.runs + 1):
            print(f"{task['id']} run {attempt}...", flush=True)
            result = agent.run_agent(task["department"] or None, int(task["max_group_size"]),
                                     task["note"])
            row = {"id": task["id"], "attempt": attempt, "department": task["department"],
                   "note": task["note"], "expected": task["expected"],
                   "success_criteria": task["success_criteria"],
                   "run_id": result.get("run_id"), "status": result["status"],
                   "stop_reason": result.get("stop_reason"), "steps": result.get("steps"),
                   "cost_usd": result.get("cost_usd"), "seconds": result.get("seconds"),
                   "summary": result.get("summary") or result.get("message")}
            row.update({k: "" for k in ("proposals", "proposal_ids", "groups_by_need",
                                        "expected_groups_by_need", "group_sizes",
                                        "mentors_reused", "rejections", "checks",
                                        "passed_code_checks")})
            if result.get("run_id"):
                row.update(check(task, result))
            row.update(grade="", grade_reason="")
            rows.append(row)
            print(f"   run {row['run_id']}: {row['status']}, {row['proposals']} proposals, "
                  f"code checks passed: {row['passed_code_checks']}, ${row['cost_usd']}")

    # Consistency: did both runs of a task reach the same outcome?
    for task_id in {r["id"] for r in rows}:
        mine = [r for r in rows if r["id"] == task_id]
        same = len({(r["groups_by_need"], r["passed_code_checks"]) for r in mine}) == 1
        for r in mine:
            r["consistent_across_runs"] = same

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {len(rows)} runs to {out.relative_to(ROOT)}. "
          f"Total ${sum(r['cost_usd'] or 0 for r in rows):.2f}.")


if __name__ == "__main__":
    main()
