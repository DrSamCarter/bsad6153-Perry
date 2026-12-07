# Sync tests (Week 3)

Evidence that the sync runs on a schedule, logs every run, and is safe to run twice.
All numbers come from the `sync_runs` table (read as `app_reader`). Times are UTC.

## 1. Scheduled runs

The workflow `.github/workflows/sync.yml` runs twice a day. The first four scheduled runs, spanning
more than 48 hours from the first manual run:

| run | started (UTC) | trigger | status | fetched | inserted | updated |
|---|---|---|---|---|---|---|
| 8 | 2026-11-17 13:23 | schedule | success | 65 | 25 | 40 |
| 9 | 2026-11-18 01:29 | schedule | success | 65 | 25 | 39 |
| 10 | 2026-11-18 13:28 | schedule | success | 65 | 25 | 40 |
| 11 | 2026-11-19 01:26 | schedule | success | 65 | 25 | 40 |

As of 2026-12-07, all 35 scheduled runs in `sync_runs` have succeeded (runs 8&ndash;42).
Run 9 updated 39, not 40: one change-feed row already had the values it was sending, so there was
nothing to update.

## 2. Predict, then check

Each prediction was written in a text file before the run and not edited afterward.

| test | run | predicted (fetched / inserted / updated / status) | actual | match? |
|---|---|---|---|---|
| My Run 1: first manual sync | 6 | 35 / 30 / 10 / success | 65 / 25 / 40 / success | status only |
| My Run 2: first GitHub Actions run | 7 | 65 / 25 / 40 / success | 65 / 25 / 40 / success | yes |
| My Run 3: manual sync | 43 | 65 / 25 / 40 / success | 65 / 25 / 40 / success | yes |
| My Run 4: replay of run 43's file | 44 | 65 / 25 / 65 / failed | 65 / 0 / 0 / success | fetched only |

### What I got wrong, and why

In run one I predicted wrong on every row except for the status row. I was mixing up what actually happens in the process of pulling the data from Mockaroo. For run 4 I guessed it would make duplicates but what I didn't expect was that it would simply just not list them when it found they were already there. I thought that would cause it to fail but it just didn't overwrite them so it didn't actually fail. It actually worked the way it was supposed to.

## 3. Replay test: running the same data twice

Command, right after run 43:

```
python ingest/sync.py --replay data/raw/sync/run_0043.json
```

The replay reads the saved file instead of calling Mockaroo, then merges it exactly as a normal run
would. Result (run 44): fetched 65, inserted 0, updated 0, success. The sync's log line showed
0 needs changed, 0 mentors added, switched or removed.

### How the upsert makes this safe

When a new student is already listed in the table, it is ignored. It doesn't actually create any kind of sync issue so it's almost a built-in failsafe into the programming. I would contend that running a sync twice is probably a risk not worth taking in real life, I would be concerned about new data being replaced with older data. I do agree that for a class exercise it is fine to do. The same is true for the changes themselves. When it was brought in and identified as the same as the previous changes, it was not updated.

## 4. Golden questions before and after new syncs

`python evals/check_reference.py --compare`, with the baseline taken 2026-12-04 23:12 and the
re-run on 2026-12-07 17:17, after 5 more scheduled syncs (runs 38&ndash;42):

- 14 of 14 reference queries ran on both dates; Q15&ndash;Q18 are should-decline questions with no SQL.
- 12 answers changed and 2 stayed the same (Q08, Q12). Q07 (waiting students with a suggested
  mentor) grew from 257 to 276 rows.

Most of the answers changed between the December 4th and December 7th runs because students and existing students' mentors and needs were changing and they were being added to the files for each time data was pulled from Mockaroo. 
