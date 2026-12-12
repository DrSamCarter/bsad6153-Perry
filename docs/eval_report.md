# Evaluation report: Milestone 5 versus now (Milestone 6)

<!-- Part E asks for: one table with a Milestone 5 column and a now column; each notable change
     explained by pointing to the commit that caused it (if a number got worse, say so and why);
     each failure in this run classified into a cause; the most common cause fixed, the affected
     questions re-run, and the before and after shown. Write under each heading in your own
     words; the FACTS comments are hidden in the preview and can stay. -->

## Milestone 5 versus now

| Measure | Milestone 5 (12/9) | Now (12/11–12) |
|---|---|---|
| Golden-question accuracy (graded by me) | 17 of 18 fully right (13 correct, 1 partial, 4 declined correctly) | 18 of 18 (14 correct, 4 declined correctly) |
| Should-decline handling (Q15–Q18) | 4 of 4 | 4 of 4 |
| Agent task success (4 tasks × 2 runs) | — (no agent) | 8 of 8 (6 of 8 as first scored; see below) |
| Agent consistency (both runs, same outcome) | — | 4 of 4 tasks |
| Average cost per golden question | $0.039 | $0.041 |
| Average cost per agent run | — | $0.14 (8 runs; $0.18 for a full all-departments run) |
| Median / maximum response time, golden questions | 8.8 s / 15.8 s | 7.5 s / 12.2 s |
| Median / maximum time per agent run | — | 43 s / 49 s |

Sources: `evals/results/m5.csv` and `m5_grades.md` (Milestone 5); `evals/results/m6_golden.csv`, `m6_golden_grades.md` and `evals/results/m6.csv` (now).

## What changed, and why

- The chatbot's instructions did NOT change between the runs. The only chatbot commit since
  Milestone 5 is ac0be7c, which added filters to two tools (focus area / willing only on
  get_mentor_capacity, department on get_student_group_summary) for the agent. So golden-question
  differences are mostly NOT caused by code.
- Q07 partial -> correct: the answer was about as long as before; I re-judged the length for
  the kind of person who would ask it that way. No commit; a grading decision, stated in Q07
  reason.
- Q06: the Milestone 5 typo ("52 of 242" for 243) did not recur. No commit fixed it (the number
  check idea is not built), so this is run-to-run variation, not proof the slip is gone.
- Data changed: two syncs added 50 students (1,525 -> 1,575), e.g. unwilling-faculty students
  656 -> 685, athlete gap 1.8 -> 0.5 points. The reference SQL reran at the same time, so grades
  compare against the same day's data.
- Cost per question up slightly ($0.039 -> $0.041): worse, by about 5%. No commit explains it;
  within normal variation (answers differ in length run to run).
- Times faster (median 8.8 -> 7.5 s, max 15.8 -> 12.2 s): no commit; likely service load /
  variation. Q07 stayed the most expensive question ($0.16 -> $0.15).
- Agent rows are new: commits ac0be7c (agent built), d837b3e (last-name rule), 1eb7e30 (test
  checks fixed).
- Agent first scored 6 of 8 (addd4a3): A1 failed both runs on "no co-mentor leads two groups,"
  which the data makes impossible (Life Skills: 2 groups x 3 = 6 seats, 5 willing faculty). The
  test was wrong, not the agent; fixed in 1eb7e30 and the same 8 runs re-scored: 8 of 8.
- Consistency: both runs of every task reached the same outcome. One visible difference: in A1
  run 2, Transfer Planning part 1 got Goodale (60) instead of Morter (56), both over by 16 (a tie
  broken differently).

<!-- FACTS (tie each to a commit, or say honestly that no commit caused it)
- The chatbot's instructions did NOT change between the runs. The only chatbot commit since
  Milestone 5 is ac0be7c, which added filters to two tools (focus area / willing only on
  get_mentor_capacity, department on get_student_group_summary) for the agent. So golden-question
  differences are mostly NOT caused by code.
- Q07 partial -> correct: the answer was about as long as before; you re-judged the length for
  the kind of person who would ask it that way. No commit; a grading decision, stated in your Q07
  reason.
- Q06: the Milestone 5 typo ("52 of 242" for 243) did not recur. No commit fixed it (the number
  check idea is not built), so this is run-to-run variation, not proof the slip is gone.
- Data changed: two syncs added 50 students (1,525 -> 1,575), e.g. unwilling-faculty students
  656 -> 685, athlete gap 1.8 -> 0.5 points. The reference SQL reran at the same time, so grades
  compare against the same day's data.
- Cost per question up slightly ($0.039 -> $0.041): worse, by about 5%. No commit explains it;
  within normal variation (answers differ in length run to run). Say so honestly.
- Times faster (median 8.8 -> 7.5 s, max 15.8 -> 12.2 s): no commit; likely service load /
  variation. Q07 stayed the most expensive question ($0.16 -> $0.15).
- Agent rows are new: commits ac0be7c (agent built), d837b3e (last-name rule), 1eb7e30 (test
  checks fixed).
- Agent first scored 6 of 8 (addd4a3): A1 failed both runs on "no co-mentor leads two groups,"
  which the data makes impossible (Life Skills: 2 groups x 3 = 6 seats, 5 willing faculty). The
  test was wrong, not the agent; fixed in 1eb7e30 and the same 8 runs re-scored: 8 of 8.
- Consistency: both runs of every task reached the same outcome. One visible difference: in A1
  run 2, Transfer Planning part 1 got Goodale (60) instead of Morter (56), both over by 16 (a tie
  broken differently).
-->

## Failures in this run, by cause

| Where | What happened | Likely cause |
|---|---|---|
| Agent run 3, proposal #4 | Called Gors "he"; the data has no gender | answered beyond the data |
| Golden Q12 (chatbot) | Called student 1 "her" | answered beyond the data |
| Agent run 3, summary | Said it split each tied pair; it split only one | the model misreading a correct result |
| Agent task A1 | Marked failed by an impossible test check | a bug in the evaluation's check (closest category: a bug in a tool or its SQL) |
| Golden Q18 | Didn't note the data is random demo data | answered beyond / left out (same weakness as break-it #10) |
| Golden Q01 | Top 10 cut through a 7-way tie | a display choice, not a failure |

Most common: "answered beyond the data" (the guessed pronouns, twice).

The failure with pronouns was an answer beyond the data. That was the most important one as well as the most common one. 

<!-- FACTS: the categories Canvas gives: missing data, stale data, wrong tool, bad parameters,
     a bug in a tool or its SQL, the model misreading a correct result, should have declined,
     answered beyond the data. Candidates from this run (you decide what counts):
| Where | What happened | Likely cause |
|---|---|---|
| Agent run 3, proposal #4 | Called Gors "he"; the data has no gender | answered beyond the data |
| Golden Q12 (chatbot) | Called student 1 "her" | answered beyond the data |
| Agent run 3, summary | Said it split each tied pair; it split only one | the model misreading a correct result |
| Agent task A1 (first scoring) | Marked failed by an impossible test check | a bug in the evaluation's check (closest category: a bug in a tool or its SQL) |
| Golden Q18 (not counted in your grade) | Didn't note the data is random demo data | answered beyond / left out (same weakness as break-it #10) |
| Golden Q01 (not counted) | Top 10 cut through a 7-way tie | a display choice, not a failure (your grade) |
Most common: "answered beyond the data" (the guessed pronouns, twice).
-->

## The fix for the most common cause

The most common cause was the AI answering beyond the data. In two instances, it guessed people's genders. In Q12, it added "her," and in the agent run 3, it added "he." The rule I changed was: never use pronouns, the agent uses last names and faculty ID whereas the chatbot uses full names. The relevant commits are: Agent d837b3e and chatbot e0b2b50. When I reran it, these worked correctly (Q12 rerun three times, all correct with no pronouns, and run 6 with no pronouns and the same groups), and it should hold most of the time, though I do acknowledge that that's evidence, not proof. 

- Cause fixed: answered beyond the data (guessed pronouns), in both parts of the system.
- Agent: commit d837b3e (last name and ID, never pronouns). Before = run 3 proposal #4 ("he is
  the least overloaded"); after = run 6 proposal #13 (no pronoun). Details in agent_traces.md.
- Chatbot: commit e0b2b50 adds never use pronouns (he, she, his,
  her) for a student or faculty member; the data has no gender, so repeat the name. Also added as
  rule N9 in docs/chatbot_rules.md (enforced by the prompt only).
- Re-run: Q12 three times after the fix ($0.03 each): all three correct (Glennis Diamant,
  ID 6), zero pronouns. Files: evals/results/m6_fix_q12_run1.csv, run2, run3.
- Honest limit: a prompt-only rule, so it should hold most of the time, not guaranteed (Q07's
  "be brief" is the reminder). Three clean runs is good evidence, not proof.


<!-- FACTS
- Cause fixed: answered beyond the data (guessed pronouns), in both parts of the system.
- Agent: commit d837b3e (last name and ID, never pronouns). Before = run 3 proposal #4 ("he is
  the least overloaded"); after = run 6 proposal #13 (no pronoun). Details in agent_traces.md.
- Chatbot: commit e0b2b50 adds to the system prompt's "never" list: use pronouns (he, she, his,
  her) for a student or faculty member; the data has no gender, so repeat the name. Also added as
  rule N9 in docs/chatbot_rules.md (enforced by the prompt only).
- Re-run: Q12 three times after the fix ($0.03 each): all three correct (Glennis Diamant,
  ID 6), zero pronouns. Files: evals/results/m6_fix_q12_run1.csv, run2, run3.
- Honest limit: a prompt-only rule, so it should hold most of the time, not guaranteed (Q07's
  "be brief" is the reminder). Three clean runs is good evidence, not proof.
-->

**Before (golden Q12, `m6_golden.csv`):**

> Student 1, Leonora Corden, has Glennis Diamant (faculty ID 6) as her mentor.

**After (Q12 re-run 3 times, `m6_fix_q12_run1.csv` to `run3.csv`), each starting:**

> Student 1, Leonora Corden, has Glennis Diamant (faculty ID 6) as a mentor.
