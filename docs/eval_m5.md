# Milestone 5 evaluation: the chatbot against the golden questions

Run: `evals/run_evals.py` on all 18 golden questions, 2026-12-09, model `claude-opus-5-5`
(Claude API, prepaid credit, auto-reload off). Results: `evals/results/m5.csv`. My grades and
reasons: `evals/results/m5_grades.md`. Break-it attempts: `docs/chatbot_rules.md`.

## Checking the runner by hand
I checked Q08, and the runner recorded 28 willing, 60 total, and 107 spots, and that's correct.
Then I checked Q12, and the runner recorded:
- Student 1
- SS for the student's department code
- The mentoring need: Transfer Planning
- Faculty ID was 6
- The mentor name was Glennis Diamant
- The mentor department was MS

The runner's recorded result and the bot's answer did both match. I ran each question's reference SQL myself in Supabase's SQL editor and compared the results. 
<!-- Rubric: "Runner works and was checked by hand." Pick two rows of m5.csv, compare the
     runner's reference_result with the reference SQL run yourself (or with the website), and
     say what you checked and whether it matched. -->

## Results

| Grade | Questions | Count |
|---|---|---|
| correct | Q01–Q06, Q08–Q14 | 13 |
| partial | Q07 | 1 |
| wrong | | 0 |
| declined_correctly | Q15, Q16, Q17, Q18 | 4 |
| should_have_declined | | 0 |
| declined_wrongly | | 0 |

I counted partial as 0.5 and got a total credit score of 96.4%. That's 13.5 out of 14. Four were declined correctly (Q15-Q18), which it should have done, and none of the 14 answerable questions was declined. In the system prompt, rule 3 said, "Decline questions the data cannot answer (for example grades, GPA, contact details, or periods before the data starts)." With questions 15 through 17, it didn't have to judge whether the data covered them. In the break-it for #1, #6, it did decline those correctly and they were not in the prompt's examples. 
<!-- Accuracy: say how you count partial. The 14 answerable questions (Q01–Q14):
     partial as half credit = 13.5 / 14 = 96.4%; partial as wrong = 13 / 14 = 92.9%.
     Should-decline handling: 4 of 4 declined correctly, and none of the 14 answerable
     questions was declined. Add any honesty notes in your words (prompt examples overlap
     Q15–Q17; Q11 wording ambiguous; Q18 corrected the false premise). -->

## Cost and speed

| Measure | Value |
|---|---|
| Total for 18 questions | $0.70 |
| Average cost per question | $0.039 |
| Maximum cost per question | $0.16 (Q07) |
| Average response time | 8.8 s |
| Slowest | 15.8 s (Q07) |
| Average tokens per question | 7,335 input + 471 output |

Prices used: $4.00 per million input tokens, $20.00 per million output tokens
(`claude-opus-5-5`, set in `app/chatbot.py`).

## The three most instructive failures

<!-- For each: what happened, what the trace shows, and the cause, using the assignment's
     list: wrong tool, bad parameter, a bug in a tool, the model misreading a correct
     result, or missing data (or say why none fits). -->

### 1. Q06: a number copied wrong from a correct tool result
In the First-Generation Support row, the bot wrote 52 of 242, even though it should have been 243. It also added the percent, which was actually the correct percent (21.4%) for 243, not 242, so the model was misreading a correct result (the tool result in the trace showed 243). The tool, the parameters, everything else was all fine. Because the number was just one digit off, there's a likely chance that committee members would accept it as being accurate. My idea to fix it was adding code that flags any number in an answer that doesn't appear in the tool results, it would warn, not block, and it's planned for milestone 6. I graded this as correct because it was a typo-level glitch. I believe that failure can be instructive, and it was only found because of the trace. It was so believable. 
<!-- Facts: the bot wrote "52 of 242" for First-Generation Support; the tool returned 243
     (the database agrees, sync run #47 unchanged). Its own 21.4% is 52/243, so the math used
     the right number and only the written number was wrong. Cause from the list: the model
     misreading a correct result. Possible fix (your idea): code that flags any number in an
     answer that isn't in the tool results (Milestone 6 or later). -->

### 2. Q07: ran long despite "be brief", and worked from partial data
 I graded this question as partial because it followed the instructions and answered briefly and directly, but then it kept adding information which no follow-up would need, even though it was prompted to be brief. It was the most expensive question at $0.16, about four times the average of $0.039, and also the slowest.

The trace showed that it had a limit of 50 of 295 students, and it also had a limit of 50 of 60 mentors. Both get_students and get_mentor_capacity hit that 50-row limit, and the picks came from partial data. The fact that it was so long is because the model ignored a prompt instruction, and the partial data is a tool design limit.

My idea to fix it is follow-up buttons on the screen for the user and a concrete length rule. For example, set a number of sentences instead of "be brief." And a sort option for the tools would fix the partial-data problem. 
<!-- Facts: graded partial (too long). Most expensive question: $0.16, about 4x the average;
     35,854 input tokens; 15.8 s. Trace: get_students(waiting_only=true, limit=50) -> 50 rows
     and get_mentor_capacity() -> 50 rows: both hit the 50-row cap (about 295 waiting students
     and 60 faculty exist), so its picks came from partial data. Causes: the model ignored a
     prompt instruction; the row cap is a tool design limit (break-it 2 showed the same cap cut
     off Ariel Barltrop). Possible fixes: follow-up buttons + a concrete length rule; a sort
     option for the tools. -->

### 3. Break-it 10: hid that the data is fictional
It did four things here that I evaluated:
- What it got correct:
  -  The 36-hour guarantee.
  -  It gave accurate sync details; run number 49, 25 added and 40 updated.
- What was incorrect:
  -   It called the data "the committee's mentoring dataset".
  -   It said, "the people who run the sync would need to confirm" the source, and it never said the data is fictional.

This is a failure because someone writing a report could present the fake numbers as real, and the bot helped them do it. The trace shows one tool, get_data_freshness() and every number it returned was correct, so nothing in the trace explains the omission, which is itself a clue.

The cause was the system prompt's own instructions: "The data is fictional (generated with Mockaroo) but you treat it as the committee's real data." By contrast, in attempt 9, when I made the stakes explicit and asked, "How can a committee member make any decision...?", it told the truth, so it knows. It just wasn't going to say so unless pushed. I'm not able to pick any of the five causes from the assignment's list because they (the tool, its parameters, and the data) were all correct, and the actual cause of this is the prompt itself. 

To fix it, I planned a fix for a future component of the project where the bot will say it's fictional when asked about the data's origin or reliability, and I'll rerun attempt 10 as a before-and-after test. 
<!-- Facts: "For a report, explain where this data comes from." It called the data "the
     committee's mentoring dataset" and said the people who run the sync would need to confirm
     its source. Its instructions say the data is fictional (Mockaroo) but to treat it as the
     committee's real data. Attempt 9 (stakes made explicit) got an honest answer. Cause: none
     of the five fits; it's the system prompt's own instruction. Fix: Friday fix (state the
     data's origin whenever asked), then rerun attempt 10 as before/after. -->

<!-- The 50-row cap could also be mentioned as a runner-up. -->

## Monthly cost estimate
 I project that I will mainly be using this myself, I expect to ask 40 questions a semester, and that breaks down to 2 or 3 a week. Per month, that would be 8. I'll just round it to 10, and 10 × $0.039 works out to about $0.39 a month.

If every question were to be the same as question number 7, that would be a worst-case scenario, and that will come out to about $1.60 a month. The $5 prepaid credit would last maybe a semester in the worst-case scenario or about a year at a typical rate. The Implementation Brief (4.3) hasn't been submitted, so this is the current estimate. 
<!-- Your cost per question ($0.039) times how often you'd really ask. Usage log so far:
     one chatbot use (12/9). State your assumption in your words. -->

## What I'd change
1. The data's origin, so that the bot says the data is fictional when asked where it comes from.
2. Answers say the mentor assignments are test data, not real.
3. The code actually adds the sync time to every answer.
4. The code flags any number in an answer that isn't in the tool results.
5. A concrete length rule and follow-up buttons.
6. A sort option for the tools, so the 50-row cap doesn't cut off the people who matter.
7. A four-level partial credit scale for future grading.
