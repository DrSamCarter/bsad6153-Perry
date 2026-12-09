# App verification (Milestone 4)

Three numbers the website shows, each checked against the database directly in the Supabase SQL
editor. The checking queries are written separately from the app's own SQL (`app/queries.py`), so a
mistake in the app's query can't hide by being repeated here.

The app caches results for one hour and the data syncs about every 12 hours, so each check records
the time it was done.

## Check 1: mentors over capacity (View 1)

- **On the page:** 60 of 60, read 2026-12-07 about 21:25 UTC
- **In Supabase:**

```sql
select count(*) as over_capacity,
       (select count(*) from faculty) as all_faculty
from (
    select f.faculty_pk
    from faculty f
    join mentor_assignments ma on ma.faculty_pk = f.faculty_pk
    group by f.faculty_pk
    having count(*) > f.max_mentees
) over;
```

- **Result:** over_capacity = 60, all_faculty = 60
- **Match?** Yes, it was 60 overcapacity and 60 all faculty, meaning that every faculty member who had volunteered is overcapacity, including some who never even volunteered. 

## Check 2: Cassey Bance's load (View 2, "Their mentees now")

- **On the page:** 19 of 2 (19 current mentees, max 2), read 2026-12-07 about 21:25 UTC
- **In Supabase:**

```sql
select f.faculty_id, f.first_name, f.last_name, f.max_mentees,
       count(ma.student_pk) as current_mentees
from faculty f
left join mentor_assignments ma on ma.faculty_pk = f.faculty_pk
where f.first_name = 'Cassey' and f.last_name = 'Bance'
group by f.faculty_pk;
```

- **Result:** Cassey Bance, max_mentees = 2, current_mentees = 19 (the query lists max first)
- **Match?** Yes, because both show 19 assigned mentees, but a maximum of 2 requested by the mentor. 

## Check 3: students waiting for a mentor (View 2, "All departments")

- **On the page:** 280, read 2026-12-07 about 21:25 UTC
- **In Supabase:**

```sql
select count(*) as students_waiting
from students s
where not exists (
    select 1 from mentor_assignments ma where ma.student_pk = s.student_pk
);
```

- **Result:** students_waiting = 280
- **Match?** Yes, confirmed. In both instances, the number resulting was 280. 

## Read-only check

The website connects with `APP_DATABASE_URL`, the `app_reader` role. Run on 2026-12-07 with that
same connection string:

```
python scripts/check_roles.py

Connected as database user: app_reader

-- SELECT should work
select count(*) from students;
OK: 1450 rows
[ok] as expected

-- DELETE should fail
delete from students where student_id = 1;
ERROR: permission denied for table students
[ok] as expected

-- INSERT should fail
insert into departments (department_code, department_name, students_only) values ('TEST', 'Permission test', false);
ERROR: permission denied for table departments
[ok] as expected

3 of 3 checks behaved as expected.
```

<!-- After deploying: repeat with the connection string saved in Render's settings, to show the
     deployed app's credentials are the read-only ones. -->
