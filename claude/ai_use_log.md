# AI use log

All four prompts went to Claude in the Claude desktop app, in one conversation with access to my `hw08` folder. None of them was run in Claude Code.

## Prompt 1: build the assignment (7 Dec)

**Prompt:** "The file in the folder are the instructions please help me complete the assignment while following those instructions"

Claude read the assignment, the Wildcat CSVs and my Assignment 6 and 7 folders. My ICE 13 project was not in those folders, so Claude rebuilt `load_tables()`, `build_monthly()` and the KPI functions from the assignment's description.

**What I used:** all the code, the tests, `spec.md`, `README.md`, the design map, the screenshots and the About page summary.

**What I changed:** I added my app URL to the README and deployed the app to Streamlit Community Cloud. *(Add any other edits you made.)*

**Errors Claude made, and what caught them:**

| Error | Caught by |
|---|---|
| Used `st.metric(delta_arrow=...)`, which crashes on Streamlit 1.50, the minimum version Claude had first put in `requirements.txt` | Running every page on Streamlit 1.50 |
| The Segment Detail axis read "$10G" instead of "$10B", and the tier table showed "$9647.6M" | Looking at the page screenshots |
| The 2022 chart axis read "$−200M"; the assignment wants the sign first, "-$200M" | Checking 2022, the year AUM fell |

## Prompt 2: the setup didn't work (7 Dec)

**Prompt:** "step one doesnt work"

**Claude's error:** the run instructions used `pip install` and `streamlit run` as bare commands. On my Windows computer those were not recognized. I caught it by running them.

**What I used:** Claude's fix: run everything through Python (`py -m pip install -r requirements.txt pytest`, `py -m pytest -q`, `py -m streamlit run streamlit_app.py`), from the `hw08` folder, with `python` if `py` is not found.

**What I changed:** nothing in the code; I used the new commands.

## Prompt 3: what is left (9 Dec)

**Prompt:** "The app has been published, what else must I do"

**What I used:** Claude's checklist: test the app in an incognito window, run the review, finish this log, edit the summary, put `hw08/` in `mis3060-bi-ai`, and submit both URLs.

**Claude's error:** none. Claude also pointed out that my app URL starts with `appapppy`, which can mean the wrong main file. *(Say whether you checked it, and what you found.)*

## Prompt 4: code review (9 Dec)

**Prompt:** "Can you review the code and fill in the AI log for me?"

Claude reviewed the whole `hw08/` folder for balances vs. flows, caching, empty states and deployment readiness. It ran checks over every year × tier × region and wrote the findings table in `README.md` (Review findings).

**Claude's error, caught by the review:** in the code Claude wrote on 7 Dec, the Advisor scorecard flagged the exact fee gap but showed it rounded. Amanda Dudley's 2024 gap is +1.993 bps, so the page showed "+2.0 bps" next to "In line". The check compared every displayed gap with its flag and found 4 mismatches (2022 and 2024).

**What I used:** the fix in `fee_flag()`, the new test (16 tests now pass), and the findings table.

**What I changed:** I kept the fix, so the headline is now "9 of 25 advisors", not 8. *(Say when you re-pushed the app.)*
