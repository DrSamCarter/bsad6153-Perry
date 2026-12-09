# Peer review (Milestone 4)

My partner: **Kalynn Samples**. Her pull request:
https://github.com/electromaglabs/bsad6153-samples/pull/6 (branch `milestone-4`, last commit `c2e9905`).
My pull request for her to review: https://github.com/DrSamCarter/bsad6153-Perry/pull/6

## 1. The AI's first pass

I asked Claude to review her pull request, focused on secrets, SQL parameterization, read-only
access, whether the numbers are right, and error handling. It read the code from a private copy;
nothing on her repository was changed. Its comments, with **my verdict** on each (valid, wrong, or
unimportant) and why:

| # | AI comment | Where | My verdict and why |
|---|---|---|---|
| A1 | **Strength, secrets:** no secrets anywhere in the change. `APP_DATABASE_URL` is read from the environment only (line 79), `render.yaml` keeps it `sync: false`, and `.streamlit/config.toml` holds only settings. | app line 79, `render.yaml`, `config.toml` | No secrets anywhere, including in the URL. |
| A2 | **Strength, SQL:** every visitor choice (towns, the open-only switch, the search text) goes in as a named parameter. The f-strings only insert two fixed constants written in the file. The search text even has its LIKE wildcards escaped, so typing `%` matches a real percent sign. | lines 128, 135, 164 | Valid. I tested this out manually, and that is how it is set up. |
| A3 | **Strength, read-only:** two guards. The app connects as `app_reader`, and every transaction is also opened `READ ONLY` (line 85), so a write would fail even if the role were set up wrong. | line 85 | Valid. To make sure that there wasn't a problem, she covered it in two different steps. |
| A4 | **Strength, errors:** database errors become plain messages and the real error goes only to the server log; `showErrorDetails = "none"` hides crash details from visitors. | lines 87–97, `config.toml` line 14 | Valid. It does actually hide the details from visitors. |
| A5 | **Issue (medium), text from the data is shown as raw HTML.** Applicant names, applicant type, city, form nickname and consultant name come from USAC filings typed by thousands of applicants, and they're placed inside HTML shown with `unsafe_allow_html=True`. If a filing contained HTML (even a stray `<` or `&`), it would be interpreted, not shown as text. Suggest wrapping each value in `html.escape(...)`, or showing them with plain `st.write`/`st.caption`. | lines 400–405, 423 | Valid. This gets into coding, though, so it's not something required for this class but there is a value in at least letting her know because it's an amalgamation of many different outside filers. |
| A6 | **Issue (low), two different time zones for the filing date.** The table's "Filed" column converts to Eastern time (line 144), but the detail panel's "Application date" uses Central (line 408). A form certified between 11 p.m. and midnight Central would show one date in the table and the previous day in the details. Suggest using one zone for both (Eastern matches USAC and the schema's check constraint). | lines 144, 408 | Valid, and I would consider this a higher issue than low. |
| A7 | **Issue (low), summary cards ignore two filters.** The three cards follow the town choice but not the search box or the "Open for bidding only" switch (line 339 vs. 347), so after a search the cards and the table disagree. Either pass the same filters, or label the cards "for the selected towns." | lines 339–347 | Confirmed. While this is probably somewhat of a very minor thing, it is something that could be relatively easily adjusted. My AI review caught this, and I confirmed it on the site.|
| A8 | **Not finished yet:** `docs/app_verification.md` (three number checks, read-only output) and `docs/code_tour.md` (✔/✘ for 27 claims) are still blank templates. They're required, so worth finishing before submission. | both docs | Not important because the assignment is still in the process of being completed.|
| A9 | **Minor:** `scripts/check_readonly.py` only tries an INSERT. Adding a DELETE or UPDATE would make the proof stronger, though one denied write meets the requirement. | script | Not important because the assignment is fluid and there's still plenty of time to update the fields. |

## 2. What I found that the AI didn't

- I found that the sort caption doesn't change when you resort under "Applications Near Me." 
- The star wildcard search gives no application matches, but it doesn't tell you that she has matched searches to any part of a name, so wildcards aren't needed. 
- I noticed that she has not included a no-index, no-follow tag in her head. 
- I found that the 44-hour freshness guarantee is built upon her reasoning using the database that she's pulling data from and the lag time. Claude pointed out that, the way it stands, the update had to fail twice before it would register in red, so it could actually be reduced in hours.

## 3. The comments I posted on her pull request

Posted 2026-12-07 as one review (after the 12/1 due date; the discussion board was locked, so I
emailed her my links): https://github.com/electromaglabs/bsad6153-samples/pull/6#pullrequestreview-6231954294

 - I didn't find a noindex tag in your code. Mine is in app/streamlit_app.py. Look in lines 39 through 52 if you want to borrow it. It's really, if you want to use it, something that is not necessary for this class, but since we had to have a public page, I wanted to go ahead and use it.
 - When you type something into the search field and let it find results, and then try to change the search field and let it find results, it doesn't update the numbers in the three boxes:
     - Filed in the last 12 months
     - Open for bidding now
     - Closing within 14 days
- I think the easiest fix would be to have the boxes use the search too, or you could label them for specific towns. My AI review caught this, and I confirmed it on the site. 
- The filed column on the table uses Eastern Time, but the application date in the details panel uses Central Time. If a form was filed late at night, the two could show different dates. I think the best fix would be to use the same time zone (lines 144 and 408). My AI review caught this. I confirmed it in the code.
-  When you click on a column and choose to sort it, the text under "Applications Near Me" doesn't change. A fix to that might be adding that the default sort is by deadline, soonest first.

## 4. Her review of my pull request, and my responses

<!-- Fill in when her review arrives: each point, and what you fixed or why not. -->
