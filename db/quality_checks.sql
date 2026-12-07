-- db/quality_checks.sql: data-quality checks behind docs/data_quality.md (Week 3).
--
-- Every number in the report comes from one of these queries. The data changes every sync,
-- so run them again before quoting a number, and write down the date:
--
--     python scripts/run_quality_checks.py
--
-- Read-only: every check is a SELECT, and the runner connects as app_reader.
-- Each check starts with a "-- @check <id>: <title>" line; the runner uses it to label output.
--
-- Sections:  E1 row counts · E2 nulls / missing values · E3 duplicates
--            E4 out-of-range and inconsistent values · E5 orphans · E6 fairness


-- ================================================================ E1: row counts

-- @check E1: Rows in every table
select 'departments' as table_name, count(*) as row_count from departments
union all select 'programs',              count(*) from programs
union all select 'mentoring_focus_areas', count(*) from mentoring_focus_areas
union all select 'faculty',               count(*) from faculty
union all select 'students',              count(*) from students
union all select 'faculty_focus_areas',   count(*) from faculty_focus_areas
union all select 'faculty_subjects',      count(*) from faculty_subjects
union all select 'mentor_assignments',    count(*) from mentor_assignments
union all select 'sync_runs',             count(*) from sync_runs;


-- ================================================================ E2: nulls and missing values
-- The schema makes every person field NOT NULL, so a column null rate is 0% by design.
-- The real "missing" questions are: values the source left blank (mentor), the raw copy,
-- and people with no rows in a child table.

-- @check E2a: Null rate of each important student column (should all be 0 by design)
select count(*) as students,
       round(100.0 * count(*) filter (where department_code  is null) / count(*), 1) as pct_null_department,
       round(100.0 * count(*) filter (where program_name     is null) / count(*), 1) as pct_null_program,
       round(100.0 * count(*) filter (where entry_term_start is null) / count(*), 1) as pct_null_term_start,
       round(100.0 * count(*) filter (where mentoring_need   is null) / count(*), 1) as pct_null_need,
       round(100.0 * count(*) filter (where raw              is null) / count(*), 1) as pct_null_raw
from students;

-- @check E2b: Students with no mentor (Mockaroo leaves mentor_faculty_id blank), by entry cohort
select case when entry_term like 'Winter%' then 'Winter 2026 (added by sync)'
            else 'Original load' end as cohort,
       count(*) as students,
       count(*) filter (where ma.student_pk is null) as no_mentor,
       round(100.0 * count(*) filter (where ma.student_pk is null) / count(*), 1) as pct_no_mentor
from students s
left join mentor_assignments ma on ma.student_pk = s.student_pk
group by 1
order by 1;

-- @check E2c: Faculty with no focus area or no subject (the matching data is missing)
select count(*) as faculty,
       count(*) filter (where not exists (select 1 from faculty_focus_areas x where x.faculty_pk = f.faculty_pk)) as no_focus_area,
       count(*) filter (where not exists (select 1 from faculty_subjects    x where x.faculty_pk = f.faculty_pk)) as no_subject,
       count(*) filter (where f.raw is null) as no_raw_record
from faculty f;


-- ================================================================ E3: duplicates

-- @check E3a: Duplicate natural IDs and emails (UNIQUE constraints should make these 0)
select 'students.student_id' as key, count(*) - count(distinct student_id) as duplicates from students
union all select 'students.email',     count(*) - count(distinct lower(email)) from students
union all select 'faculty.faculty_id', count(*) - count(distinct faculty_id)   from faculty
union all select 'faculty.email',      count(*) - count(distinct lower(email)) from faculty;

-- @check E3b: Same thing, different ID: students who share a first and last name
-- (Emails are built from the name, so a repeated name is caught by the email rule and the
-- sync skips that student. Anything listed here got through with a different email.)
select lower(first_name) as first_name, lower(last_name) as last_name,
       count(*) as students, string_agg(student_id::text, ', ' order by student_id) as student_ids
from students
group by 1, 2
having count(*) > 1
order by students desc, last_name;

-- @check E3c: Same thing, different ID: a student and a faculty member with the same name
select s.student_id, f.faculty_id, s.first_name, s.last_name,
       s.department_code as student_dept, f.department_code as faculty_dept
from students s
join faculty f on lower(f.first_name) = lower(s.first_name)
              and lower(f.last_name)  = lower(s.last_name)
order by s.last_name;


-- ================================================================ E4: out-of-range and inconsistent values

-- @check E4a: Mentors over their own capacity (max_mentees), the rule the schema leaves to queries
select count(*) as faculty_over_capacity,
       sum(current_mentees - max_mentees) as extra_mentees,
       max(current_mentees - max_mentees) as worst_over_by
from (select f.faculty_pk, f.max_mentees, count(*) as current_mentees
      from faculty f
      join mentor_assignments ma on ma.faculty_pk = f.faculty_pk
      group by f.faculty_pk, f.max_mentees
      having count(*) > f.max_mentees) over_cap;

-- @check E4b: Students assigned to faculty who said they are NOT willing to mentor
select count(*) as students_with_unwilling_mentor,
       count(distinct ma.faculty_pk) as unwilling_faculty_with_mentees
from mentor_assignments ma
join faculty f on f.faculty_pk = ma.faculty_pk
where not f.willing_to_mentor;

-- @check E4c: entry_term_start that doesn't match its entry_term (same rule as load.py's TERM_START)
select count(*) as mismatched
from students
where entry_term_start <> make_date(
          split_part(entry_term, ' ', 2)::int,
          case split_part(entry_term, ' ', 1)
              when 'Winter' then 12 when 'Spring' then 1 when 'Summer' then 6 else 8 end,
          case split_part(entry_term, ' ', 1)
              when 'Winter' then 15 when 'Spring' then 15 when 'Summer' then 1 else 20 end);

-- @check E4d: Entry terms by start date, including ones that haven't started yet
select entry_term, entry_term_start, count(*) as students,
       entry_term_start > current_date as starts_in_future
from students
group by entry_term, entry_term_start
order by entry_term_start;

-- @check E4e: Audit timestamps out of order or in the future
select 'students' as table_name,
       count(*) filter (where last_updated_at < first_seen_at) as updated_before_first_seen,
       count(*) filter (where first_seen_at > now())           as first_seen_in_future
from students
union all
select 'mentor_assignments',
       count(*) filter (where last_updated_at < first_seen_at),
       count(*) filter (where first_seen_at > now())
from mentor_assignments;

-- @check E4f: Raw copy out of date: mentoring_need column differs from the original Mockaroo record
-- (Expected after the change feed: sync.py updates the column but keeps raw as first received.)
select count(*) as students,
       count(*) filter (where raw->>'mentoring_need' is distinct from mentoring_need) as need_differs_from_raw,
       round(100.0 * count(*) filter (where raw->>'mentoring_need' is distinct from mentoring_need)
             / count(*), 1) as pct_differs
from students;

-- @check E4g: Undeclared (UND) students: mentored at all, and by whom
select count(*) as und_students,
       count(ma.student_pk) as und_with_mentor,
       round(100.0 * count(ma.student_pk) / nullif(count(*), 0), 1) as pct_with_mentor
from students s
left join mentor_assignments ma on ma.student_pk = s.student_pk
where s.department_code = 'UND';

-- @check E4h: Sync runs that look wrong (unfinished, failed, or counts that don't add up)
select run_id, started_at, status, trigger, records_fetched, records_inserted, records_updated,
       finished_at is null as unfinished, error_message
from sync_runs
where status <> 'success'
   or finished_at is null
   or records_inserted + records_updated > records_fetched
order by run_id;


-- ================================================================ E5: orphans
-- Foreign keys make true orphans impossible inside the tables (the database refuses them),
-- so the checks below show the constraints hold, then look for the places an orphan could
-- slip through: mentor IDs in the source that don't match any faculty member.

-- @check E5a: Child rows whose parent is missing (foreign keys should make all 0)
select 'mentor_assignments -> students' as link, count(*) as orphans
from mentor_assignments ma where not exists (select 1 from students s where s.student_pk = ma.student_pk)
union all
select 'mentor_assignments -> faculty', count(*)
from mentor_assignments ma where not exists (select 1 from faculty f where f.faculty_pk = ma.faculty_pk)
union all
select 'faculty_focus_areas -> faculty', count(*)
from faculty_focus_areas x where not exists (select 1 from faculty f where f.faculty_pk = x.faculty_pk)
union all
select 'faculty_subjects -> faculty', count(*)
from faculty_subjects x where not exists (select 1 from faculty f where f.faculty_pk = x.faculty_pk)
union all
select 'students -> programs', count(*)
from students s where not exists (select 1 from programs p where p.program_name = s.program_name
                                                             and p.department_code = s.department_code);

-- @check E5b: Mentor IDs in the source record that match no faculty member (dropped at load)
select count(*) as students_with_unknown_mentor_id,
       string_agg(distinct s.raw->>'mentor_faculty_id', ', ') as unknown_ids
from students s
where s.raw->>'mentor_faculty_id' is not null
  and not exists (select 1 from faculty f where f.faculty_id = (s.raw->>'mentor_faculty_id')::int);

-- @check E5c: Source said "mentor X" at first, database says no mentor now (removed by the change feed)
select count(*) as students_mentor_removed_since_load
from students s
where s.raw->>'mentor_faculty_id' is not null
  and not exists (select 1 from mentor_assignments ma where ma.student_pk = s.student_pk);


-- ================================================================ E6: fairness (thin or skewed evidence)

-- @check E6a: Students and mentor coverage by department (smallest groups first)
select s.department_code,
       count(*) as students,
       round(100.0 * count(*) / sum(count(*)) over (), 1) as pct_of_all_students,
       round(100.0 * count(ma.student_pk) / count(*), 1) as pct_with_mentor,
       round(100.0 * count(*) filter (where f.department_code = s.department_code)
             / nullif(count(ma.student_pk), 0), 1) as pct_mentored_in_own_dept
from students s
left join mentor_assignments ma on ma.student_pk = s.student_pk
left join faculty f on f.faculty_pk = ma.faculty_pk
group by s.department_code
order by students, s.department_code;

-- @check E6b: Faculty (willing mentors) per department vs students per department
select d.department_code,
       count(distinct f.faculty_pk) filter (where f.willing_to_mentor) as willing_faculty,
       (select count(*) from students s where s.department_code = d.department_code) as students,
       round((select count(*) from students s where s.department_code = d.department_code)::numeric
             / nullif(count(distinct f.faculty_pk) filter (where f.willing_to_mentor), 0), 1)
             as students_per_willing_mentor
from departments d
left join faculty f on f.department_code = d.department_code
group by d.department_code
order by students_per_willing_mentor desc nulls first;

-- @check E6c: First-generation students: mentored, and mentored in their own department
select case when s.first_generation then 'First-generation' else 'Not first-gen' end as student_group,
       count(*) as students,
       round(100.0 * count(ma.student_pk) / count(*), 1) as pct_with_mentor,
       round(100.0 * count(*) filter (where f.department_code = s.department_code)
             / nullif(count(ma.student_pk), 0), 1) as pct_mentored_in_own_dept
from students s
left join mentor_assignments ma on ma.student_pk = s.student_pk
left join faculty f on f.faculty_pk = ma.faculty_pk
group by s.first_generation
order by s.first_generation desc;
