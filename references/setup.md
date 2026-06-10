# AIEA Mastermind Cohort 1 — Pre-Call Reminders

Agent location: `/opt/data/community-management-agents/pre-call-text-reminders/aiea-mastermind/`

## Overview

Pre-call reminder workflow for the AI Execution Accelerator Mastermind (Cohort 1). Simpler than 10K Club/HWP — first SMS contact for participants, basic reminder format.

## Key assets

- **Sheet:** `https://docs.google.com/spreadsheets/d/13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8/edit`
- **Sheet ID:** `13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8`
- **Notion Database ID:** `361d169a99de8023b8ebcca2ace4a278` (participants + phone numbers)
- **Notion API key:** in `/opt/data/dashboard/antonio-executive-dashboard/.env` as `NOTION_API_KEY`
- **Drive folder ID:** `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub` (AIEA Mastermind transcripts)
- **Zoom:** `https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1`

## Data sources

1. **Notion** — Pull participant list and phone numbers. The `Phone` property is `phone_number` type. Query database `361d169a99de8023b8ebcca2ace4a278` with `Notion-Version: 2022-06-28`.
2. **Google Drive** — Download last week's Mastermind call transcript (VTT) for speaker context.
3. **Antonio Calendar** — Verify call time from `start.dateTime`.

## Draft format

```
NAME - Antonio Centeno here. AIEA Mastermind Call today at 11AM CST. See you!

Join the call here: https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1
```

- Simple reminder — first SMS contact, no prior relationship via text
- Include correct time and Zoom link
- Leave `Send?` blank (draft-only)

## Sheet columns

A: Name | B: Phone | C: Source for Text Draft Context | D: Latest Text Reminder Draft | E: Send? | F: Context Confidence | G: Personalization Risk | H: Generated At | I: Needs Human Review Reason | J: Previous Draft Check

## Workflow

1. Verify Google Workspace auth (`setup.py --check`)
2. Pull participants from Notion (Name + Phone via database query)
3. Read the sheet for existing data
4. Verify call time from Antonio Calendar
5. Download last week's transcript from Drive for speaker context
6. Generate reminder drafts for all participants
7. Write all values in batch to sheet
8. Verify: all drafts contain "AIEA Mastermind Call", correct time, Zoom link
9. Report summary to Elyssa
