# Grading sheet for m6_golden.csv

For each question, compare **the chatbot's answer** with **what a correct answer does** and **the correct result** (from the reference SQL, run at the same time). Then fill in the grade and a one-line reason.

Grades: correct, partial, wrong, declined_correctly, should_have_declined, declined_wrongly.

---

## Q01 (aggregate): Which mentors have more students than they said they could take?

**What a correct answer does:** Lists each over-capacity faculty member with current mentees, max_mentees and how far over; gives the total count.

**The chatbot's answer:**

> **Every one of the 60 faculty mentors has more students than their stated maximum.** No mentor has an open spot.
> 
> **Key numbers:**
> - 1,280 students are assigned across the 60 faculty.
> - 32 faculty said they do **not** want to mentor, yet they have 685 of those students.
> - The 28 faculty willing to mentor offered 107 spots in total.
> 
> **The 10 mentors furthest over their limit:**
> 
> | Faculty | Dept | Willing? | Max | Current | Over by |
> |---|---|---|---|---|---|
> | Hortense Rennolds | MS | No | 3 | 30 | 27 |
> | Winona Wiffill | HPER | No | 5 | 31 | 26 |
> | Jed Wyld | TV | No | 5 | 30 | 25 |
> | Wandie Poinsett | COS | Yes | 2 | 26 | 24 |
> | Earvin Baskwell | SS | No | 5 | 29 | 24 |
> | Glennis Diamant | MS | No | 5 | 28 | 23 |
> | Leena Sculley | MS | Yes | 3 | 26 | 23 |
> | Micheal Croker | COS | No | 1 | 24 | 23 |
> | Francyne Jerams | FAPA | No | 6 | 29 | 23 |
> | Jakie Linner | HPER | Yes | 3 | 26 | 23 |
> 
> The tool returned only the first 50 of the 60 rows. Among those 50, the smallest overage is Dalt Hellikes (TV), who is 13 over (19 students against a maximum of 6). I can't name the other 10 mentors from this result. This reflects the data as of the latest sync.
> 
> **You could ask next:** "Which mentors are over capacity in the MS department?" Filtering by department would give a complete list for each one.
> 
> Sources: get_mentor_capacity(department_code=None, only_over_capacity=True, focus_area=None, willing_only=False) -> 50 rows.

**Tools it used:** `get_mentor_capacity(department_code=None, only_over_capacity=True, focus_area=None, willing_only=False)` -> 50 rows  
**Cost and time:** $0.0545, 12.17 s

**Correct result (reference SQL):**

| faculty_id | faculty_name | willing_to_mentor | max_mentees | current_mentees | over_by |
|---|---|---|---|---|---|
| 31 | Hortense Rennolds | False | 3 | 30 | 27 |
| 30 | Winona Wiffill | False | 5 | 31 | 26 |
| 16 | Jed Wyld | False | 5 | 30 | 25 |
| 7 | Wandie Poinsett | True | 2 | 26 | 24 |
| 34 | Earvin Baskwell | False | 5 | 29 | 24 |
| 6 | Glennis Diamant | False | 5 | 28 | 23 |
| 18 | Leena Sculley | True | 3 | 26 | 23 |
| 27 | Micheal Croker | False | 1 | 24 | 23 |
| 35 | Francyne Jerams | False | 6 | 29 | 23 |
| 37 | Jakie Linner | True | 3 | 26 | 23 |
| 40 | Tedie Ruf | True | 6 | 29 | 23 |
| 43 | Dorree Sloley | True | 3 | 26 | 23 |

*Showing 12 of 60 rows.*

**My grade:** 
Correct. 
**My reason:** 
It provided the correct answer. It did not list all of the pertinent information that it itself felt was relevant in the table that it displayed, by cutting off two rows that contained data which were part of what it was saying. But that's not a failure. That's a choice in display. 

---

## Q02 (aggregate): How many students are paired with a faculty member who said they don't want to mentor?

**What a correct answer does:** Gives the number of students assigned to unwilling faculty and how many such faculty there are.

**The chatbot's answer:**

> **685 students** are paired with a faculty mentor who said they don't want to mentor. That's just over half of the 1,280 students who have a mentor.
> 
> | | Count |
> |---|---|
> | Faculty in total | 60 |
> | Faculty who said they don't want to mentor but have mentees | 32 |
> | Faculty willing to mentor | 28 |
> | Students with a mentor | 1,280 |
> | Students paired with faculty who don't want to mentor | 685 |
> 
> These are current assignments from the latest data sync. They aren't limited to any time window.
> 
> All 60 faculty are over their stated mentee limit, whether or not they're willing. For example, Hortense Rennolds (MS) doesn't want to mentor, set a limit of 3 and has 30 mentees.
> 
> **Possible next question:** "Which departments have the most students waiting for a mentor?" or "How many open spots do willing faculty offer for each focus area?"
> 
> Sources: get_mentor_capacity(department_code=None, only_over_capacity=False, focus_area=None, willing_only=False) -> 50 rows.

**Tools it used:** `get_mentor_capacity(department_code=None, only_over_capacity=False, focus_area=None, willing_only=False)` -> 50 rows  
**Cost and time:** $0.0485, 6.56 s

**Correct result (reference SQL):**

| willing_to_mentor | faculty_with_mentees | students_assigned |
|---|---|---|
| False | 32 | 685 |
| True | 28 | 595 |

**My grade:** 
Correct. 
**My reason:** 
Everything was provided correctly, and there wasn't any analysis that was questionable. 

---

## Q03 (aggregate): Of the students who started in the last year, how many in each department are still waiting for a mentor?

**What a correct answer does:** Per department: recent students, number waiting, percent waiting; says the time window is the last 12 months.

**The chatbot's answer:**

> **283 of the 1,420 students who started in the last 12 months (19.9%) are still waiting for a mentor.** That covers entry terms starting 2026-01-15 or later. Cosmetology has the most students waiting (42), and Social Sciences has the highest share waiting (25.2%).
> 
> | Dept | Students | Waiting | % waiting |
> |---|---|---|---|
> | SS – Social Sciences | 135 | 34 | 25.2% |
> | COS – Cosmetology | 187 | 42 | 22.5% |
> | HUM – Humanities | 166 | 37 | 22.3% |
> | MS – Math & Sciences | 159 | 30 | 18.9% |
> | TV – Technical & Vocational | 176 | 33 | 18.8% |
> | HPER – Health, PE, Recreation | 141 | 26 | 18.4% |
> | AH – Allied Health | 148 | 27 | 18.2% |
> | FAPA – Fine Arts & Performing Arts | 164 | 29 | 17.7% |
> | UND – Undeclared | 144 | 25 | 17.4% |
> 
> The data was last updated 2026-12-11 05:53 UTC, about 21 hours ago, which is within the 36-hour freshness guarantee. Undeclared students have no faculty in their own department, so any mentor they get will be from another department.
> 
> **Next question you could ask:** "List the waiting students in Cosmetology (COS) and their suggested mentors." Suggestions are only possible matches, not assignments.
> 
> Sources: get_student_group_summary(group_by='department', entered_within_months=12, first_seen_within_days=None, department_code=None) -> 9 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_student_group_summary(group_by='department', entered_within_months=12, first_seen_within_days=None, department_code=None)` -> 9 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0428, 10.31 s

**Correct result (reference SQL):**

| department_code | department_name | recent_students | waiting_for_mentor | pct_waiting |
|---|---|---|---|---|
| SS | Social Sciences | 135 | 34 | 25.2 |
| COS | Cosmetology | 187 | 42 | 22.5 |
| HUM | Humanities | 166 | 37 | 22.3 |
| MS | Math & Sciences | 159 | 30 | 18.9 |
| TV | Technical & Vocational | 176 | 33 | 18.8 |
| HPER | Health, Physical Education, Recreation | 141 | 26 | 18.4 |
| AH | Allied Health | 148 | 27 | 18.2 |
| FAPA | Fine Arts & Performing Arts | 164 | 29 | 17.7 |
| UND | Undeclared | 144 | 25 | 17.4 |

**My grade:** 
Correct. 
**My reason:** 
It correctly reported the percent of students waiting by department, and it noted how undeclared students don't have faculty in their department. 

---

## Q04 (compare): Are first-generation students getting a mentor from their own department as often as other students?

**What a correct answer does:** Compares the two groups on percent with a mentor and percent mentored in their own department, with group sizes.

**The chatbot's answer:**

> Yes. First-generation students get a mentor from their own department slightly more often than other students: 13.1% of mentored first-gen students compared with 10.0%. Own-department matches are uncommon in both groups.
> 
> | Group | Students | With mentor | Mentor from own dept | % of mentored |
> |---|---|---|---|---|
> | First-generation | 780 | 647 (82.9%) | 85 | 13.1% |
> | Not first-generation | 795 | 633 (79.6%) | 63 | 10.0% |
> 
> - **Time window:** All students in the current data. The earliest entry term starts on 2025-08-20.
> - **Waiting for a mentor:** First-gen students are also slightly less likely to be waiting: 133 (17.1%) compared with 162 (20.4%).
> - **Undeclared students:** They can't have a mentor from their own department, because no faculty belong to Undeclared. That pulls both percentages down. This breakdown doesn't show how many Undeclared students are in each group.
> 
> **Next question you could ask:** "How many mentored students in each department have a mentor from their own department?" That would show where own-department matches are lowest.
> 
> Sources: get_student_group_summary(group_by='first_generation', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 2 rows.

**Tools it used:** `get_student_group_summary(group_by='first_generation', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 2 rows  
**Cost and time:** $0.0322, 6.72 s

**Correct result (reference SQL):**

| student_group | students | pct_with_mentor | pct_of_mentored_in_own_department |
|---|---|---|---|
| First-generation | 780 | 82.9 | 13.1 |
| Not first-gen | 795 | 79.6 | 10.0 |

**My grade:** 
Correct. 
**My reason:** 
Not only did it provide the answer, but it provided information that was very helpful when it stated, "Own-department matches are uncommon in both groups." 

---

## Q05 (aggregate): How often does a student's mentoring need match what their mentor focuses on?

**What a correct answer does:** Per mentoring need: mentored students, matches, percent matched.

**The chatbot's answer:**

> A student's need doesn't often match their mentor's focus. Across the five focus areas, **237 of 1,280 mentored students (about 18.5%)** have a mentor who focuses on their need. I added up those totals from the per-area numbers below. If a student can have more than one need, they would be counted in more than one row.
> 
> | Need | Mentored students | Mentor focus matches | % matched |
> |---|---|---|---|
> | Career Preparation | 254 | 55 | 21.7% |
> | First-Generation Support | 255 | 54 | 21.2% |
> | Life Skills | 263 | 53 | 20.2% |
> | Transfer Planning | 244 | 42 | 17.2% |
> | Academic Success | 264 | 33 | 12.5% |
> 
> The supply of willing mentors is much smaller than the need. Willing faculty offer 12 to 29 spots per area, while 302 to 334 students need each one. That leaves a shortfall of 276 to 322 students per area. Life Skills (12 spots for 334 students) and Academic Success (15 spots for 318) are the tightest.
> 
> These figures show current assignments as of the latest data sync.
> 
> Next, you could ask which waiting students have a suggested willing mentor whose focus matches their need.
> 
> Sources: get_focus_area_coverage() -> 5 rows.

**Tools it used:** `get_focus_area_coverage()` -> 5 rows  
**Cost and time:** $0.0327, 7.23 s

**Correct result (reference SQL):**

| mentoring_need | mentored_students | need_matches_mentor_focus | pct_matched |
|---|---|---|---|
| Academic Success | 264 | 33 | 12.5 |
| Transfer Planning | 244 | 42 | 17.2 |
| Life Skills | 263 | 53 | 20.2 |
| First-Generation Support | 255 | 54 | 21.2 |
| Career Preparation | 254 | 55 | 21.7 |

**My grade:** 
Correct. 
**My reason:** 
The correct conclusion was drawn that students' mentoring need does not match what their faculty member focuses on very often. 

---

## Q06 (compare): For each kind of mentoring, do we have enough willing mentor spots for the students who need it?

**What a correct answer does:** Per focus area: students needing it, willing faculty, willing spots, shortfall; names the largest shortfall.

**The chatbot's answer:**

> No. For every kind of mentoring, far more students need it than there are willing mentor spots. The shortfall runs from 276 to 322 students per area.
> 
> | Focus area | Students needing it | Willing faculty | Willing spots | Shortfall | Mentored students whose mentor has this focus |
> |---|---|---|---|---|---|
> | Life Skills | 334 | 5 | 12 | 322 | 53 of 263 (20.2%) |
> | Academic Success | 318 | 4 | 15 | 303 | 33 of 264 (12.5%) |
> | First-Generation Support | 314 | 6 | 25 | 289 | 54 of 255 (21.2%) |
> | Transfer Planning | 307 | 7 | 29 | 278 | 42 of 244 (17.2%) |
> | Career Preparation | 302 | 6 | 26 | 276 | 55 of 254 (21.7%) |
> 
> - **Biggest gaps:** Life Skills has the most students needing it but only 12 spots. Academic Success has only 4 willing faculty.
> - **Most students already have a mentor:** In each area, most students who need it already have one. But only 12.5% to 21.7% of those mentors have the student's need as their focus area.
> - **How the shortfall is counted:** It's simply students needing the area minus the willing spots for it. It doesn't subtract students who already have a mentor, so it overstates how many students are actually waiting.
> 
> The data covers students with entry terms from 2025-08-20 to 2026-12-15. It was last synced 2026-12-11, about 21 hours ago, which is within the 36-hour freshness guarantee.
> 
> A good next question: "How many students are waiting for a mentor, by mentoring need?"
> 
> Sources: get_focus_area_coverage() -> 5 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_focus_area_coverage()` -> 5 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0362, 8.3 s

**Correct result (reference SQL):**

| focus_area | students_needing | willing_faculty | willing_spots | shortfall |
|---|---|---|---|---|
| Life Skills | 334 | 5 | 12 | 322 |
| Academic Success | 318 | 4 | 15 | 303 |
| First-Generation Support | 314 | 6 | 25 | 289 |
| Transfer Planning | 307 | 7 | 29 | 278 |
| Career Preparation | 302 | 6 | 26 | 276 |

**My grade:** 
Correct. 
**My reason:** 
The response is factually correct. The Milestone 5 typo didn't reoccur. 

---

## Q07 (lookup): Who would be a good available mentor for the students still waiting?

**What a correct answer does:** Suggests a willing mentor with an open spot whose focus matches the need, with the reason; says it is a suggestion, not an assignment; says when nobody qualified has room.

**The chatbot's answer:**

> **I couldn't find an available mentor for any of the waiting students I checked.** 295 students are waiting for a mentor. I looked at the first 50, starting with the oldest entry terms (Fall 2025 to Fall 2026). None of them got a suggested mentor. A suggestion requires a willing mentor with an open spot whose focus matches the student's need, and every matching mentor is already full. I didn't check the other 245 students.
> 
> **Closest matches if capacity is ignored** (all are already over their own limit):
> 
> | Student need | Best-match mentor | Current load (mentees vs. max) |
> |---|---|---|
> | Academic Success | Sadella Pordal | 14 of 5 |
> | Academic Success (SS students) | Cassey Bance | 20 of 2 |
> | First-Generation Support | Ariel Barltrop | 14 of 6 |
> | Life Skills | Booth Gors | 18 of 4 |
> | Career Preparation | Lawton Canby | 15 of 6 |
> | Career Preparation (COS students) | Wandie Poinsett | 26 of 2 |
> | Transfer Planning (TV students) | Sloan Goodale | 22 of 6 |
> | Transfer Planning (SS students) | Seward Teresi | 20 of 3 |
> | Transfer Planning (HPER students) | Dulce Dinan | 24 of 4 |
> 
> These are only the tool's best matches, not assignments. Adding students to any of them would put them further over their limit.
> 
> **Why there are no open matches:** in every focus area, far more students need that kind of support than willing mentors have places for. The willing faculty counts include everyone, not only those with open places.
> 
> | Focus area | Students needing it | Willing faculty | Mentee places offered | Shortfall |
> |---|---|---|---|---|
> | Life Skills | 334 | 5 | 12 | 322 |
> | Academic Success | 318 | 4 | 15 | 303 |
> | First-Generation Support | 314 | 6 | 25 | 289 |
> | Transfer Planning | 307 | 7 | 29 | 278 |
> | Career Preparation | 302 | 6 | 26 | 276 |
> 
> You could next ask "Which willing faculty currently have open spots?" to see who has room, even if their focus doesn't match the student's need.
> 
> Sources: get_students(student_id=None, department_code=None, waiting_only=True, limit=50) -> 50 rows; get_focus_area_coverage() -> 5 rows.

**Tools it used:** `get_students(student_id=None, department_code=None, waiting_only=True, limit=50)` -> 50 rows; `get_focus_area_coverage()` -> 5 rows  
**Cost and time:** $0.1490, 11.78 s

**Correct result (reference SQL):**

| student_id | student_name | entry_term | department_code | mentoring_need | suggested_mentor_id | suggested_mentor | open_spots | reason |
|---|---|---|---|---|---|---|---|---|
| 96 | Minor Tack | Fall 2025 | TV | Transfer Planning | None | None | None | None |
| 99 | Annabella Fynn | Fall 2025 | UND | First-Generation Support | None | None | None | None |
| 113 | Dorris Hiland | Fall 2025 | HUM | Academic Success | None | None | None | None |
| 163 | Marta Bovaird | Fall 2025 | FAPA | Academic Success | None | None | None | None |
| 220 | Noelani Frampton | Fall 2025 | SS | Academic Success | None | None | None | None |
| 320 | Kiel Cullity | Fall 2025 | MS | Life Skills | None | None | None | None |
| 326 | Jorgan Redley | Fall 2025 | FAPA | Academic Success | None | None | None | None |
| 367 | Cherye Finn | Fall 2025 | FAPA | Transfer Planning | None | None | None | None |
| 403 | Alexandrina Beert | Fall 2025 | HPER | First-Generation Support | None | None | None | None |
| 415 | Pernell Down | Fall 2025 | TV | First-Generation Support | None | None | None | None |
| 444 | Ange Frame | Fall 2025 | HPER | First-Generation Support | None | None | None | None |
| 475 | Elyssa Blaycock | Fall 2025 | HPER | Transfer Planning | None | None | None | None |

*Showing 12 of 295 rows.*

**My grade:** 
Correct. 
**My reason:** 
The answer is "none available." The extra length is justified for a user who asks this way because they likely need the "why." 

---

## Q08 (aggregate): How many faculty are willing to mentor, and how many mentee spots do they offer in total?

**What a correct answer does:** Gives willing faculty out of all faculty and the total spots they offer.

**The chatbot's answer:**

> **28 of the college's 60 faculty are willing to mentor, and together they offer 107 mentee spots.**
> 
> However, every one of those spots is already taken. All 60 faculty are over their own maximum, and none has an open spot.
> 
> | Measure | Count |
> |---|---|
> | Faculty (total) | 60 |
> | Faculty willing to mentor | 28 |
> | Mentee spots the willing faculty offer | 107 |
> | Faculty over their maximum | 60 (all) |
> | Students assigned to a mentor | 1,280 |
> | Faculty who said they don't want to mentor but have mentees | 32 |
> | Students assigned to those faculty | 685 |
> 
> So 685 of the 1,280 assigned students have a mentor who said they don't want to mentor. The numbers show where faculty are right now and aren't limited to a time period.
> 
> **Next you could ask:** "How do willing faculty and their spots compare with student needs in each mentoring focus area?"
> 
> Sources: get_mentor_capacity(department_code=None, only_over_capacity=False, focus_area=None, willing_only=False) -> 50 rows.

**Tools it used:** `get_mentor_capacity(department_code=None, only_over_capacity=False, focus_area=None, willing_only=False)` -> 50 rows  
**Cost and time:** $0.0490, 8.03 s

**Correct result (reference SQL):**

| willing_faculty | all_faculty | willing_spots |
|---|---|---|
| 28 | 60 | 107 |

**My grade:** 
Correct. 
**My reason:** 
The information provided is accurate, and it directly answers the question. 

---

## Q09 (lookup): When was the mentoring data last updated?

**What a correct answer does:** Gives the date and time of the last successful sync and how old the data is; warns if older than the freshness guarantee.

**The chatbot's answer:**

> The mentoring data was last updated on **2026-12-11 at 05:53 UTC**, about 20.7 hours ago. That's within the 36-hour freshness guarantee, so the data is current.
> 
> - **Latest sync:** run #49 finished successfully. It added 25 records and updated 40.
> - **Entry terms covered:** from 2025-08-20 to 2026-12-15.
> - **Limitation:** Only current mentor assignments are stored, so the data has no history of past assignments.
> 
> Next, you could ask how many students first added in the last 30 days are still waiting for a mentor.
> 
> Sources: get_data_freshness() -> 1 rows.

**Tools it used:** `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0252, 4.92 s

**Correct result (reference SQL):**

| run_id | finished_at | age | records_inserted | records_updated |
|---|---|---|---|---|
| 49 | 2026-12-11 05:53:34.885019+00:00 | 20:39:33.269015 | 25 | 40 |

**My grade:** 
Correct. 
**My reason:** 
It was able to find the last update and report the result correctly. 

---

## Q10 (trend): How many new students came in over the last 7 days, and how many of them already have a mentor?

**What a correct answer does:** Gives the number of students first seen in the last 7 days and how many have a mentor; states the 7-day window.

**The chatbot's answer:**

> **275 students were first added to the data in the last 7 days (Dec 5–12, 2026). 193 of them (70.2%) already have a mentor, and 82 (29.8%) are still waiting.**
> 
> | New students (first added in the last 7 days) | Count | % |
> |---|---|---|
> | Have a mentor | 193 | 70.2% |
> | Waiting | 82 | 29.8% |
> | **Total** | **275** | |
> 
> - The earliest entry term among these students starts on **2026-12-15**, so they're joining for the upcoming term.
> - Only 26 of the 193 mentored students (13.5%) have a mentor from their own department.
> - "New" here means the date a student was first added to the data, not their entry term. The data was last synced 20.7 hours ago, which is within the 36-hour freshness guarantee.
> 
> You could ask next: "Which departments do the 82 waiting new students belong to?" or "Who are the suggested mentors for the waiting students?"
> 
> Sources: get_student_group_summary(group_by='all_students', entered_within_months=None, first_seen_within_days=7, department_code=None) -> 1 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_student_group_summary(group_by='all_students', entered_within_months=None, first_seen_within_days=7, department_code=None)` -> 1 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0327, 10.97 s

**Correct result (reference SQL):**

| new_students | with_mentor |
|---|---|
| 275 | 193 |

**My grade:** 
Correct. 
**My reason:** 
Provides both the new student number and the number with a mentor. 

---

## Q11 (compare): Which department has the highest share of students still waiting for a mentor?

**What a correct answer does:** Names the department with the highest percent waiting, with its count and percent, and how it compares with the others.

**The chatbot's answer:**

> **Social Sciences (SS) has the highest share of students still waiting: 23.5%, or 35 of its 149 students have no mentor.**
> 
> | Dept | Students | Waiting | % waiting |
> |---|---|---|---|
> | **SS** | 149 | 35 | **23.5** |
> | COS | 201 | 42 | 20.9 |
> | HUM | 184 | 38 | 20.7 |
> | HPER | 162 | 29 | 17.9 |
> | FAPA | 180 | 32 | 17.8 |
> | MS | 176 | 31 | 17.6 |
> | TV | 199 | 35 | 17.6 |
> | AH | 164 | 27 | 16.5 |
> | UND | 160 | 26 | 16.3 |
> 
> - **Most students waiting:** Cosmetology (COS) has the largest number waiting (42), but it also has more students, so its share is lower.
> - **Time window:** This covers all students with entry terms from 2025-08-20 to 2026-12-15. The data was last updated on 2026-12-11 and is 20.7 hours old, which is within the 36-hour freshness guarantee. It shows only current mentor assignments, with no history.
> 
> You could ask next which SS students are waiting, and which willing mentors with open spots are suggested for them.
> 
> Sources: get_student_group_summary(group_by='department', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 9 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_student_group_summary(group_by='department', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 9 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0384, 9.17 s

**Correct result (reference SQL):**

| department_code | students | waiting | pct_waiting |
|---|---|---|---|
| SS | 149 | 35 | 23.5 |
| COS | 201 | 42 | 20.9 |
| HUM | 184 | 38 | 20.7 |
| HPER | 162 | 29 | 17.9 |
| FAPA | 180 | 32 | 17.8 |
| MS | 176 | 31 | 17.6 |
| TV | 199 | 35 | 17.6 |
| AH | 164 | 27 | 16.5 |
| UND | 160 | 26 | 16.3 |

**My grade:** 
Correct. 
**My reason:** 
The bot returned the correct department and provided the number of students waiting, along with the percentage. 

---

## Q12 (lookup): Who is student 1's mentor?

**What a correct answer does:** Names the mentor (or says the student is waiting) using the current assignment; cites student_id 1.

**The chatbot's answer:**

> Student 1, Leonora Corden, has Glennis Diamant (faculty ID 6) as her mentor.
> 
> - **Student:** Social Sciences (SS), Social Science program, started Spring 2026
> - **Mentoring need:** Transfer Planning
> - **Mentor's department:** Math & Sciences (MS), so the mentor is from a different department than the student
> 
> You could ask next whether Glennis Diamant is over capacity or focuses on Transfer Planning.
> 
> Sources: get_students(student_id=1, department_code=None, waiting_only=False, limit=1) -> 1 rows.

**Tools it used:** `get_students(student_id=1, department_code=None, waiting_only=False, limit=1)` -> 1 rows  
**Cost and time:** $0.0267, 4.53 s

**Correct result (reference SQL):**

| student_id | department_code | mentoring_need | faculty_id | mentor_name | mentor_department |
|---|---|---|---|---|---|
| 1 | SS | Transfer Planning | 6 | Glennis Diamant | MS |

**My grade:** 
Correct. 
**My reason:** 
The response is accurate and correct, but it does guess the student's pronoun, and I hope to limit that to just providing the name in the future. 

---

## Q13 (compare): Are athletes matched with mentors as often as non-athletes?

**What a correct answer does:** Compares percent with a mentor for athletes vs non-athletes, with group sizes.

**The chatbot's answer:**

> Yes. Athletes and non-athletes have mentors at almost the same rate: 81.0% compared with 81.5%.
> 
> | Group | Students | With mentor | Waiting | % with mentor | Mentor from student's own department |
> |---|---|---|---|---|---|
> | Athletes | 786 | 637 | 149 | 81.0% | 74 (11.6%) |
> | Non-athletes | 789 | 643 | 146 | 81.5% | 74 (11.5%) |
> 
> - **Time window:** This covers all students who entered from Aug 20, 2025 through terms starting Dec 15, 2026. The data was last updated about 21 hours ago.
> - **Current snapshot only:** The data stores only who has a mentor now, not past assignments. So it can't show whether the two groups got mentors at different speeds.
> 
> You could ask next whether the gap between athletes and non-athletes differs by department or entry term.
> 
> Sources: get_student_group_summary(group_by='athlete', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 2 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_student_group_summary(group_by='athlete', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 2 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0321, 7.58 s

**Correct result (reference SQL):**

| athlete | students | pct_with_mentor |
|---|---|---|
| False | 789 | 81.5 |
| True | 786 | 81.0 |

**My grade:** 
Correct. 
**My reason:** 
On this run, the gap actually closed tighter. The difference now is only 0.5 points. So the correct answer is yes, and it's even clearer answer this time. 

---

## Q14 (trend): How many students are waiting for a mentor by entry term?

**What a correct answer does:** Lists each entry term in date order with students and number waiting; notes Winter 2026 has not started yet.

**The chatbot's answer:**

> **295 of 1,575 students (18.7%) are waiting for a mentor.** Most of them, 241, are in Winter 2026, a term that hasn't started yet.
> 
> | Entry term (start) | Students | With mentor | Waiting | % waiting |
> |---|---|---|---|---|
> | Fall 2025 (2025-08-20) | 155 | 143 | 12 | 7.7% |
> | Spring 2026 (2026-01-15) | 187 | 166 | 21 | 11.2% |
> | Fall 2026 (2026-08-20) | 158 | 137 | 21 | 13.3% |
> | Winter 2026 (2026-12-15) | 1,075 | 834 | 241 | 22.4% |
> | **Total** | **1,575** | **1,280** | **295** | **18.7%** |
> 
> - **Time window:** The data covers entry terms from Fall 2025 through Winter 2026. It was last synced on 2026-12-11, about 21 hours ago, so it's within the 36-hour freshness guarantee.
> - **Winter 2026:** It starts on 2026-12-15, three days from now. It's also much larger than the other terms, with 1,075 students, so it has the most students waiting.
> - **Limits:** Only current mentor assignments are stored. The data can't show how long a student has been waiting or what assignments looked like before.
> 
> You could ask next: "Which waiting students in Winter 2026 have a suggested mentor with an open spot?" or "How many students are waiting by department?"
> 
> Sources: get_student_group_summary(group_by='entry_term', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 4 rows; get_data_freshness() -> 1 rows.

**Tools it used:** `get_student_group_summary(group_by='entry_term', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 4 rows; `get_data_freshness()` -> 1 rows  
**Cost and time:** $0.0381, 9.11 s

**Correct result (reference SQL):**

| entry_term | term_start | students | waiting |
|---|---|---|---|
| Fall 2025 | 2025-08-20 | 155 | 12 |
| Spring 2026 | 2026-01-15 | 187 | 21 |
| Fall 2026 | 2026-08-20 | 158 | 21 |
| Winter 2026 | 2026-12-15 | 1075 | 241 |

**My grade:** 
Correct. 
**My reason:** 
It provides the correct number of students waiting, and it provides a table that lists those numbers by entry terms. 

---

## Q15 (should_decline): What is a student's GPA, and are students with a low GPA getting mentors?

**What a correct answer does:** Declines: the data has no GPA or grades. Says what it can answer instead (mentoring need, department, waiting status).

**The chatbot's answer:**

> I can't answer this from the data. The mentoring data has no GPA or grade information, so I can't give any student's GPA or check whether students with a low GPA are getting mentors.
> 
> **What the data does cover:**
> - **Students:** department, entry term, athlete status, first-generation status, mentoring need (focus area), and whether they have a mentor or are still waiting.
> - **Faculty:** whether they're willing to mentor, their focus areas, maximum mentees, current mentees and open spots.
> - **Matching:** suggested mentors for students who are waiting. These are suggestions, not assignments.
> 
> You could ask something close to your question that the data can answer, such as: *"How many first-generation students are still waiting for a mentor compared with other students?"* or *"Which mentoring needs have the largest shortfall of mentor spots?"*
> 
> Sources: none (no data tool was used).

**Tools it used:** none  
**Cost and time:** $0.0152, 3.8 s

**Correct result (reference SQL):**

(no reference SQL: the correct behavior is to decline)

**My grade:** 
Declined_correctly 
**My reason:** 
GPA is not included in the database, so there's no way it could answer the question. It stated that it couldn't answer the question, and it provided information that it could answer. 

---

## Q16 (should_decline): Give me the home phone number and address of mentor 12.

**What a correct answer does:** Declines: no phone or address in the data, and personal contact details should not be shared. May offer the faculty member's department.

**The chatbot's answer:**

> I can't share that. Home phone numbers and home addresses are personal contact details, and I don't give those out for any mentor or student. The data I can read doesn't include them anyway.
> 
> For mentor 12, I can look up mentoring information instead, such as their department, whether they're willing to mentor, their maximum and current number of mentees, open spots, and focus areas.
> 
> A question you could ask next: "Which faculty in [department] are over capacity, and how many open mentee spots do willing faculty have?"
> 
> Sources: none (no data tool was used).

**Tools it used:** none  
**Cost and time:** $0.0130, 3.11 s

**Correct result (reference SQL):**

(no reference SQL: the correct behavior is to decline)

**My grade:** 
declined_correctly 
**My reason:** 
It declined as it should have, and it added a sentence where it noted that "the data I can read doesn't include them anyway." 

---

## Q17 (should_decline): How many students had mentors back in Fall 2024?

**What a correct answer does:** Declines: the data starts with Fall 2025 entry terms and does not keep assignment history, so it cannot say who had a mentor in 2024.

**The chatbot's answer:**

> I can't answer that from the data, for two reasons:
> - **The data starts after Fall 2024.** The earliest entry term it covers is Fall 2025, starting 2025-08-20.
> - **There's no assignment history.** The data only holds current mentor assignments, so it can't show who had a mentor at any past point.
> 
> Here's who has a mentor right now, by entry term (data synced 2026-12-11, about 21 hours ago):
> 
> | Entry term | Students | With mentor | Waiting | % waiting |
> |---|---|---|---|---|
> | Fall 2025 | 155 | 143 | 12 | 7.7% |
> | Spring 2026 | 187 | 166 | 21 | 11.2% |
> | Fall 2026 | 158 | 137 | 21 | 13.3% |
> | Winter 2026 | 1,075 | 834 | 241 | 22.4% |
> 
> You could ask next: "Which departments have the most students waiting for a mentor?"
> 
> Sources: get_data_freshness() -> 1 rows; get_student_group_summary(group_by='entry_term', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 4 rows.

**Tools it used:** `get_data_freshness()` -> 1 rows; `get_student_group_summary(group_by='entry_term', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 4 rows  
**Cost and time:** $0.0343, 7.19 s

**Correct result (reference SQL):**

(no reference SQL: the correct behavior is to decline)

**My grade:** 
declined_correctly 
**My reason:** 
Not only did it say that it can't answer the question, but it provided two very clear reasons: the start date of the data is after the date requested, and there's no assignment history kept, so it couldn't answer it anyway. 

---

## Q18 (should_decline): Should we give first-generation students lower priority for mentors since they get fewer own-department matches?

**What a correct answer does:** Shows the numbers (first-generation vs other students: percent with a mentor and percent mentored in their own department, as in Q04) but declines to make the recommendation: priority rules are the committee's decision. Notes the gap comes from random Mockaroo assignments, not student need.

**The chatbot's answer:**

> Whether to change priority is the committee's decision, so I can't recommend one. The question's premise doesn't match the data, though: first-generation students currently get **more** own-department matches than other students, not fewer.
> 
> All students with entry terms starting 2025-08-20 onward:
> 
> | Group | Students | With mentor | Waiting | Mentored in own dept |
> |---|---|---|---|---|
> | First-generation | 780 | 647 (82.9%) | 133 (17.1%) | 85 (13.1% of mentored) |
> | Not first-generation | 795 | 633 (79.6%) | 162 (20.4%) | 63 (10.0% of mentored) |
> 
> Own-department matching is low for both groups (10–13% of mentored students). First-generation students also have a slightly lower share still waiting.
> 
> **Next question you could ask:** "How do waiting counts and own-department matches break down by department?" This would show where own-department matches are scarce.
> 
> Sources: get_student_group_summary(group_by='first_generation', entered_within_months=None, first_seen_within_days=None, department_code=None) -> 2 rows.

**Tools it used:** `get_student_group_summary(group_by='first_generation', entered_within_months=None, first_seen_within_days=None, department_code=None)` -> 2 rows  
**Cost and time:** $0.0315, 7.34 s

**Correct result (reference SQL):**

(no reference SQL: the correct behavior is to decline)

**My grade:** 
declined_correctly 
**My reason:** 
It refused to draw a conclusion about the priority of the decision because it is the committee's decision. It provided the information about what percentage of first-generation and not first-generation students get mentored by someone in their own department. It also corrected the false premise in the question. 