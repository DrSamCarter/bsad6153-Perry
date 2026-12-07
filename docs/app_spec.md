# App spec (Milestone 4)

Written 2026-12-07, before any app code.

## Who it's for

1. **Me**, as chair of the faculty-student mentor-group committee. I use it to decide what
   information we should collect from faculty who want to mentor, and to see where the current
   assignments break the limits faculty gave us.
2. **My committee**, to see the same picture before our logistical discussions about matching mentors and mentees.
3. **The Vice President of Academic Affairs**, who would decide whether a real version is worth
   building.
4. **The general public.** A visitor should understand in a few seconds that this is a student
   demonstration project and that every person in it is fictional.

## The questions it must answer

| View | Question | Source |
|---|---|---|
| 1 | Which mentors have more students than they said they could take? | Golden question Q01 (from `db/queries.sql`) |
| 2 | Who would be a good available mentor for each student still waiting? | Golden question Q07 (from `db/queries.sql`) |

- **View 1** lists each over-capacity mentor with their department, `max_mentees`, current
  mentees and how far over they are, worst first, plus the total count.
- **View 2** lists waiting students with a suggested mentor who is willing, has an open spot, and
  focuses on the student's mentoring need, plus the reason (same program, same department, or focus
  area only). It says plainly that these are suggestions, not assignments, and shows when nobody
  qualified has room.
- **Interaction:** a department dropdown on View 2 ("All departments" or one department). The chosen
  value goes into the query as a parameter, never pasted into the SQL.

## How it connects

Only as the read-only role `app_reader`, through `APP_DATABASE_URL`. It never writes. Locally the
connection string comes from `.env`; on Render it comes from the service's environment settings.
The owner connection (`DATABASE_URL`) is never used by the app and never goes on Render.

## What it must never do

- Show a secret: a connection string, password or API key, on the page or in an error.
- Show a raw error or stack trace. Errors and empty results get a plain sentence instead.
- Write to the database.
- Let a visitor's input become part of the SQL text.
- Present the data as real. All people are fictional (generated with Mockaroo); department and
  program names are the college's real ones, which are public.
- Be listed in search engines: the page asks crawlers not to index or follow it
  (`noindex, nofollow`), and I check after deploying that the tag is really there.

## What "done" looks like

- **Fictional-data notice at the very top**, under the title, that nobody can miss.
- **Freshness banner** under it: when the data was last synced and how many hours ago, read from
  `sync_runs`. It turns into a warning when the data is older than my **36-hour** freshness
  guarantee from Milestone 3.
- **The two views above**, each with a sentence saying what it shows, and the department dropdown.
- **Friendly failures:** "no students are waiting in this department" instead of an empty table,
  and "the data is unavailable right now" instead of an error.
- **Caching** with `st.cache_data` and a time-to-live shorter than the 12-hour sync interval
  (the README explains the choice).
- **About section:** what the data is, where it comes from (Mockaroo, credited), how fresh it is,
  that it's a student project for BSAD 6153 at Newman University, and that the free Render site
  sleeps when idle and takes about a minute to wake.
- **Public over HTTPS** at a `.onrender.com` address, with the branch and deploy method in the README.
- **Sign-in stays in place** for the chatbot (Milestone 5) and agent (Milestone 6); signed-out
  visitors see only the data views.
