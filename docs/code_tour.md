# Code tour (Milestone 4)

Written by Claude (the AI that wrote the app) on 2026-12-07. **Every claim below is to be checked
against the code by me**: open the file, go to the line, and mark the claim ✔ (correct) or ✘
(wrong). Correct any ✘ in the "My check" column.

Line numbers are for the files as committed with this tour.

## `app/streamlit_app.py`: the page

What it does: builds the whole website from top to bottom: the fictional-data notice, the freshness
banner, View 1 (over-capacity mentors), View 2 (suggested mentors with a department dropdown), the
sign-in placeholder for the chatbot, and the About section. It asks search engines not to index the
page.

| # | Claim | Line(s) | My check |
|---|---|---|---|
| 1 | **Secrets are read** from `.env` (locally) or Render's environment settings by `load_dotenv()`. | 25 | ✘ Line 25 only loads .env on my computer. On Render, the secrets come straight from Render's environment settings; the app actually reads them at lines 64 and 72 (os.environ). |
| 2 | **Database connection secret:** `APP_DATABASE_URL` (the read-only `app_reader` role) is the only database connection string the app reads. It never reads `DATABASE_URL`. | 64, 72 |✔ |
| 3 | **Password secret:** `APP_PASSWORD` is read for the sign-in and compared with `hmac.compare_digest`. | 236, 244 |✔ |
| 4 | **The database connection is opened** in exactly one place, `run_query`, with a 10-second timeout, and closed automatically by the `with` block. | 64 |✔ |
| 5 | **Every query runs** through that one line, `conn.execute(sql, params or {})`, so there is no other path to the database. | 65 |✔ |
| 6 | **Caching:** `run_query` is cached for 3,600 seconds (1 hour), set in `CACHE_SECONDS`. | 33, 61 |✔ |
| 7 | The **freshness banner** runs `LATEST_SUCCESSFUL_SYNC` with the status passed as a parameter. | 97 |✔ |
| 8 | It turns into a red warning when the data is older than `FRESHNESS_HOURS` (36 unless the environment sets another value). | 28, 108–110 |✔ |
| 9 | **View 1** runs `OVER_CAPACITY_MENTORS` and `FACULTY_COUNT`. | 122–123 |✔ |
| 10 | **View 2** runs `DEPARTMENTS` for the dropdown, then `SUGGESTED_MENTORS` with the chosen department passed as a parameter (`{"department": department}`), never pasted into the SQL. | 161, 172 |✔ |
| 11 | **Errors are handled** in `fetch`: a missing connection string or any database error (`psycopg.Error`) becomes `DataUnavailable`, and the original error text is dropped (`from None`), so it can't reach the page. | 70–77 |✔ |
| 12 | Each section catches `DataUnavailable` and shows a plain sentence instead. | 98, 124, 162, 173 |✔ |
| 13 | **Empty results** show a plain message: never synced (freshness), no mentor over capacity (View 1), no students waiting (View 2). | 102, 128, 176 |✔ |
| 14 | The **noindex tag** is added to the page's `<head>` by a small script. | 39–52 |✔ |

**A gap I know about:** only database errors are caught. If the app itself had a programming bug,
Streamlit would by default show the visitor an error with a code trace. Setting
`showErrorDetails = false` in `.streamlit/config.toml` would hide those too.

## `app/queries.py`: the SQL

What it does: holds every query the website runs, as fixed text. Nothing in this file connects to the
database; `streamlit_app.py` runs these.

| # | Claim | Line(s) | My check |
|---|---|---|---|
| 15 | **No connection, no secrets, no error handling** in this file: it's only SQL text. | whole file |✔ |
| 16 | Visitor input goes in only as a **named parameter**, `%(department)s`, which psycopg sends separately from the SQL. | 108 |✔ |
| 17 | `OVER_CAPACITY_MENTORS` is Q1 from `db/queries.sql` plus the mentor's department. | 22–35 |✔ |
| 18 | `SUGGESTED_MENTORS` is Q7 from `db/queries.sql` with two additions: the department filter and the "best match if capacity is ignored" columns. | 50–109 |✔ |
| 19 | When "All departments" is chosen, the parameter is `null`, and `%(department)s::text is null` makes the filter let every student through. | 108 |✔ |
