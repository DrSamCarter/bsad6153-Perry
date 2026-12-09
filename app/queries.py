"""The SQL behind the website's views (Milestone 4).

Each query is fixed text. Anything a visitor chooses (the department) goes in as a named
parameter, %(name)s, which psycopg sends separately from the SQL, so a visitor's input can
never become part of the query. The queries come from db/queries.sql (Week 2).
"""

# The freshness banner: the newest successful sync.
LATEST_SUCCESSFUL_SYNC = """
select max(finished_at) from sync_runs where status = %(status)s
"""

# The department dropdown: every department code and name.
DEPARTMENTS = """
select department_code, department_name
from departments
order by department_name
"""

# View 1 = Q1 in db/queries.sql (golden question Q01), plus the mentor's department:
# which faculty have more mentees than they said they could take (max_mentees)?
OVER_CAPACITY_MENTORS = """
select f.faculty_id,
       f.first_name || ' ' || f.last_name as faculty_name,
       f.department_code,
       f.willing_to_mentor,
       f.max_mentees,
       count(*) as current_mentees,
       count(*) - f.max_mentees as over_by
from faculty f
join mentor_assignments ma on ma.faculty_pk = f.faculty_pk
group by f.faculty_pk
having count(*) > f.max_mentees
order by over_by desc, f.faculty_id
"""

# Total faculty, for "X of 60 mentors are over capacity".
FACULTY_COUNT = """
select count(*) from faculty
"""

# View 2 = Q7 in db/queries.sql (golden question Q07), with two changes:
#   1. an optional department filter. When %(department)s is null, every department is shown.
#   2. a second suggestion, "best match if capacity is ignored": the same rules (willing, focuses
#      on the student's need; same program, then same department) but including mentors who are
#      already full, least overloaded first. Added 2026-12-07 because every mentor is currently
#      over capacity, so the first suggestion is blank for everyone.
#   3. the student's athlete status. Added 2026-12-07 after real use (docs/usage_log.md): the
#      committee wants open spots to go to non-athletes first, since athletes are mentored by
#      their coaches. The page lists non-athletes first; the order is done on the page, not here.
# Limitation (noted in Week 2): each student is matched on their own, so one mentor with
# 2 open spots can be suggested to many students.
SUGGESTED_MENTORS = """
with willing_mentors as (
    select f.faculty_pk, f.faculty_id,
           f.first_name || ' ' || f.last_name as mentor_name,
           f.department_code,
           f.max_mentees,
           count(ma.student_pk) as current_mentees,
           f.max_mentees - count(ma.student_pk) as open_spots
    from faculty f
    left join mentor_assignments ma on ma.faculty_pk = f.faculty_pk
    where f.willing_to_mentor
    group by f.faculty_pk
)
select s.student_id,
       s.first_name || ' ' || s.last_name as student_name,
       s.entry_term,
       s.department_code,
       s.mentoring_need,
       s.athlete,
       best.faculty_id as suggested_mentor_id,
       best.mentor_name as suggested_mentor,
       best.open_spots,
       best.reason,
       full_match.mentor_name as full_match_mentor,
       full_match.current_mentees || ' of ' || full_match.max_mentees as full_match_load,
       full_match.reason as full_match_reason
from students s
left join lateral (
    select wm.faculty_id, wm.mentor_name, wm.open_spots,
           case when fs.program_name is not null then 'same program'
                when wm.department_code = s.department_code then 'same department'
                else 'focus area only' end as reason
    from willing_mentors wm
    join faculty_focus_areas ffa
         on ffa.faculty_pk = wm.faculty_pk and ffa.focus_area = s.mentoring_need
    left join faculty_subjects fs
         on fs.faculty_pk = wm.faculty_pk and fs.program_name = s.program_name
    where wm.open_spots > 0
    order by (fs.program_name is not null) desc,
             (wm.department_code = s.department_code) desc,
             wm.open_spots desc
    limit 1
) best on true
left join lateral (
    select wm.mentor_name, wm.current_mentees, wm.max_mentees,
           case when fs.program_name is not null then 'same program'
                when wm.department_code = s.department_code then 'same department'
                else 'focus area only' end as reason
    from willing_mentors wm
    join faculty_focus_areas ffa
         on ffa.faculty_pk = wm.faculty_pk and ffa.focus_area = s.mentoring_need
    left join faculty_subjects fs
         on fs.faculty_pk = wm.faculty_pk and fs.program_name = s.program_name
    order by (fs.program_name is not null) desc,
             (wm.department_code = s.department_code) desc,
             wm.open_spots desc
    limit 1
) full_match on true
where not exists (select 1 from mentor_assignments ma where ma.student_pk = s.student_pk)
  and (%(department)s::text is null or s.department_code = %(department)s)
order by s.entry_term_start, s.student_id
"""
