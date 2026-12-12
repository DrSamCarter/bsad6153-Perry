# Agent design: overflow mentor groups

<!-- Skeleton. Write each section in your own words under its heading. The FACTS comments
     are hidden in the preview; they can stay. One page, not counting the proof output. -->

## The task in one sentence
Because all of the mentors, and even the ones who aren't willing, are already over capacity, the agent will propose overflow groups instead of one-on-one matches and the committee member decides. 

## How the groups work
Break the groups down: one group is one mentoring need, up to 60 students, which is sized for the theater on campus, led by three willing co-mentors whose focus area matches the need, if possible. 

The basic layout would be: students meet the group once a semester in the theater, and they have the ability to reach any of the co-mentors during the co-mentors' office hours. This is designed to supplement one-on-one mentoring. It doesn't replace it because there's no way we could expect mentors to take on this many mentees. 

Also, ideally, these groups would have very equal numbers of students. Today, life skills would be 71 (groups of 36 and 35), and transfer planning would be 63 (groups of 32 and 31). There would be 7 groups in all, 295 students. 

<!-- FACTS
- Your idea (break-it night): every willing mentor is already over capacity, so propose
  OVERFLOW GROUPS of waiting students instead of one-on-one matches.
- One group = one mentoring need, up to 60 students (sized for the theater), led by
  3 willing co-mentors whose focus area matches the need.
- Students meet the group once a semester in the theater; reach a co-mentor in office hours.
- Supplements one-on-one mentoring; doesn't replace it.
- Needs with more than 60 waiting are split into nearly equal parts
  (today: Life Skills 71 -> 36 + 35, Transfer Planning 63 -> 32 + 31; 7 groups in all, 295 students).
-->

## Trigger
There is a Run Agent button in the Agent section of the website, and that is behind the site's password sign-in. The form lets the user choose:
- "One Department or All Departments".
- Maximum group size: the default is 60.
- An optional note.

It can run from the command line: `python app/agent.py`, but that's used for testing and evals. 

<!-- FACTS
- "Run agent" button in the Agent section of the site, behind the site's password sign-in.
- Form choices: department (or all), maximum group size (default 60), optional note.
- Can also run from the command line: python app/agent.py (used for testing and evals).
-->

## Output
It will output one proposal per group, with each one showing:
- the need and the part, for example, Life Skills, part 1 of 2
- the student count
- the three co-mentors by last name and ID, and why they were chosen

A person accepts or rejects each one in the app. Accepting actually assigns nobody. It means the committee will ask these three. And the run ends with a summary for the committee, including things to check. For example, the data says "willing to mentor" but not "willing to lead a large group," so the committee member would have to ask. 
<!-- FACTS
- One proposal per group, saved in agent_proposals as 'pending'.
- Each shows: the need and part ("Life Skills, part 1 of 2"), student count, the 3 co-mentors
  by last name and ID, why they were chosen (willing, matching focus, least over capacity).
- Evidence saved with it (jsonb): the student IDs (built by the code, not the model), the
  co-mentor IDs, the sync run the data came from, and the tool calls behind it.
- A person accepts or rejects each one in the app, with an optional note. Accepting assigns
  nobody: it means "the committee will ask these three."
- The run ends with a summary for the committee, incl. things to check (e.g. the data says
  "willing to mentor," not "willing to lead a large group").
-->

## Stop conditions
The agent is limited to:
- 12 steps per run,
- a maximum of $0.75 per run,
- 180 seconds per run,
- 8 saved proposals per run

These are basically limitations where it has to stop. The proposal limit doesn't stop the run; it refuses any extra proposals. When the agent hits one of the first three, it has to return "stopped" in the trace and the committee member is shown the reason that it stopped. The code checks (the AI does not get a vote) the clock and the running cost and ends the loop if a limit is reached. 

<!-- FACTS (all enforced in app/agent.py, whatever the model wants)
- 12 steps (model calls) per run
- $0.75 per run (checked before each step)
- 180 seconds per run (checked before each step)
- 8 saved proposals per run
- Real runs so far: 4 steps, about $0.18-0.19, about 50 seconds (runs 3 and 6).
- When a limit stops a run, the status is 'stopped' and the reason goes in the trace.
-->

## What the code checks before saving a proposal
A proposal is rejected, and logged in the trace if: 
- A co-mentor faculty ID doesn't exist,
- A co-mentor said they don't want to mentor,
- A co-mentor doesn't focus on the group's need,
- No students with that need are waiting in the run's scope,
- Student_count doesn't match the code's own count for that part,
- The part is bigger than the maximum group size,
- More than three co-mentors or the same one twice,
- Or the same run already has eight proposals

The student list itself is from the code's SQL, so the model can't invent student IDs. The AI is told a reason for rejection, so it can fix the proposal and try again, but it can't talk its way past the check. 

<!-- FACTS (check_and_save_proposal in app/agent.py). A proposal is rejected and the rejection
     logged in the trace if:
- a co-mentor faculty ID doesn't exist
- a co-mentor said they don't want to mentor
- a co-mentor doesn't focus on the group's need
- no students with that need are waiting in the run's scope
- student_count doesn't match the code's own count for that part
- the part is bigger than the maximum group size
- more than 3 co-mentors, or the same one twice; or the run already has 8 proposals
- The student list itself comes from the code's SQL, so the model can't invent student IDs.
-->

## Should this be an agent?
The most effective way to implement this design would be for the script to be the default. The current committee doesn't need more than the script's tables because it's made up of members who are able to read and interpret tables. The future committee members might not be able to draw conclusions from data shown in a table, and the agent could explain the results in plain language, or serve as a second opinion. This would be something that could be done on an as-needed basis because the school is small, which keeps costs and effort low. In my runs for the tests, the groups came out nearly the same every time, but the agent's value showed up in the exceptions it noticed, like Gors being reused because only 5 willing faculty focus on Life Skills.
 

<!-- FACTS to argue from (your call which way):
- FOR an agent: the steps depend on what it finds. How many groups depends on how many are
  waiting per need (split or not); which mentors depends on who is willing and has that focus;
  if fewer than 3 match, it must use who's there and say so; a reused co-mentor (Gors in both
  Life Skills groups) was a judgment it explained; it reads freshness first and warns if stale;
  a rejected proposal comes back with a reason and it fixes it.
- AGAINST / honest limits: the plan is fairly regular. A fixed script could count by need,
  split at 60, and pick the 3 least-overloaded willing mentors with one LLM call to write
  the text. Runs 3 and 6 chose the same 7 groups, so the "decisions" are close to a rule.
- Middle point: the code already does the parts that must be exact (student lists, counts,
  checks); the model does the parts that need judgment and explanation.
-->

## Proof: the agent can't approve its own work
It was run with python scripts/check_agent_roles.py on 12/11/2026; 7 of 7 behaved as expected. The 4 required denials are the delete, the status update, the insert as accepted, and app_reader changing content. The agent can't change the data, and it can't approve its own proposals, not by editing one and not by sneaking in one that's already accepted. Supabase's anon/authenticated roles were given no access to any table (roles.sql). 

<!-- 1-2 sentences of your own go here: what this proves and how (each statement runs in a
     transaction that is always rolled back, so nothing is kept). Facts: run with
     python scripts/check_agent_roles.py on 2026-12-11; 7 of 7 behaved as expected; the four
     required denials are the DELETE, the status update, the insert as 'accepted', and
     app_reader changing content. Also worth a line: Supabase's anon/authenticated roles were
     given no access to any table (roles.sql), and why RLS was not used. -->

Command: `python scripts/check_agent_roles.py` (each statement runs in a transaction that is rolled back).

```
=== agent_writer ===

Connected as database user: agent_writer

-- SELECT on a data table should work
select count(*) from students;
OK: 1575 rows
[ok] as expected

-- Starting a run and saving a pending proposal should work
with run as (insert into agent_runs (goal) values ('permission test') returning run_id) insert into agent_proposals (run_id, content, evidence) select run_id, 'permission test', '{}'::jsonb from run;
OK: 1 row(s) affected
[ok] as expected

-- DELETE on a data table should fail
delete from students where student_id = 1;
ERROR: permission denied for table students
[ok] as expected

-- Updating a proposal's status to accepted should fail
update agent_proposals set status = 'accepted', reviewed_at = now() where content = 'permission test';
ERROR: permission denied for table agent_proposals
[ok] as expected

-- Inserting a proposal that is already accepted should fail
insert into agent_proposals (run_id, content, evidence, status, reviewed_at) values (1, 'permission test', '{}'::jsonb, 'accepted', now());
ERROR: permission denied for table agent_proposals
[ok] as expected

=== app_reader ===

Connected as database user: app_reader

-- Accepting a proposal (review columns only) should work
update agent_proposals set status = 'accepted', reviewed_at = now(), reviewer_note = 'permission test' where proposal_id = (select min(proposal_id) from agent_proposals);
OK: 1 row(s) affected
[ok] as expected

-- Changing a proposal's content should fail
update agent_proposals set content = 'changed by the app' where proposal_id = (select min(proposal_id) from agent_proposals);
ERROR: permission denied for table agent_proposals
[ok] as expected

7 of 7 checks behaved as expected.
```
