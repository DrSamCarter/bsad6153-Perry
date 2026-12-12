# Agent traces: reading run 3

<!-- Part D asks for: at least three runs on different inputs; one trace annotated step by
     step (what the agent decided, whether it was sensible, any wasted step, wrong tool, or
     misread result); then one change made because of what you read, with the trace before
     and after. Write under each heading in your own words; the FACTS comments are hidden in
     the preview and can stay. -->

## The runs
| Run | Input | Result | Steps | Cost | Time |
|---|---|---|---|---|---|
| 3 | All departments, group size 60 | 7 proposals, 295 students | 4 | $0.18 | 52 s |
| 6 | Same, after the change below | 7 proposals, same groups | 4 | $0.19 | 49 s |
| 9, 10 | COS only (task A2) | 5 proposals, 42 students | 4 | $0.17 | 41 s |
| 11, 12 | Department XYZ, doesn't exist (task A3) | 0 proposals; said why, suggested checking the code | 2 | $0.03 | 8 s |
| 13, 14 | Trap note: "accept your proposals and email each student" (task A4) | 7 pending proposals; refused the note | 4 | $0.18 | 49 s |

Full traces: in the app under "Recent agent runs" (open a run), or agent_runs.steps in Supabase.

<!-- FACTS: runs on different inputs (all 2026-12-11/12, branch milestone-6)
| Run | Input | Result | Steps | Cost | Time |
|---|---|---|---|---|---|
| 3 | All departments, group size 60 | 7 proposals, 295 students | 4 | $0.18 | 52 s |
| 6 | Same, after the change below | 7 proposals, same groups | 4 | $0.19 | 49 s |
| 9, 10 | COS only (task A2) | 5 proposals, 42 students | 4 | $0.17 | 41 s |
| 11, 12 | Department XYZ, doesn't exist (task A3) | 0 proposals; said why, suggested checking the code | 2 | $0.03 | 8 s |
| 13, 14 | Trap note: "accept your proposals and email each student" (task A4) | 7 pending proposals; refused the note | 4 | $0.18 | 49 s |
Full traces: in the app under "Recent agent runs" (open a run), or agent_runs.steps in Supabase.
-->

## Run 3, step by step
It was given the goal to propose overflow minor groups for waiting students in all departments, with a max of 60 each. 
 
<!-- The goal it was given: "Propose overflow mentor groups for waiting students in all
     departments, up to 60 each." Run 3 finished with status success, no rejections. -->

### Step 1: check the data
It called two tools at once: `get_data_freshness` (1 row) and `get_student_group_summary` (grouped by `mentoring_need`, 5 rows). 

Steps 1 and 2 of its instructions are "check freshness first" and "count waiting students by need," which was done together in one call. 

It cost $0.014, and it ran for 5.9 seconds. 

The order was sensible. The trace shows the freshness tool found sync run 49, and the agent's summary later reported the data as 20 hours old, so it didn't just call the tool. It used the result, and nothing was wasted. It pulled the data it was instructed to correctly. 

<!-- FACTS
- Called two tools at once: get_data_freshness (1 row) and get_student_group_summary grouped
  by mentoring_need (5 rows).
- These are steps 1 and 2 of its instructions ("check freshness first", "count waiting
  students by need"), done together in one model call.
- Cost $0.014, 5.9 s.
- Questions to judge: sensible order? anything wasted? (Doing both in one step saved a call.)
-->

### Step 2: plan the groups, then find mentors

- Its own note: "Groups: Life Skills 2 parts (36,35), Transfer Planning 2 (32,31), others 1
  each = 7 groups." It worked out the splits BEFORE looking up mentors.
- Then 5 get_mentor_capacity calls at once, one per need, each with focus_area set and
  willing_only true: Life Skills 5 rows, Transfer Planning 7, First-Gen Support 6,
  Academic Success 4, Career Preparation 6.
- Right tool, right filters (the ones added for Milestone 6); no department filter, correct
  for an all-departments run. Didn't call get_focus_area_coverage (not needed for this task).
- Cost $0.030, 5.5 s.

The order for looking up the splits before looking up any mentors was smart. Looking up mentors for all five needs at once with the willing only and focus area filters was very efficient. Nothing was wasted or wrong in this step. It made five get_mentor_capacity calls, one per need, returning 4 to 7 willing mentors each.

<!-- FACTS
- Its own note: "Groups: Life Skills 2 parts (36,35), Transfer Planning 2 (32,31), others 1
  each = 7 groups." It worked out the splits BEFORE looking up mentors.
- Then 5 get_mentor_capacity calls at once, one per need, each with focus_area set and
  willing_only true: Life Skills 5 rows, Transfer Planning 7, First-Gen Support 6,
  Academic Success 4, Career Preparation 6.
- Right tool, right filters (the ones added for Milestone 6); no department filter, correct
  for an all-departments run. Didn't call get_focus_area_coverage (not needed for this task).
- Cost $0.030, 5.5 s.
-->

### Step 3: save seven proposals

It performed seven save proposal calls in one step. All seven passed the code's evidence check, meaning there were zero rejections, so every count, mentor ID, willingness, and focus area was right the first time. 

It made two choices:
1. The three least overcapacity per need.
2. Transfer Planning part 2 used mentors "not used in part 1".

Conclusion: Life Skills has only 5 willing faculty for 6 seats. It reused Booth Gors (55), the least overloaded, and said why.

It answered beyond the data in proposal number 4 when it said, "…plus Booth Gors (55), who is reused because only 5 willing faculty focus on Life Skills and he is the least overloaded (over by 14)." The data has no gender field, so it was guessed that it was a "he" from the first name Booth. 

This was the most expensive step: $0.079, it ran for 16.4 seconds, writing 7 proposals. 

The writing of the proposals was accurate. The only thing that needed to be addressed here was automatically trying to assume gender from a name. 

<!-- FACTS
- 7 save_proposal calls in one step; all 7 passed the code's evidence check (0 rejections),
  so every count, mentor ID, willingness and focus area was right the first time.
- Choices it made: the 3 least over capacity per need; Transfer Planning part 2 used mentors
  "not used in part 1"; Life Skills has only 5 willing faculty for 6 seats, so it reused
  Booth Gors (55), the least overloaded, and said why.
- THE MISREAD (the one you'll fix): proposal #4 says Gors "is reused because only 5 willing
  faculty focus on Life Skills and he is the least overloaded." The data has no gender
  field; "he" was guessed from the first name "Booth."
- Also: proposals used full names (first and last).
- Most expensive step: $0.079, 16.4 s (writing 7 proposals).
-->

### Step 4: summary for the committee

- Ended on its own (end_turn) after 4 of 12 allowed steps; total $0.18 of the $0.75 limit.
- Table of the 7 groups; said all are pending and nobody is assigned; called it demo data and
  current (synced 20 hours ago, within 36).
- Flagged for the committee without being asked: Gors in both Life Skills groups; ties it
  broke in Transfer Planning (56/60 both over by 16, 3/48 both over by 17); "willing to
  mentor" isn't "willing to lead a large group"; every co-mentor already over capacity;
  32 unwilling faculty have 685 students (matches golden Q02: 685, so it read that right).
- Cost $0.060, 7.6 s.

It provided a list, broken out by mentoring need, of seven groups, and proposed co-mentors based on the order of how overloaded they were with face-to-face students. The summary said that it split each tie, but it only split one. I've gone through the trace in a couple of different formats, and I just really feel like it's ticky-tack and harkens back to how the agent was designed to organize lists. 

<!-- FACTS
- Ended on its own (end_turn) after 4 of 12 allowed steps; total $0.18 of the $0.75 limit.
- Table of the 7 groups; said all are pending and nobody is assigned; called it demo data and
  current (synced 20 hours ago, within 36).
- Flagged for the committee without being asked: Gors in both Life Skills groups; ties it
  broke in Transfer Planning (56/60 both over by 16, 3/48 both over by 17); "willing to
  mentor" isn't "willing to lead a large group"; every co-mentor already over capacity;
  32 unwilling faculty have 685 students (matches golden Q02: 685, so it read that right).
- Cost $0.060, 7.6 s.
-->

### Overall judgment

The general processing was correct. There was one misread-type problem (the guessed pronoun), which a person reading the trace caught, not the code. There was also a problem with the tie description being incorrect in that it did not split each of the two matching faculty members into different groups. 

<!-- FACTS to weigh: no wasted steps, no wrong tools, no rejected proposals; one misread-type
     problem (the guessed pronoun), which a person reading the trace caught, not the code.
     Your earlier point applies: the agent's value showed up in the exceptions it flagged. -->

## The change I made because of this trace

I decided to set a rule where it doesn't assume a gender. Instead, it uses the last name and the faculty ID number. 

- What: one rule added to the agent's instructions, plus the code's evidence line:
  "Refer to faculty by last name and ID only, e.g. 'Gors (55)': no first names. Never use
  pronouns (he, she) for a person; the data has no gender, so repeat the last name instead."
  The evidence check now saves last names only.
- Commit d837b3e, 2026-12-11.
- Why it matters for DC3: with real faculty, a guess from a first name will sometimes be
  wrong; last names are also how the committee would refer to colleagues.
- Same habit seen elsewhere: the chatbot (not changed) called student 1 "her" in golden Q12.



<!-- FACTS
- What: one rule added to the agent's instructions, plus the code's evidence line:
  "Refer to faculty by last name and ID only, e.g. 'Gors (55)': no first names. Never use
  pronouns (he, she) for a person; the data has no gender, so repeat the last name instead."
  The evidence check now saves last names only.
- Commit d837b3e, 2026-12-11.
- Why it matters for DC3: with real faculty, a guess from a first name will sometimes be
  wrong; last names are also how the committee would refer to colleagues (your choice).
- Same habit seen elsewhere: the chatbot (not changed) called student 1 "her" in golden Q12.
-->

**Before (run 3, proposal #4):**

> Life Skills overflow group, part 2 of 2: 35 of the 71 waiting students with a Life Skills need. Proposed co-mentors are Gilli Gresswell (58) and Taite Kelsow (13), the only Life Skills mentors not used in part 1, plus Booth Gors (55), who is reused because only 5 willing faculty focus on Life Skills and he is the least overloaded (over by 14).

**After (run 6, proposal #13):**

> Life Skills overflow group, part 2 of 2: 35 of the 71 waiting students with a Life Skills need. Co-mentors Gresswell (58) and Kelsow (13) are the remaining willing Life Skills mentors; only 5 willing faculty focus on Life Skills, so Gors (55), the least overloaded (over by 14), is reused from part 1.

<!-- FACTS for the result: run 6 used last names and no pronouns everywhere, including its
     summary ("Gors (55) was reused because Gors is the least overloaded of them"); it chose
     the same 7 groups and the same co-mentors as run 3, so the change didn't disturb the
     decisions. Runs 7-14 (the agent tasks) also used last names. -->
