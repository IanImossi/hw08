# AI use log

## Prompt 1: build the assignment (Claude desktop app, 7 Dec 2026)

**Prompt:** "The file in the folder are the instructions please help me complete the assignment while following those instructions"

Claude had the assignment file, the Wildcat CSVs, and my Assignment 6 and 7 folders. The ICE 13 project was not in those folders, so Claude rebuilt `load_tables()`, `build_monthly()` and the KPI functions from the assignment's description.

**What I used:** Claude drafted all the code, the tests, `spec.md`, `README.md` and the About page summary.

**What I changed:** TODO: list your own edits (the summary, thresholds, wording, layout).

**Errors Claude made, and what caught them:**

| Error | Caught by |
|---|---|
| Used `delta_arrow`, which crashes on Streamlit 1.50, the minimum version Claude had put in `requirements.txt` | Running every page on Streamlit 1.50 |
| The Segment Detail axis read "$10G" instead of "$10B", and the tier table showed "$9647.6M" | Looking at the page screenshots |
| The 2022 chart axis read "$−200M"; the assignment wants the sign first | Checking 2022, the year AUM fell |

## Prompts 2 to 4: TODO

The assignment needs at least four prompts, and only one has been run. Run these, or your own, and fill in the results. Log only what actually happened.

### Prompt 2: Claude Code review (required, Part F.2)

> Review the whole hw08/ folder against HW08_Streamlit_Multipage_App.md. Check: AUM and client counts are treated as balances and never summed across months; fees and flows are summed; caching; empty states on every page; readiness for Streamlit Community Cloud. List findings by severity. Do not change any files.

- What I used:
- What I changed:
- Error Claude made, and how I caught it:
- Findings (at least three), each with fix / won't fix and the reason:

### Prompt 3: understand the code

> Explain growth_split() and weighted_alpha() in wildcat/metrics.py line by line. Why does growth_split need every year of data, and what would go wrong if I averaged alpha instead of dividing alpha_num by alpha_den?

- What I used:
- What I changed:
- Error Claude made, and how I caught it:

### Prompt 4: edit the summary

> Here are my verified 2024 numbers and the draft in app_pages/about_summary.md. I want to change [your point]. Suggest a revision of 120 to 150 words that uses only these numbers.

- What I used:
- What I changed:
- Error Claude made, and how I caught it:
