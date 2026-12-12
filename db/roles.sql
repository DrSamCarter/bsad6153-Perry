-- db/roles.sql: who may do what in the database.
--
-- NEVER PUT A PASSWORD IN THIS FILE. It is committed to a public GitHub repository.
-- Create each role here without a password, then set the password separately
-- in the Supabase SQL editor (and nowhere in the repository):
--
--     alter role app_reader with password '...long random password...';
--
-- Then put the role's Session pooler connection string in .env as APP_DATABASE_URL.
-- With the pooler, the user name is app_reader.<project-ref>.
--
-- Safe to run more than once: the role is only created if it doesn't exist yet,
-- and granting a privilege that's already granted changes nothing. Rerun this file
-- whenever a grant line is added.


-- ---------------------------------------------------------------------------
-- app_reader (Week 3): read-only role for the golden-question checker (Week 3),
-- the website (Week 4), and the chatbot (Week 5). It can read the data tables
-- and nothing else: no insert, update, delete, or creating tables.
-- ---------------------------------------------------------------------------
do $$
begin
    if not exists (select from pg_roles where rolname = 'app_reader') then
        create role app_reader login;
    end if;
end
$$;

grant usage on schema public to app_reader;

-- Every table is listed by name, so a table added later is NOT readable until
-- it gets its own line here.
grant select on
    departments,
    programs,
    mentoring_focus_areas,
    faculty,
    students,
    faculty_focus_areas,
    faculty_subjects,
    mentor_assignments
to app_reader;

-- Week 3, Part C: the sync log. app_reader may read it (the website shows "last updated",
-- the chatbot warns when data is stale), but only the sync, as postgres, may write to it.
grant select on sync_runs to app_reader;


-- ---------------------------------------------------------------------------
-- agent_writer (Week 6): the agent's own role (app/agent.py, AGENT_DATABASE_URL).
-- It can read the data, record its own runs, and create proposals. It can't change
-- any data table, and it can't approve a proposal: it may insert only run_id,
-- content and evidence, so every proposal starts as 'pending', and it has no
-- UPDATE on agent_proposals at all. Set its password in the SQL editor:
--
--     alter role agent_writer with password '...long random password...';
-- ---------------------------------------------------------------------------
do $$
begin
    if not exists (select from pg_roles where rolname = 'agent_writer') then
        create role agent_writer login;
    end if;
end
$$;

grant usage on schema public to agent_writer;

grant select on
    departments,
    programs,
    mentoring_focus_areas,
    faculty,
    students,
    faculty_focus_areas,
    faculty_subjects,
    mentor_assignments,
    sync_runs,
    agent_runs,
    agent_proposals
to agent_writer;

-- Its run log: start a run, then update it with the trace, totals and status.
grant insert, update on agent_runs to agent_writer;

-- Proposals: only these three columns. status, reviewed_at and reviewer_note
-- take their defaults (pending, null, null), so the agent can't insert an
-- already-accepted proposal.
grant insert (run_id, content, evidence) on agent_proposals to agent_writer;


-- ---------------------------------------------------------------------------
-- Week 6: app_reader may see the agent's work, and its ONE write: the reviewer in
-- the app accepts or rejects a proposal, which touches only the review columns.
-- It still can't change a proposal's content or evidence, or any data table.
-- ---------------------------------------------------------------------------
grant select on agent_runs, agent_proposals to app_reader;
grant update (status, reviewed_at, reviewer_note) on agent_proposals to app_reader;


-- ---------------------------------------------------------------------------
-- Week 6: close Supabase's default door. Supabase automatically grants its
-- built-in web roles (anon, authenticated) full access to every new table in
-- public, and its public API key is not a secret. Without this, anyone with that
-- key could, for example, mark a proposal 'accepted' through Supabase's web API.
-- This app never uses those roles (it connects only as app_reader, agent_writer,
-- and postgres for the sync), so they get nothing. Row Level Security was not
-- turned on instead: with no policies it would also block app_reader and
-- agent_writer.
-- ---------------------------------------------------------------------------
revoke all on
    departments,
    programs,
    mentoring_focus_areas,
    faculty,
    students,
    faculty_focus_areas,
    faculty_subjects,
    mentor_assignments,
    sync_runs,
    agent_runs,
    agent_proposals
from anon, authenticated;
