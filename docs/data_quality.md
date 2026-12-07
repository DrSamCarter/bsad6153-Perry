In my data first-generation students seem to have equality and be fairly distributed on the surface. It breaks down so they get a mentor at the same rate as everyone else: roughly 67% versus 66%. But if we dig into the data and look at another level deeper, then we see there are some important findings.

For first-generation students, with an N of 231, 67% have a mentor but only 5.8% have a mentor in their own department. If we look at non-first-generation students, with an N of 269, we see that 66% have a mentor but almost 13% have a mentor that's in the student's own department. First-gen students get a mentor from their own department: less than half of what non-first-gen students get. The assumption should be that first-gen students would get mentors in their own department more often because first-generation students would need more help individually. Since Mockaroo assigns mentors randomly, my next thought would be: Is that really bias? Since nobody designed the pattern an agent couldn't tell the difference and that it was an accident, which relates directly to the Amsterdam scenario, where the model learned from historical decisions without understanding them.

---

## Week 3 data-quality report

The data changes every sync (twice a day), so every number below has the date it was measured
and the ID of the query that produced it. The queries are in [db/quality_checks.sql](../db/quality_checks.sql).
To measure again:

```
python scripts/run_quality_checks.py          # all checks
python scripts/run_quality_checks.py E4 E6    # only some
```

All numbers below: **measured 2026-11-19 07:30 UTC**, after scheduled run 11.

### Row counts

Query **E1**, measured 2026-11-19 07:30 UTC.

| Table | Rows |
|---|---:|
| departments | 9 |
| programs | 46 |
| mentoring_focus_areas | 5 |
| faculty | 60 |
| students | 650 |
| faculty_focus_areas | 60 |
| faculty_subjects | 60 |
| mentor_assignments | 489 |
| sync_runs | 6 |

### Null rates and missing values

Every person field is `NOT NULL` in the schema, so the database refuses a blank value.
The missing data that matters is a student with no mentor (the source leaves `mentor_faculty_id` blank).

| What | Result | Query | Measured |
|---|---:|---|---|
| Students with a null department, program, term start, mentoring need, or raw record | 0.0% each (of 650) | E2a | 2026-11-19 07:30 UTC |
| Original-load students with no mentor | 128 of 500 (25.6%) | E2b | 2026-11-19 07:30 UTC |
| Winter 2026 students (added by sync) with no mentor | 33 of 150 (22.0%) | E2b | 2026-11-19 07:30 UTC |
| Faculty with no focus area / no subject / no raw record | 0 / 0 / 0 (of 60) | E2c | 2026-11-19 07:30 UTC |

### Duplicates

| What | Result | Query | Measured |
|---|---:|---|---|
| Duplicate `students.student_id` | 0 | E3a | 2026-11-19 07:30 UTC |
| Duplicate `students.email` (case-insensitive) | 0 | E3a | 2026-11-19 07:30 UTC |
| Duplicate `faculty.faculty_id` | 0 | E3a | 2026-11-19 07:30 UTC |
| Duplicate `faculty.email` (case-insensitive) | 0 | E3a | 2026-11-19 07:30 UTC |
| Same thing, different ID: students sharing a first and last name | 0 | E3b | 2026-11-19 07:30 UTC |
| Same thing, different ID: a student with the same name as a faculty member | 0 | E3c | 2026-11-19 07:30 UTC |

### Out-of-range and inconsistent values

| What | Result | Query | Measured |
|---|---:|---|---|
| Faculty with more mentees than their `max_mentees` | 56 of 60 (270 extra mentees; worst is 12 over) | E4a | 2026-11-19 07:30 UTC |
| Students paired with a faculty member who is not willing to mentor | 269 students, 32 faculty | E4b | 2026-11-19 07:30 UTC |
| `entry_term_start` that doesn't match `entry_term` | 0 | E4c | 2026-11-19 07:30 UTC |
| Students whose entry term hasn't started yet (Winter 2026 starts 2026-12-15) | 150 | E4d | 2026-11-19 07:30 UTC |
| Audit timestamps out of order or in the future (students, mentor_assignments) | 0 / 0 | E4e | 2026-11-19 07:30 UTC |
| Students whose `mentoring_need` differs from their original raw record | 164 of 650 (25.2%) | E4f | 2026-11-19 07:30 UTC |
| Undeclared (UND) students with a mentor | 44 of 59 (74.6%) | E4g | 2026-11-19 07:30 UTC |
| Sync runs not successful, unfinished, or with counts that don't add up | 0 | E4h | 2026-11-19 07:30 UTC |

Entry terms by start date (E4d, measured 2026-11-19 07:30 UTC):

| Entry term | Starts | Students |
|---|---|---:|
| Fall 2025 | 2025-08-20 | 155 |
| Spring 2026 | 2026-01-15 | 187 |
| Fall 2026 | 2026-08-20 | 158 |
| Winter 2026 | 2026-12-15 | 150 |

### Orphans

| Link (child → parent) | Orphans | How the design handles it | Query | Measured |
|---|---:|---|---|---|
| mentor_assignments → students | 0 | Foreign key; deleting a student deletes the assignment (`on delete cascade`) | E5a | 2026-11-19 07:30 UTC |
| mentor_assignments → faculty | 0 | Foreign key; a faculty member with mentees can't be deleted | E5a | 2026-11-19 07:30 UTC |
| faculty_focus_areas → faculty | 0 | Foreign key, `on delete cascade` | E5a | 2026-11-19 07:30 UTC |
| faculty_subjects → faculty | 0 | Foreign key, `on delete cascade` | E5a | 2026-11-19 07:30 UTC |
| students → programs (program must belong to the student's department) | 0 | Composite foreign key on (program, department) | E5a | 2026-11-19 07:30 UTC |
| Source mentor ID that matches no faculty member | 0 | No assignment row is created; sync.py logs a warning and counts it | E5b | 2026-11-19 07:30 UTC |
| Students who had a mentor at first load but have none now | 17 | Not an orphan: the change feed removed the mentor, and the assignment row was deleted | E5c | 2026-11-19 07:30 UTC |

### Decisions: cleaned, rejected, and left alone

1. There are valid reasons why a handful of students might have been assigned to mentors over their desired capacity. The main reason to have this in the report would be to know that it was a small number (even though here it's 56 of 60) and to be able to keep track of it (because these are all voluntary positions, and there's no time for having reduced credit hours). In the real world I would expect this to be small but it's large here because Mockaroo isn't actually using real data.
2. There is a need to know that there are mentors needed for the students and where they were assigned, so that possible additional mentors could be recruited. This also lets us know where the need is, so we can recruit specifically.
3. Just left it alone. This is a way to keep a reserve of what was there initially.
4. Also left alone because the date just didn't fall within the parameters of the design, but they are still going to be students eventually. This will change on December 15 by design.
5. There is some overriding of email addresses at the college in the IT department, so this is a real issue that might arise. Rejecting the duplicate record but logging a warning allows the administrator to go in and determine if it's a typo or something else.
6. Runs 1 through 5 were part of the development of my project so it's a normal thing that it starts with 6.

### Fairness check

Numbers for the fairness check (measured 2026-11-19 07:30 UTC):

Students and mentor coverage by department (E6a):

| Department | Students | % of all students | % with a mentor | % of mentored with an own-department mentor |
|---|---:|---:|---:|---:|
| UND | 59 | 9.1 | 74.6 | 0.0 |
| AH | 65 | 10.0 | 80.0 | 1.9 |
| MS | 66 | 10.2 | 78.8 | 17.3 |
| SS | 66 | 10.2 | 68.2 | 11.1 |
| COS | 69 | 10.6 | 78.3 | 9.3 |
| HPER | 71 | 10.9 | 69.0 | 20.4 |
| HUM | 72 | 11.1 | 75.0 | 1.9 |
| FAPA | 89 | 13.7 | 74.2 | 13.6 |
| TV | 93 | 14.3 | 78.5 | 15.1 |

Willing mentors per department (E6b):

| Department | Willing faculty | Students | Students per willing mentor |
|---|---:|---:|---:|
| UND | 0 | 59 | n/a |
| AH | 1 | 65 | 65.0 |
| HUM | 2 | 72 | 36.0 |
| COS | 2 | 69 | 34.5 |
| HPER | 3 | 71 | 23.7 |
| TV | 5 | 93 | 18.6 |
| SS | 4 | 66 | 16.5 |
| FAPA | 6 | 89 | 14.8 |
| MS | 5 | 66 | 13.2 |

First-generation students (E6c), compared with the Week 2 finding at the top of this file:

| Group | Students | % with a mentor | % of mentored with an own-department mentor |
|---|---:|---:|---:|
| First-generation | 307 | 72.6 | 9.9 |
| Not first-gen | 343 | 77.6 | 10.9 |

For example, in our testing, we found that in week 2, first-generation students got 5.8% matches to mentors in their own department versus 13%. By November 19, that had nearly closed the gap, so it was 9.9% versus 10.9%. Here that would not have been a result of a fix in the processing. This is just because this data is totally made up, and statistically, the numbers moved back toward average (regression to the mean). This could lead to an erroneous conclusion by the chatbot because it could conclude there was a fairness gap against first-generation students but in actuality that was just chance. 

