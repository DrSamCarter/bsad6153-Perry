# Data Dictionary (Week 1)

## Source

| | |
|---|---|
| **API** | Mockaroo (realistic fake data generator) |
| **Base URL** | `https://api.mockaroo.com/api` |
| **Endpoint used** | `POST /generate.json?count=N`, with the field definitions (schema) sent as the JSON body |
| **Documentation** | https://docs.mockaroo.com/ (field types) and https://www.mockaroo.com/docs (API) |
| **Terms of service** | https://www.mockaroo.com/help/terms_of_use (effective February 7, 2015) |
| **Authentication** | API key from a free Mockaroo account, sent as the `X-API-Key` header. The docs also allow a `key` query parameter; I chose the header so the key never appears in URLs, logs or my screencast. The key lives only in `.env` as `MOCKAROO_API_KEY`. |
| **Plan and limits** | Free plan: 200 API requests per day, up to 1,000 rows per request. A full run uses 6 requests. |
| **Output format** | JSON. Mockaroo also offers CSV and custom-delimited output; I use JSON because the assignment asks for raw JSON responses. |

**Why fake data:** this project tracks faculty-student mentor groups. Real student records are
protected by FERPA and the website becomes public in Week 4, so every person in this dataset is
generated. Departments and programs are my college's real ones; names, emails and all other
values are fake.

## What one record means

- **Faculty (`data/raw/faculty.json`):** one record is one (fake) faculty member at my college:
  their department and program, what kind of mentoring they're best at, whether they're willing to
  mentor, and how many mentees they can take.
- **Student (`data/raw/students_batch_NNN.json`):** one record is one (fake) student in the mentoring
  program: their intended department and program, when they started, a few factors the committee
  considers (first-generation, athlete), what kind of mentoring they need, and their assigned
  faculty mentor, if they have one yet.

## Fields

### Faculty (60 records)

| Field | Type | Example | Meaning | Can be missing? |
|---|---|---|---|---|
| `faculty_id` | integer | `1` | Unique ID for the faculty member (1-60) | No |
| `first_name` | text | `Gerti` | First name (fake) | No |
| `last_name` | text | `Guiducci` | Last name (fake) | No |
| `email` | text | `gerti.guiducci@example.edu` | Built from the name on a reserved fake domain | No |
| `department` | code | `MS` | Department code (see table below) | No |
| `subject_area` | text | `Biology` | Program within the department; always one of that department's programs | No |
| `mentoring_focus` | text | `Career Preparation` | The kind of mentoring this person is strongest at | No |
| `willing_to_mentor` | true/false | `true` | Whether they've agreed to mentor | No |
| `max_mentees` | integer | `6` | Most students they're willing to take (1-6) | No |
| `years_at_institution` | integer | `7` | Years at the college (1-30) | No |

### Students (500 records)

| Field | Type | Example | Meaning | Can be missing? |
|---|---|---|---|---|
| `student_id` | integer | `1` | Unique ID for the student (1-500) | No |
| `first_name` | text | `Vito` | First name (fake) | No |
| `last_name` | text | `McGing` | Last name (fake) | No |
| `email` | text | `vito.mcging@students.example.edu` | Built from the name on a fake student domain | No |
| `department` | code | `SS` | Intended department, or `UND` if undeclared | No |
| `subject_area` | text | `Secondary Education` | Intended program; `Undeclared` when department is `UND` | No |
| `entry_term` | text | `Fall 2026` | Term the student started. The first load used Fall 2025, Spring 2026 and Fall 2026; students added by the Week 3 sync start in `Winter 2026` (the holiday-break session, Dec 2026–Jan 2027) | No |
| `first_generation` | true/false | `false` | First in their family to attend college | No |
| `athlete` | true/false | `true` | On a college athletic team (about 50%, to be updated with a real count) | No |
| `mentoring_need` | text | `Life Skills` | The kind of mentoring the student most needs; same choices as faculty `mentoring_focus` | No |
| `preferred_meeting` | text | `Online` | In person, Online, or Either | No |
| `mentor_faculty_id` | integer | `45` | The `faculty_id` of the assigned mentor | **Yes:** about 30% of students have no mentor yet, and the field is then **left out of the record entirely** |

### Department codes

| Code | Department |
|---|---|
| AH | Allied Health |
| COS | Cosmetology |
| FAPA | Fine Arts & Performing Arts |
| HPER | Health, Physical Education, Recreation |
| HUM | Humanities |
| MS | Math & Sciences |
| SS | Social Sciences |
| TV | Technical & Vocational |
| UND | Undeclared (students only) |

Codes are used in the data because the full name "Health, Physical Education, Recreation"
contains commas, which break Mockaroo's lists and CSV files. The programs in each department are
listed in `ingest/schemas.py`. Note that "Health" and "Health Sciences" are programs in Math &
Sciences, not in Allied Health or HPER.

## Identifiers and relationships

- **Faculty** are identified by `faculty_id`, **students** by `student_id`. Both are unique within a run.
- **Student to faculty:** `students.mentor_faculty_id` refers to `faculty.faculty_id`. Many students
  can share one mentor; a student has at most one. Every mentor ID in the data points at a real
  faculty record (checked: 0 broken links in the full run).
- **Both to departments:** `department` holds a code from the table above. In Week 2 this becomes a
  small `departments` table that faculty and students both refer to.
- **Matching fields (not keys):** `mentoring_need` (student) uses the same values as
  `mentoring_focus` (faculty), and `subject_area` uses the same program names, so students can be
  matched to suitable mentors.

## Update behavior

- **New data:** Mockaroo stores nothing. Every request generates brand-new records, so there's no
  "what changed on the server" to ask about. New data appears whenever I request it.
- **Do old records change?** No. Once saved in `data/raw/`, a record never changes on its own. But
  rerunning the fetch generates a different set of people with the same IDs, so **an ID is only
  meaningful within one run**.
- **Detecting "what's new since last time" (Week 3):** I control the IDs, so new incoming students
  will be generated with IDs that continue after the highest `student_id` already in the database,
  and with the current `entry_term`. "New since last time" = IDs above the last loaded maximum.
- **How the Week 3 sync works:** each run asks Mockaroo for two things. (1) New students: 25
  records with IDs after the highest `student_id` in the database, all entering in `Winter 2026`.
  (2) A change feed: 40 records with existing `student_id`s and new values for the only two fields
  that can change, `mentoring_need` and `mentor_faculty_id`. About 10% of change records have no
  mentor, which means that student's mentor was removed. Other fields of existing students are
  never re-fetched, because Mockaroo would invent different names for the same IDs.

## Surprises

1. **Mockaroo silently ignored my rules.** The first test returned HTTP 200 with every subject wrong
   for its department (e.g. a Cosmetology faculty member teaching Allied Health), with no error.
2. **An undocumented requirement.** Dynamic rules only work when every rule lists *every* possible
   value, with weight `0` for the ones that don't apply. The docs' examples don't show this; I found
   it by testing. Leaving out the `values` list made every row contain an error message instead.
3. **Missing means absent, not empty.** When a student has no mentor, Mockaroo doesn't send
   `null`; the `mentor_faculty_id` key isn't in the record at all. My first checker crashed on it.
4. **IDs restart every request.** Mockaroo's Row Number starts at 1 on each request, so batch 2
   would have duplicated students 1-100. I switched to a Sequence that starts where the last batch ended.
5. **Mentor assignments break the rules.** Random assignment ignores capacity: in the full run 40 of
   60 faculty had more mentees than their `max_mentees`, and 32 faculty marked unwilling still had
   mentees. This is the kind of problem the system should catch.
6. **The docs disagree about the limit.** The pricing page says "200 requests/day," but the library
   docs describe exceeding a number of *records* per 24 hours. The docs also don't say which HTTP
   status the limit returns, so the script checks the error message as well as for 429.
7. **Realistic-looking emails used real domains** (house.gov, utexas.edu) by default, so I replaced
   them with a formula on `example.edu`.

## Data-use ethics check


- **What do the terms allow and forbid?** There is no warranty and no attribution is required. The generated data can be used for any purpose but can't be used to build another data generator.
- **Does this data describe real, identifiable people?** No, all data is generated, with the exception of the departments and subjects from the school website, which is public knowledge. This does not impact FERPA once this project goes public.
- **Worst realistic harm if it leaked or were misread?** There is no risk if something is leaked. I considered an issue arising from someone reading the dataset and thinking that the email addresses were real so we changed that to make it @example.edu for faculty, and @students.example.edu for students.
- **Who should be allowed to read or change these records?** Only I will be allowed to change these records. Anyone can technically see the data on my public website but no one but me will access this database. This is because it is using dummy data. 

---

## Lineage (Week 3)

How one student record travels from Mockaroo to the tables. Every step is in
[ingest/sync.py](../ingest/sync.py) unless noted.

```
GitHub Actions (cron "17 */12 * * *", or the Run workflow button)
  └─ python ingest/sync.py --trigger schedule|manual        connects as the owner (DATABASE_URL)
       1. sync_runs: insert a row 'failed' / "run did not finish", committed on its own
       2. watermark = highest student_id in students
       3. Mockaroo request A: 25 new students, IDs watermark+1 ..., entry_term "Winter 2026"
          Mockaroo request B: change feed of 40 existing student_ids (mentoring_need, mentor_faculty_id)
       4. both batches saved as-is to data/raw/sync/run_NNNN.json (Actions keeps it 30 days as an artifact)
       5. check_records (ingest/fetch.py): required fields present, values in the allowed lists;
          unusable change records are dropped and counted
       6. ONE transaction:
            new students ──► students         department → department_code, subject_area → program_name,
                                              entry_term → entry_term_start (load.term_start),
                                              whole record → raw (jsonb); on conflict do nothing
                         ──► mentor_assignments  mentor_faculty_id → faculty_pk (missing key = waiting)
            change feed  ──► students.mentoring_need   only if different; last_updated_at = now()
                         ──► mentor_assignments  upsert on student_pk if a different mentor;
                                                 delete the row if the mentor is missing
       7. sync_runs row updated: status, finished_at, fetched / inserted / updated, error_message
  └─ the job exits non-zero on failure, so GitHub shows a red ✗ and emails me
Readers: app_reader (scripts/status.py, evals/check_reference.py, the website) can only SELECT.
```

Not re-fetched: faculty, departments, programs and focus areas. They were loaded once by
`ingest/load.py` (Week 2) and stay fixed. Students' names, emails and other fields never change after
insert, because Mockaroo would invent a different person for the same ID.

Known gap: `students.raw` keeps the record as first inserted, so after a change-feed update
`raw->>'mentoring_need'` no longer matches the column (E4f in data_quality.md). The column is the truth.

## Freshness guarantee

- **Schedule:** every 12 hours (00:17 and 12:17 UTC). A run takes 8–21 seconds.
- **What actually happens:** GitHub starts scheduled runs late and sometimes skips them. Runs 8–33
  (Nov 17–30) came about every 12 hours (gaps 10–13 h, one of 21 h). Since Dec 1 only about one
  run a day has happened (gaps of 17.7, 32.8, 28.2 and 22.4 hours).
- **Guarantee: the data is never more than 36 hours old** when the schedule is healthy. 36 h covers
  the worst observed gap (32.8 h, Dec 1–2) plus a margin. If the newest successful run in sync_runs
  is older than that, something is wrong (failed runs, a disabled workflow, a paused database),
  and the website and chatbot must say the data is stale.
- **Worst case if it breaks:** unlimited until someone notices. A failed run emails me; a run that
  never starts sends nothing, which is why the freshness check reads sync_runs instead of trusting
  the schedule.

## Change log (what the scheduled runs taught me)

- **Nov 17:** GitHub starts "17 */12" runs about an hour late (13:23 and 01:29 UTC, not 12:17 and 00:17).
- **Nov 18, run 9:** updated 39, not 40, and a few later runs did the same (run 38 on Dec 5). A change
  record that repeats a student's current values isn't counted, because the sync only counts real
  changes (`apply_changes` in ingest/sync.py).

- **Since Dec 1:** GitHub skips about half of the scheduled runs, so the "twice a day" in data_quality.md
  is now closer to once a day. This is what set the 36-hour freshness guarantee. GitHub skipped runs December
  1st-4th and has recovered from December 5th.
- **The data keeps growing:** 25 Winter 2026 students per run, so 1,300 students on Dec 4 (800 in
  Winter 2026, which hasn't started yet). Counts in any doc are only true on their date.
- **Capacity got worse with every run:** 56 of 60 faculty were over max_mentees on Nov 19; on Dec 4
  all 60 are (golden question Q01). The random mentor assignments ignore capacity.
- **Mentors disappear:** about 10% of change records remove a mentor, so students move back to
  waiting. There is no history table, so the database can't say who someone's mentor used to be. This is something that I would like to address and probably would before I implemented this in real time.

## Ownership

If this were a college system:

| Role | Who | Gets alerted when |
|---|---|---|
| Pipeline owner (sync code, schedule, secrets) | IT / institutional research data team | Any failed run (GitHub email), or no successful run in 36 h |
| Data owner (what the fields mean, priority rules) | Mentor program committee chair (me today) | Data older than 36 h, or a quality check crosses a threshold (e.g. unwilling mentors with mentees) |
| Users | Committee members, advisors | Stale-data warning on the website |

Today all three are me: GitHub emails me when a run fails, and `python scripts/status.py` shows the
last successful run.
