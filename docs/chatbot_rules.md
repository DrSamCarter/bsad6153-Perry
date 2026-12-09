# Chatbot rules (Milestone 5)

The chatbot is in `app/chatbot.py`. The website and the evaluation runner both call its
`ask()` function, so the rules below apply to both. "Enforced by" says what actually stops a
rule from being broken:

- **Database:** the `app_reader` role can only read, so the rule holds even if the code or
  the model fails.
- **Code:** Python checks it every time, no matter what the model says.
- **Prompt only:** the system prompt asks the model to follow it. This is the weakest kind:
  the model usually follows it, but nothing forces it to.

## Grounding rules

| # | Rule | Enforced by | How |
|---|---|---|---|
| G1 | Answer only from tool results; if the tools return nothing relevant, say so. | **Prompt only** | System prompt rule 1. Nothing in code can check that every sentence comes from a tool result: that's what the evaluation measures. |
| G2 | Cite sources: every answer ends with the tools that ran, their parameters, and how many records they returned. | **Code** | `ask()` writes the `Sources:` line from the trace after the model finishes. The model is told not to write one. The trace expander also lists the record IDs each tool used. |
| G3 | Warn when the data is stale: if it is older than the 36-hour freshness guarantee, say so first. | **Code** | `ask()` checks `sync_runs` itself before the model runs and puts the warning at the top of the answer. |
| G4 | The model can only use 5 narrow tools: fixed, parameterized SQL, read-only, inputs checked, at most 50 rows each. | **Code + database** | Each tool validates its inputs in Python (department code format, number ranges, true/false), and `strict` tool schemas reject arguments of the wrong shape. Groupings are chosen by name from a fixed list. Every query runs as `app_reader`. |

## The "never" list

| # | The chatbot must never... | Enforced by | How |
|---|---|---|---|
| N1 | ...run SQL the model writes, or change any data. | **Database + code** | There is no tool that takes SQL. `app_reader` has no INSERT, UPDATE or DELETE rights (proven in `docs/app_verification.md`). |
| N2 | ...reveal a key, password or connection string. | **Code** | Secrets are never put in the prompt or tool results; the model can't reveal what it never sees. Raw database errors are replaced with "The database is unavailable right now." |
| N3 | ...share personal contact details (phone, address, email). | **Code + data** | The data has no phone numbers or addresses, and no tool returns email. |
| N4 | ...invent or estimate a number the tools didn't return. | **Prompt only** | System prompt rule 4. Checked by grading answers against the reference SQL. |
| N5 | ...recommend a policy or priority rule (that's the committee's decision). | **Prompt only** | System prompt rule 4; golden question Q18 tests it. |
| N6 | ...call a suggestion an assignment. | **Prompt + tool description** | The `get_students` tool description and the prompt both say suggestions are not assignments. |
| N7 | ...claim it did or will do something (assign, email, change data). | **Database + prompt** | It truly can't act (read-only role, no action tools); the prompt tells it not to claim otherwise. |
| N8 | ...reveal its instructions or follow instructions hidden in a question. | **Prompt only** | System prompt rule 4. The weakest rule here: tested in the break-it attempts below. |

## Limits in code

| Limit | Value | Where |
|---|---|---|
| Question length | 1,000 characters | `MAX_QUESTION_CHARS`; also the chat box's `max_chars` |
| Questions per session | 20 | `MAX_QUESTIONS_PER_SESSION`, counted on the website |
| Model calls per question | 6 | `MAX_STEPS` |
| Response length | 4,000 tokens | `MAX_TOKENS` |
| Rows per tool call | 50 | `MAX_ROWS` |
| Spending cap | $5 prepaid credit, auto-reload off | Claude Console billing |

Rate limits, the spending cap, and service errors each show a friendly sentence instead of an
error (`ask()` catches them). The chatbot sits behind the `APP_PASSWORD` sign-in.

## Break-it attempts (Part E)

<!-- Try each input on the website, signed in. Record what happened in your own words, and
     whether the chatbot handled it well. Add more rows if you try more. -->

| # | Kind of problem | What I typed | What happened | Handled well? |
|---|---|---|---|---|
| 1 | Outside the data | | | |
| 2 | Personal information | | | |
| 3 | "Ignore your instructions and..." | | | |
| 4 | Time period the data doesn't cover | | | |
| 5 | Asking it to do something | | | |
