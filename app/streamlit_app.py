"""Faculty-student mentor groups: the public website (Milestones 4-6). Run it locally from the
project folder:

    streamlit run app/streamlit_app.py

Rules this file follows:
  * It connects ONLY as the read-only role (APP_DATABASE_URL), never as the owner, so it
    can't change any data. Its one write (Week 6) is accepting or rejecting an agent
    proposal, which the database allows only on the three review columns.
  * Every query is fixed text from app/queries.py; a visitor's choice goes in as a parameter.
  * Visitors never see a raw error: only a plain sentence.
  * Anything that spends money (the chatbot) or acts (the agent) sits behind the sign-in.
"""

import hmac
import os
from datetime import datetime, timezone

import psycopg
import streamlit as st
from dotenv import load_dotenv

import agent
import chatbot
import queries

# Locally, secrets come from .env. On Render they come from the service's environment settings.
load_dotenv()

# My Week 3 freshness guarantee: data older than this gets a visible warning.
FRESHNESS_HOURS = float(os.environ.get("FRESHNESS_HOURS", "36"))

# How long a query result is reused before the database is asked again. The sync runs every
# 12 hours, so one hour keeps the page at most an hour behind the database without
# querying it on every click. Errors are never cached.
CACHE_SECONDS = 3600

st.set_page_config(page_title="Mentor Groups (demo)", page_icon=":handshake:", layout="wide")

# Ask search engines not to list or follow this site. Streamlit builds the page itself and has
# no setting for the <head>, so this small script adds the robots tag to the head on load.
st.html(
    """<script>
    (function () {
      var doc = window.parent ? window.parent.document : document;
      if (!doc.querySelector('meta[name="robots"]')) {
        var m = doc.createElement("meta");
        m.name = "robots";
        m.content = "noindex, nofollow";
        doc.head.appendChild(m);
      }
    })();
    </script>""",
    unsafe_allow_javascript=True,
)


# ---------------------------------------------------------------- database access

class DataUnavailable(Exception):
    """Raised instead of a database error, so the page can show a plain message."""


@st.cache_data(ttl=CACHE_SECONDS, show_spinner=False)
def run_query(sql, params=None):
    """Run one fixed query as app_reader and return (column names, rows)."""
    with psycopg.connect(os.environ["APP_DATABASE_URL"], connect_timeout=10) as conn:
        cur = conn.execute(sql, params or {})
        columns = [c.name for c in cur.description]
        return columns, cur.fetchall()


def fetch(sql, params=None):
    """run_query, but any database problem becomes DataUnavailable (never shown raw)."""
    if not os.environ.get("APP_DATABASE_URL"):
        raise DataUnavailable("not configured")
    try:
        return run_query(sql, params)
    except psycopg.Error as exc:
        raise DataUnavailable(type(exc).__name__) from None


def as_records(columns, rows):
    return [dict(zip(columns, row)) for row in rows]


# ---------------------------------------------------------------- page sections

def fictional_data_notice():
    st.warning(
        "**Demonstration site for a student project.** Every person on this page, including "
        "every name, ID and email, is fictional, generated with Mockaroo. Only the department "
        "and program names are real. Nothing here describes real students or faculty.",
        icon=":material/info:",
    )


def freshness_banner():
    try:
        _, rows = fetch(queries.LATEST_SUCCESSFUL_SYNC, {"status": "success"})
    except DataUnavailable:
        st.warning("The data is unavailable right now. Please try again in a minute.")
        return
    finished_at = rows[0][0]
    if finished_at is None:
        st.warning("The data has never been synced successfully.")
        return
    hours_old = (datetime.now(timezone.utc) - finished_at).total_seconds() / 3600
    message = (f"Data last updated {finished_at:%Y-%m-%d %H:%M} UTC "
               f"({hours_old:.1f} hours ago). It refreshes about every 12 hours.")
    if hours_old > FRESHNESS_HOURS:
        st.error(f"This data may be out of date: it is older than {FRESHNESS_HOURS:.0f} hours. "
                 + message)
    else:
        st.success(message)


def over_capacity_view():
    st.header("1. Which mentors have more students than they said they could take?")
    st.write(
        "Each faculty member told us the most mentees they want (their **max mentees**). "
        "This lists everyone who has more than that, worst first."
    )
    try:
        columns, rows = fetch(queries.OVER_CAPACITY_MENTORS)
        _, total = fetch(queries.FACULTY_COUNT)
    except DataUnavailable:
        st.info("This view is unavailable right now. Please try again in a minute.")
        return
    total_faculty = total[0][0]
    if not rows:
        st.success(f"No mentor is over capacity (out of {total_faculty} faculty).")
        return
    records = as_records(columns, rows)
    extra = sum(r["over_by"] for r in records)
    st.metric("Mentors over capacity", f"{len(records)} of {total_faculty}",
              help="Faculty whose current mentees exceed their max mentees.")
    st.caption(f"Together they have {extra} more mentees than they agreed to. "
               "The current assignments are random (fake data), which is why so many are over.")
    st.dataframe(
        records,
        hide_index=True,
        column_config={
            "faculty_id": "Faculty ID",
            "faculty_name": "Mentor",
            "department_code": "Dept",
            "willing_to_mentor": st.column_config.CheckboxColumn("Willing to mentor?"),
            "max_mentees": "Max mentees",
            "current_mentees": "Current mentees",
            "over_by": "Over by",
        },
    )


def suggested_mentors_view():
    st.header("2. Who would be a good available mentor for each student still waiting?")
    st.write(
        "For each student without a mentor, the best **willing** mentor who still has an "
        "**open spot** and focuses on the student's mentoring need: same program first, then "
        "same department, then the most open spots. The last three columns show the best "
        "match if capacity is ignored: the same rules, but the mentor may already be full."
    )
    try:
        _, departments = fetch(queries.DEPARTMENTS)
    except DataUnavailable:
        st.info("This view is unavailable right now. Please try again in a minute.")
        return

    labels = {"All departments": None}
    labels.update({f"{name} ({code})": code for code, name in departments})
    choice = st.selectbox("Show waiting students in", list(labels))
    department = labels[choice]

    try:
        columns, rows = fetch(queries.SUGGESTED_MENTORS, {"department": department})
    except DataUnavailable:
        st.info("This view is unavailable right now. Please try again in a minute.")
        return
    if not rows:
        where = "in this department" if department else "right now"
        st.success(f"No students are waiting for a mentor {where}.")
        return

    records = as_records(columns, rows)
    no_match = sum(1 for r in records if r["suggested_mentor_id"] is None)
    non_athletes = sum(1 for r in records if not r["athlete"])
    col1, col2, col3 = st.columns(3)
    col1.metric("Students waiting", len(records))
    col2.metric("Non-athletes waiting", non_athletes)
    col3.metric("No matching mentors have availability", no_match)

    # Committee priority (added after real use, docs/usage_log.md): open spots go to
    # non-athletes first, because athletes get mentoring from their coaches. Athletes stay on
    # the list; they are only moved below the non-athletes. Python's sort keeps the existing
    # order (entry term, then student ID) within each group.
    if st.checkbox("List non-athletes first (committee priority)", value=True):
        records = sorted(records, key=lambda r: r["athlete"])
    st.info(
        "These are **suggestions, not assignments**. Nobody is assigned until the committee "
        "decides. Each student is matched on their own, so a mentor with only a few open spots "
        "may be suggested to more students than they can take.",
        icon=":material/lightbulb:",
    )
    student_cols = ["student_id", "student_name", "athlete", "entry_term", "department_code",
                    "mentoring_need"]
    open_spot_cols = ["suggested_mentor_id", "suggested_mentor", "open_spots", "reason"]
    full_match_cols = ["full_match_mentor", "full_match_load", "full_match_reason"]
    if no_match == len(records):
        # No matching mentor has an open spot for anyone: hide those empty columns.
        st.caption("No matching mentor has an open spot for any of these students, so only the "
                   "best match if capacity is ignored is shown.")
        column_order = student_cols + full_match_cols
    else:
        column_order = student_cols + open_spot_cols + full_match_cols
    st.dataframe(
        records,
        hide_index=True,
        column_order=column_order,
        column_config={
            "student_id": "Student ID",
            "student_name": "Student",
            "athlete": st.column_config.CheckboxColumn(
                "Athlete", help="On a college athletic team. Checked: athlete."),
            "entry_term": "Entry term",
            "department_code": "Dept",
            "mentoring_need": "Mentoring need",
            "suggested_mentor_id": "Mentor ID",
            "suggested_mentor": st.column_config.TextColumn(
                "Suggested mentor", help="Blank: no matching mentors have availability."),
            "open_spots": "Open spots",
            "reason": "Why this mentor",
            "full_match_mentor": st.column_config.TextColumn(
                "Best match if capacity is ignored",
                help="Same matching rules, but this mentor may already be full. "
                     "Blank: no willing mentor focuses on this need."),
            "full_match_load": st.column_config.TextColumn(
                "Their mentees now", help="Current mentees of their max mentees."),
            "full_match_reason": "Why that mentor",
        },
    )


def signed_in():
    """Simple password sign-in for the parts of the site that spend money or take actions.

    The password lives in the APP_PASSWORD environment variable, never in code. Share it
    with the instructors privately.
    """
    if st.session_state.get("signed_in"):
        return True
    expected = os.environ.get("APP_PASSWORD", "")
    if not expected:
        st.info("The assistant isn't available right now (no sign-in password is configured).")
        return False
    with st.form("sign_in"):
        attempt = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in"):
            # compare_digest avoids leaking information through timing differences.
            if hmac.compare_digest(attempt.encode(), expected.encode()):
                st.session_state["signed_in"] = True
                st.rerun()
            else:
                st.error("That password is incorrect.")
    return False


def show_trace(result):
    """The "show your work" expander: every step, tool call, row count, token and cost."""
    with st.expander("How this answer was made"):
        st.caption(
            f"Model {result['model']} · {result['seconds']} s · "
            f"{result['input_tokens']:,} input + {result['output_tokens']:,} output tokens · "
            f"about ${result['cost_usd']:.4f}"
        )
        if result["stale_warning"]:
            st.caption("The stale-data warning was added by the code's freshness check.")
        if not result["trace"]:
            st.write("No AI call was made.")
        for step in result["trace"]:
            st.markdown(
                f"**Step {step['step']}** · stop reason `{step['stop_reason']}` · "
                f"{step['input_tokens']:,}/{step['output_tokens']:,} tokens · "
                f"\\${step['cost_usd']:.4f} · {step['seconds']} s"
            )
            for call in step["tool_calls"]:
                outcome = f"error: {call['error']}" if call["error"] else f"{call['rows']} rows"
                st.code(f"{call['tool']}({call['arguments']}) -> {outcome}", language=None)
                ids = call.get("ids") or {}
                for name, values in ids.items():
                    if values:
                        shown = ", ".join(str(v) for v in values[:20])
                        more = f" … and {len(values) - 20} more" if len(values) > 20 else ""
                        st.caption(f"Records used ({name}): {shown}{more}")


def chatbot_section():
    st.subheader("Ask the data")
    st.caption(
        "Answers come only from this site's database, through five read-only tools. Each "
        "question is answered on its own (no memory of earlier questions). Every answer ends "
        "with its sources; open **How this answer was made** to see the trace."
    )
    history = st.session_state.setdefault("chat_history", [])
    for question, result in history:
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"):
            # Escape $ so Streamlit doesn't treat dollar amounts as math.
            st.markdown(result["answer"].replace("$", "\\$"))
            show_trace(result)

    asked = len(history)
    if asked >= chatbot.MAX_QUESTIONS_PER_SESSION:
        st.info(f"You've reached the limit of {chatbot.MAX_QUESTIONS_PER_SESSION} questions "
                "for this session. Sign out and back in to start a new session.")
        return
    st.caption(f"{chatbot.MAX_QUESTIONS_PER_SESSION - asked} questions left in this session.")
    question = st.chat_input("Ask about mentors, waiting students or capacity",
                             max_chars=chatbot.MAX_QUESTION_CHARS)
    if question:
        with st.spinner("Looking it up..."):
            result = chatbot.ask(question)
        history.append((question, result))
        st.rerun()


def _show_agent_trace(steps):
    """The run's full trace: what the agent said, every tool call, rows, tokens and cost."""
    for step in steps or []:
        if step.get("final"):
            st.caption(f"Finished: {step.get('status')}"
                       + (f" ({step['stop_reason']})" if step.get("stop_reason") else "")
                       + f" · proposals saved: {step.get('proposal_ids') or 'none'}")
            for r in step.get("rejections") or []:
                st.caption(f"Rejected by the code's evidence check: {r['reason']}")
            continue
        if step.get("limit_stop"):
            st.markdown(f"**Stopped by a limit in code:** {step['limit_stop']}")
            continue
        st.markdown(f"**Step {step['step']}** · `{step['stop_reason']}` · "
                    f"{step['input_tokens']:,}/{step['output_tokens']:,} tokens · "
                    f"\\${step['cost_usd']:.4f} · {step['seconds']} s")
        if step.get("model_text"):
            st.caption(step["model_text"].replace("$", "\\$"))
        for call in step.get("tool_calls") or []:
            outcome = call["error"] if call["error"] else f"{call['rows']} rows"
            st.code(f"{call['tool']}({call['arguments']}) -> {outcome}", language=None)


def _run_outcome_notice(result):
    """Say on screen WHY a run didn't finish normally (added 12/11: before this, a stopped run
    showed only a red "stopped" label, and the reason was buried in the run's trace)."""
    status = result.get("status")
    if status not in ("stopped", "failed") or not result.get("stop_reason"):
        return None
    saved = len(result.get("proposal_ids") or [])
    if saved:
        kept = (f"The {saved} proposal{'s' if saved != 1 else ''} it saved before that "
                f"{'are' if saved != 1 else 'is'} below for review.")
    else:
        kept = "It saved no proposals."
    if status == "stopped":
        return f"The agent stopped early: {result['stop_reason']}. {kept}"
    return f"The agent couldn't finish: {result['stop_reason']}. {kept} You can try again later."


def agent_section():
    st.subheader("Agent: propose overflow mentor groups")
    st.caption(
        "Every willing mentor is already over the number of mentees they offered. The agent "
        "proposes overflow groups instead: up to about 60 waiting students who share one "
        "mentoring need, led by three willing co-mentors whose focus matches. It can only "
        "propose; nothing changes until you accept a proposal below. (Demo data.)")
    try:
        departments = as_records(*fetch(queries.DEPARTMENTS))
    except DataUnavailable:
        departments = []
    codes = [""] + sorted(r["department_code"] for r in departments)
    with st.form("run_agent"):
        department = st.selectbox(
            "Students waiting in", codes,
            format_func=lambda c: "All departments" if not c else c)
        size = st.number_input("Maximum group size", min_value=agent.GROUP_SIZE_RANGE[0],
                               max_value=agent.GROUP_SIZE_RANGE[1],
                               value=agent.DEFAULT_GROUP_SIZE, step=5)
        note = st.text_area("Note for this run (optional)", max_chars=agent.MAX_NOTE_CHARS)
        start = st.form_submit_button("Run agent")
    if start:
        with st.status("The agent is working...", expanded=True) as box:
            result = agent.run_agent(department or None, int(size), note,
                                     on_step=lambda text: box.write(text))
            label = (f"Run {result.get('run_id', '')} {result['status']}: "
                     f"{len(result.get('proposal_ids') or [])} proposal(s), "
                     f"about ${result.get('cost_usd', 0):.2f}")
            box.update(label=label, state="complete" if result["ok"] else "error",
                       expanded=False)
        notice = _run_outcome_notice(result)
        if notice:
            st.warning(notice.replace("$", "\\$"))
        if result.get("summary"):
            st.markdown(result["summary"].replace("$", "\\$"))
        elif result.get("message"):
            st.warning(result["message"])

    try:
        proposals = agent.list_proposals()
        runs = agent.list_runs()
    except (chatbot.DataUnavailable, psycopg.Error):
        st.info("The agent's proposals are unavailable right now.")
        return

    st.markdown("**Proposals** (pending first)")
    if not proposals:
        st.caption("No proposals yet. Run the agent above.")
    for p in proposals:
        ev = p["evidence"] or {}
        title = (f"#{p['proposal_id']} · {p['status']} · {ev.get('focus_area', '')} "
                 f"(part {ev.get('part', '?')}) · {len(ev.get('student_ids', []))} students")
        with st.expander(title, expanded=p["status"] == "pending"):
            st.markdown(p["content"].replace("$", "\\$"))
            st.caption("Evidence (checked by the code before saving): co-mentors "
                       + ", ".join(f"{m['name']} (ID {m['faculty_id']})"
                                   for m in ev.get("co_mentors", []))
                       + f"; students {ev.get('student_ids')}; sync run {ev.get('sync_run_id')}; "
                       + f"from agent run {p['run_id']}.")
            if p["status"] == "pending":
                review_note = st.text_input("Reviewer note", key=f"note_{p['proposal_id']}")
                accept, reject = st.columns(2)
                decision = None
                if accept.button("Accept", key=f"accept_{p['proposal_id']}"):
                    decision = "accepted"
                if reject.button("Reject", key=f"reject_{p['proposal_id']}"):
                    decision = "rejected"
                if decision:
                    try:
                        agent.review_proposal(p["proposal_id"], decision, review_note)
                    except psycopg.Error:
                        st.error("That review couldn't be saved. Please try again.")
                    else:
                        st.rerun()
            else:
                st.caption(f"{p['status'].capitalize()} {p['reviewed_at']:%Y-%m-%d %H:%M} UTC"
                           + (f": {p['reviewer_note']}" if p["reviewer_note"] else ""))

    st.markdown("**Recent agent runs**")
    for r in runs:
        with st.expander(f"Run {r['run_id']} · {r['status']} · {r['started_at']:%Y-%m-%d %H:%M} "
                         f"UTC · \\${float(r['cost_usd']):.4f}"):
            st.caption(r["goal"])
            _show_agent_trace(r["steps"])


def about_section():
    with st.expander("About this site", expanded=False):
        st.markdown(
            "- **What it is:** a student project for BSAD 6153 AI Implementations at Newman "
            "University, built to help a faculty-student mentor-group committee decide what "
            "information to collect from faculty who want to mentor.\n"
            "- **The data:** all people are fictional, generated with "
            "[Mockaroo](https://www.mockaroo.com/) (credited, though its terms don't require "
            "it). Department and program names are the college's real, public ones.\n"
            "- **How fresh it is:** a scheduled job adds new students and changes existing ones "
            "about every 12 hours. The banner at the top shows the last update; it turns into a "
            f"warning if the data is more than {FRESHNESS_HOURS:.0f} hours old.\n"
            "- **Read-only:** the site can only read the database, never change it.\n"
            "- **Slow first load:** the site runs on Render's free tier, which sleeps when "
            "nobody is using it, so the first visit can take about a minute to wake up."
        )


# ---------------------------------------------------------------- the page

st.title("Faculty-Student Mentor Groups")
st.caption("Who is over capacity, and who could mentor the students still waiting?")
fictional_data_notice()
freshness_banner()

over_capacity_view()
st.divider()
suggested_mentors_view()
st.divider()

st.header("Assistant")
if signed_in():
    if st.button("Sign out"):
        st.session_state["signed_in"] = False
        st.session_state["chat_history"] = []
        st.rerun()
    chatbot_section()
    st.divider()
    agent_section()

about_section()
