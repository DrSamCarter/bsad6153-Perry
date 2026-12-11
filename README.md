# BSAD 6153 Project: Faculty-Student Mentor Groups

**Student:** &lt;your name&gt;
**My decision:** What information should we collect from faculty who want to mentor?
**Website:** https://mentor-demo-61js.onrender.com

This repository is one complete AI system, built over eight weeks: a real API, synced on a schedule into a
PostgreSQL database, shown on a public website, with a chatbot and an agent that answer and act from your
own data. You build it with an AI coding agent, and you read and verify everything it writes.

---

## Setting up your computer (Week 1 Setup)

You need a **Windows 10/11 or macOS computer where you can install software**, Git, Python 3.12, and your AI
coding agent (Claude Code, Codex, Antigravity, or Copilot). Let your agent help with the installs, but read
every command before you approve it, and keep auto-approve off.

1. **Clone this repository** into a short folder path that isn't synced by OneDrive or Dropbox, for example
   `C:\dev\bsad6153` on Windows or `~/dev/bsad6153` on macOS.
2. **Create and activate a virtual environment** from the project folder:

   | | Windows (PowerShell) | macOS (Terminal) |
   |---|---|---|
   | Create | `py -3.12 -m venv .venv` | `python3.12 -m venv .venv` |
   | Activate | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |

   You'll see `(.venv)` at the start of your prompt when it's active. Activate it every time you open a new terminal.
3. **Install the packages:** `pip install -r requirements.txt`
4. **Create your secrets file:** copy `.env.example` to `.env`, and put a fake value on the `TEST_SECRET=` line.
5. **Check everything:** `python scripts/check_setup.py` should end with `Setup OK`.
6. **Try the website:** `streamlit run app/streamlit_app.py` opens it in your browser. Press Ctrl+C to stop it.

### Working with your AI agent

- **You approve every command.** Read it first, and if you don't understand it, ask the agent what it does.
- **Ask for a plan before code:** "Before writing anything, tell me your plan."
- **Never paste a real key into the chat,** and never ask the agent to print your `.env` file.
- **The agent never gets the owner database password or deploy tokens.** That's how agents delete databases.
- **Record what you directed, read, verified, and decided** in each pull request's AI review log.

---

## Project layout

| Folder | What goes there | When |
|---|---|---|
| `ingest/` | Fetch, load, and sync code | Weeks 1&ndash;3 |
| `db/` | `schema.sql`, `roles.sql`, `queries.sql` | Weeks 2&ndash;6 |
| `docs/` | Data dictionary, logs, reports (see `docs/README.md`) | Every week |
| `evals/` | Golden questions and evaluation runs | Weeks 3&ndash;7 |
| `app/` | Your website (Streamlit) | Weeks 4&ndash;6 |
| `examples/` | A reference tool-using chatbot loop | Week 5 |
| `scripts/` | Setup and database checks | Weeks 0&ndash;2 |
| `data/sample/` | A small sample of raw API data (large downloads go in `data/raw/`, which Git ignores) | Week 1 |

## Secrets: where each one lives

| Secret | On your computer | On Render (website) | In GitHub Actions (sync) |
|---|---|---|---|
| `DATABASE_URL` (owner) | `.env` | **never** | Actions secret |
| `APP_DATABASE_URL` (read-only) | `.env` | environment setting | if your checks need it |
| `AGENT_DATABASE_URL` | `.env` | environment setting | no |
| LLM key, `APP_PASSWORD` | `.env` | environment setting | no |
| Data API key | `.env` | no | Actions secret |

`.env.example` lists the names only. If a secret ever leaks, revoke or rotate it first, then tell the instructor.

---

## Deploying on Render (Week 4)

*I used Render's free `.onrender.com` address, so steps 1 and 3 (a custom domain and its DNS
records) weren't needed. See "My website (Week 4)" below for how mine was deployed.*

1. Claim your free domain through the GitHub Student Developer Pack.
2. In Render, choose **New &gt; Blueprint**, pick this repository, and enter each secret when asked.
   (`render.yaml` describes the service.) Or create a **Web Service** by hand with:
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
   - Environment variables: `PYTHON_VERSION=3.12.4`, `APP_DATABASE_URL`, and later your LLM key and `APP_PASSWORD`
3. Under **Settings &gt; Custom Domains**, add your domain, then add the DNS records Render shows you at your
   registrar. Ask your agent to explain each record before you add it. HTTPS turns on automatically.
4. Free services sleep when idle and take about a minute to wake. Say so on your site.

---

## Troubleshooting

- **`pip install` fails with "No such file or directory" on Windows:** the folder path is too long. Move the
  project to a short path such as `C:\dev\bsad6153` and recreate `.venv`.
- **PowerShell says running scripts is disabled when you activate:** use Command Prompt instead and run
  `.venv\Scripts\activate.bat`, or ask the instructor. Don't change system security settings without asking.
- **`python` opens the Microsoft Store or isn't found:** use `py -3.12` on Windows or `python3.12` on macOS.
- **The database check can't connect:** use Supabase's Session pooler string, check the password, and check
  that your Supabase project isn't paused.

---

## Project proposal (Week 1)

<!-- DRAFT by Claude: rewrite in your own words. -->

**Data source and backup.** I lead the committee developing faculty-student mentor groups at my
college. Real student records are protected by FERPA and this site goes public in Week 4, so the
project uses **Mockaroo**, an API that generates realistic fake records from a schema I define.
Departments and programs are my college's real ones; every person is fictional. Mockaroo
provides two related resource types, faculty and students, linked by each student's assigned mentor.
My instructor approved dummy data. **Backup:** the Random User API (randomuser.me), which needs no
key and pages through generated people with a seed; departments and programs would then be added
in my own code.

**My decision and workflow.** Our mentor program is new, so my current decision is what
information we should collect from faculty who want to mentor. Today I make it by email with my
committee over several days: I draft a list from my notes and the faculty roster, send it out,
then review replies and revise. My first session took 17 minutes, and my confidence afterward was
only 2 out of 5 because I didn't know what the other committee members felt was important. The
system should make that information concrete: store each faculty member's department, program,
mentoring strengths, willingness and capacity in one place, so the committee can see which fields
actually matter for matching students, and where current assignments break those limits.

**Agent idea (first draft).** When a new cohort of students arrives, an agent proposes mentor
assignments: it matches each student's program and mentoring need to a willing faculty member with
room, flags faculty who are over capacity, and drafts welcome emails. It never assigns a student
or sends an email without my approval.

**Risks.** Rate limits: the free plan allows 200 requests a day, and a full fetch uses 6; the
script waits between requests and stops cleanly if the daily limit is reached. Key expiry: the key
is tied to my Mockaroo account and can be regenerated if it leaks. Data volume: small (about 560
records), well under the 1,000-rows-per-request limit. Terms of service: Mockaroo allows any use
of generated data except building another data generator, so storing and publicly displaying it
is fine; the data comes without warranty, so I verify it myself. Finally, the
fake data must never be mistaken for real people; the website will say so.

## How to run this project

1. Set up the virtual environment and packages (see "Setting up your computer" above).
2. Create a free Mockaroo account, copy your API key, and add it to `.env` as
   `MOCKAROO_API_KEY=...` (the name is listed in `.env.example`).
3. Fetch the data from the project folder:

   ```
   python ingest/fetch.py
   ```

   This fetches 60 faculty and 500 students (in 5 batches of 100) and saves raw JSON to
   `data/raw/`, which Git ignores. It uses 6 of the free plan's 200 daily requests. Options:
   `--students`, `--batch-size`, `--faculty`, `--delay`. A small sample is committed in
   `data/sample/`. Field definitions are in `ingest/schemas.py`; field meanings are in
   `docs/data_dictionary.md`.

4. Set up the database (Week 2). In `.env`, put the owner's Session pooler string as
   `DATABASE_URL=...`, then create the tables and load the fetched data:

   ```
   python ingest/load.py --create-schema
   ```

   Running it again adds nothing (every insert is `ON CONFLICT DO NOTHING`).
5. Create the read-only role (Week 3). Paste `db/roles.sql` into the Supabase SQL editor and run it,
   set the `app_reader` password there (never in the repository), and put its pooler string in
   `.env` as `APP_DATABASE_URL=...`. Also run `db/alter_winter_term.sql` once, so the database
   accepts the Winter 2026 entry term. Then prove the role can only read:

   ```
   python scripts/check_roles.py
   ```

6. Sync new and changed records (Week 3):

   ```
   python ingest/sync.py                                       # a manual run
   python ingest/sync.py --replay data/raw/sync/run_0042.json  # re-merge a saved fetch, no API calls
   ```

   Each run adds 25 new students and applies a change feed of 40 existing students, logs itself in
   the `sync_runs` table, and saves its raw fetch to `data/raw/sync/`. Replaying a run's file right
   after that run should insert 0 and update 0. Don't replay an old file: it would put old values back.
7. The schedule. `.github/workflows/sync.yml` runs the sync twice a day (cron `17 */12 * * *`, about
   6:17 am and pm Central; GitHub often starts it late) and can be started by hand from the Actions
   tab. It needs two repository secrets: `DATABASE_URL` (owner, Session pooler) and
   `MOCKAROO_API_KEY`. Each run's raw fetch is kept as a 30-day artifact.
8. Check on the data (all connect as the read-only role):

   ```
   python scripts/status.py                 # last successful update, and the last 7 days of runs
   python scripts/run_quality_checks.py     # data-quality checks E1-E6 from db/quality_checks.sql
   python evals/check_reference.py --compare  # golden questions, compared with the last snapshot
   ```

9. Run the website on your own computer (Week 4). It needs only `APP_DATABASE_URL` in `.env`:

   ```
   streamlit run app/streamlit_app.py
   ```

   It opens at http://localhost:8501. Press Ctrl+C in the terminal to stop it.

10. Turn on the chatbot (Week 5). Add two more lines to `.env`: `ANTHROPIC_API_KEY=...` (a key used
    only for this project, from the Claude Console with prepaid credit and auto-reload off) and
    `APP_PASSWORD=...` (the sign-in password for the chatbot). Restart the website, sign in under
    **Assistant**, and type in the box at the bottom of the window.
11. Run the evaluation (Week 5). This asks the chatbot every golden question and costs roughly
    $0.50&ndash;$1.00 for all 18:

    ```
    python evals/run_evals.py                  # all questions -> evals/results/m5.csv
    python evals/run_evals.py --only Q06 Q07   # just some, e.g. to re-check a fix
    python evals/make_grading_sheet.py         # a readable sheet for grading by hand
    ```

    Grades are added by hand (`evals/results/m5_grades.md`); the code never grades.

## My website (Week 4)

**Live at https://mentor-demo-61js.onrender.com** (all people on it are fictional).

It answers two questions from `db/queries.sql` and my golden questions: which mentors have more
students than they said they could take (Q1), and who would be a good available mentor for each
student still waiting (Q7, with a department dropdown and a "best match if capacity is ignored"
column). The plan is in `docs/app_spec.md`, written before the code.

**How it was deployed.** On Render's free tier, as a **Web Service** created by hand in the Render
dashboard (not the `render.yaml` blueprint), from the **`milestone-4`** branch of this repository,
which Render reads through its GitHub connection (access limited to this one repository).

- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app/streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
- Environment variables, entered in Render's settings and nowhere in this repository:
  `PYTHON_VERSION=3.12.4`, `FRESHNESS_HOURS=36`, and `APP_DATABASE_URL`, the read-only
  `app_reader` connection. The owner connection (`DATABASE_URL`) is never on Render.
- Render redeploys automatically when the deployed branch on GitHub changes.

**Caching: one hour.** Each query result is reused for 3,600 seconds before the database is asked
again. The data only changes when the sync runs, about every 12 hours, so the page is never more
than an hour behind the database. A shorter time would query the database on nearly every visit for
data that hasn't changed; a longer one (for example 12 hours) could hide a fresh sync for most of a
day. Database errors are never cached, so a brief outage clears on the next visit.

**Freshness banner.** The top of the page shows when the data was last synced and how many hours
ago, read from `sync_runs`. It turns into a red warning after 36 hours, my freshness guarantee from
Milestone 3.

**It sleeps when idle.** Render's free tier stops the site after about 15 minutes without visitors,
and the next visit takes about a minute to wake it up. The site's About section says so.

**Not in search engines.** The page asks search engines not to index or follow it
(`<meta name="robots" content="noindex, nofollow">`), because it is full of realistic-looking fake
people. It is still public: anyone with the link can visit.

## My chatbot (Week 5)

**"Ask the data"** is under **Assistant** on the website, behind a password sign-in
(`APP_PASSWORD`); signed-out visitors see only the data views. It runs on the Claude API
(`claude-opus-5-5`) with $5 of prepaid credit and auto-reload off, so the balance is a hard
spending cap.

- **It can't touch the database directly.** It gets five narrow tools in `app/chatbot.py`, each a
  fixed, parameterized query run as the read-only `app_reader`, with inputs checked in code and at
  most 50 rows: `get_data_freshness`, `get_mentor_capacity`, `get_student_group_summary`,
  `get_students` and `get_focus_area_coverage`.
- **Grounding:** it answers only from tool results; the code adds the `Sources:` line and any
  stale-data warning; under each answer, **How this answer was made** shows the tool calls, row
  counts, record IDs, tokens, cost and time. The rules, the "never" list and how each is enforced
  are in `docs/chatbot_rules.md`, with 10 break-it attempts.
- **Limits in code:** 1,000-character questions, 20 questions per session, 6 model calls and
  4,000 tokens per answer; rate limits and the spending cap show a friendly message.
- **Evaluation:** `docs/eval_m5.md` (results, cost, three failures traced to causes).

**Deployment now:** Render deploys from the **`milestone-5`** branch, with `ANTHROPIC_API_KEY` and
`APP_PASSWORD` added to its environment settings (never in this repository).

### What's in each folder so far

| Path | What it does | Week |
|---|---|---|
| `ingest/fetch.py`, `ingest/schemas.py` | First full fetch from Mockaroo, and the field definitions | 1 |
| `ingest/load.py` | Loads the raw JSON into the tables | 2 |
| `ingest/sync.py` | Scheduled sync: new students, change feed, run log, `--replay` | 3 |
| `db/schema.sql`, `db/queries.sql` | The 8 tables, and the decision queries | 2 |
| `db/roles.sql`, `db/alter_winter_term.sql` | The read-only `app_reader` role; the Winter term fix | 3 |
| `db/quality_checks.sql` | The data-quality checks behind `docs/data_quality.md` | 3 |
| `scripts/check_setup.py`, `scripts/check_db.py` | Setup and connection checks | 0&ndash;2 |
| `scripts/check_roles.py`, `scripts/status.py`, `scripts/run_quality_checks.py` | Role proof, data status, quality checks | 3 |
| `evals/golden_questions.csv`, `evals/check_reference.py` | Golden questions and their reference answers; snapshots in `evals/reference_runs/` | 3 |
| `.github/workflows/sync.yml` | The twice-daily sync | 3 |
| `app/streamlit_app.py`, `app/queries.py` | The website, and the SQL behind its two views | 4 |
| `docs/app_spec.md`, `docs/code_tour.md`, `docs/app_verification.md` | Website plan, checked code tour, number checks | 4 |
| `app/chatbot.py` | The chatbot: five read-only tools, limits, the question loop | 5 |
| `evals/run_evals.py`, `evals/make_grading_sheet.py`, `evals/results/` | Evaluation runner, grading sheet, results and my grades | 5 |
| `docs/chatbot_rules.md`, `docs/eval_m5.md` | Chatbot rules and break-it attempts; evaluation report | 5 |

## Credits

- Fake data generated with [Mockaroo](https://www.mockaroo.com/). Its
  [terms of use](https://www.mockaroo.com/help/terms_of_use) allow any use except building another
  data generator and don't require attribution; I credit it anyway.
- Department and program names are my college's real ones; all people, emails and other values are
  fictional.
