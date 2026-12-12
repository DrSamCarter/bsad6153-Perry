"""Week 6 proof that the agent can't approve its own work. Run it from the project folder:

    python scripts/check_agent_roles.py

Connected as agent_writer (AGENT_DATABASE_URL), it tries:
  1. a SELECT on a data table, which should work;
  2. starting a run and saving a pending proposal (its real job), which should work;
  3. a DELETE on a data table, which should fail;
  4. updating a proposal's status to accepted, which should fail;
  5. inserting a new proposal with status = 'accepted', which should fail.
Connected as app_reader (APP_DATABASE_URL), it tries:
  6. accepting a proposal (the review columns), which should work;
  7. changing a proposal's content, which should fail.

Every statement runs inside a transaction that is always rolled back, so nothing is
ever saved, even if a permission were wrong. Never prints a connection string.
"""

import os
import sys

import psycopg
from dotenv import load_dotenv

load_dotenv()

# A run and proposal created inside the test transaction, so the statements have real rows to
# work on. Each check below is rolled back, so these never persist.
SETUP_AGENT = """
with run as (insert into agent_runs (goal) values ('permission test') returning run_id)
insert into agent_proposals (run_id, content, evidence)
select run_id, 'permission test', '{}'::jsonb from run
"""

AGENT_CHECKS = [
    ("SELECT on a data table should work", None, "select count(*) from students", True),
    ("Starting a run and saving a pending proposal should work", None, SETUP_AGENT, True),
    ("DELETE on a data table should fail", None,
     "delete from students where student_id = 1", False),
    ("Updating a proposal's status to accepted should fail", SETUP_AGENT,
     "update agent_proposals set status = 'accepted', reviewed_at = now() "
     "where content = 'permission test'", False),
    ("Inserting a proposal that is already accepted should fail", None,
     "insert into agent_proposals (run_id, content, evidence, status, reviewed_at) "
     "values (1, 'permission test', '{}'::jsonb, 'accepted', now())", False),
]

# app_reader can't create a proposal to test on, so it works on an existing one if there is
# one. With no proposals yet, the UPDATE still runs the permission check and touches 0 rows.
READER_CHECKS = [
    ("Accepting a proposal (review columns only) should work", None,
     "update agent_proposals set status = 'accepted', reviewed_at = now(), "
     "reviewer_note = 'permission test' "
     "where proposal_id = (select min(proposal_id) from agent_proposals)", True),
    ("Changing a proposal's content should fail", None,
     "update agent_proposals set content = 'changed by the app' "
     "where proposal_id = (select min(proposal_id) from agent_proposals)", False),
]


def run_checks(env_name, expected_user, checks):
    url = os.environ.get(env_name)
    if not url:
        print(f"[FAIL] {env_name} is not set. Add it to your .env file (see .env.example).\n")
        return 0, len(checks)
    try:
        conn = psycopg.connect(url, connect_timeout=10)
    except psycopg.OperationalError as error:
        print(f"[FAIL] Could not connect using {env_name}.")
        print(f"       {str(error).strip().splitlines()[0]}\n")
        return 0, len(checks)

    passed = 0
    with conn:
        user = conn.execute("select current_user").fetchone()[0]
        conn.rollback()
        print(f"Connected as database user: {user}\n")
        if user != expected_user:
            print(f"[FAIL] Expected {expected_user}. Check the user name in {env_name}.\n")
            return 0, len(checks)

        for label, setup, statement, should_work in checks:
            print(f"-- {label}")
            print(f"{' '.join(statement.split())};")
            try:
                if setup:
                    conn.execute(setup)
                result = conn.execute(statement)
                if result.description:
                    outcome = f"OK: {result.fetchone()[0]} rows"
                else:
                    outcome = f"OK: {result.rowcount} row(s) affected"
                worked = True
            except psycopg.errors.InsufficientPrivilege as error:
                outcome = f"ERROR: {str(error).strip().splitlines()[0]}"
                worked = False
            finally:
                conn.rollback()  # never keep anything, whatever happened

            ok = worked == should_work
            passed += ok
            print(outcome)
            print(f"[{'ok' if ok else 'FAIL'}] {'as expected' if ok else 'NOT as expected'}\n")
    return passed, len(checks)


print("=== agent_writer ===\n")
a_passed, a_total = run_checks("AGENT_DATABASE_URL", "agent_writer", AGENT_CHECKS)
print("=== app_reader ===\n")
r_passed, r_total = run_checks("APP_DATABASE_URL", "app_reader", READER_CHECKS)

passed, total = a_passed + r_passed, a_total + r_total
print(f"{passed} of {total} checks behaved as expected.")
sys.exit(0 if passed == total else 1)
