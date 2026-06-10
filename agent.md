# AIEA Mastermind Cohort 1 Pre-Call Text Reminder Agent

Agent name: `AIEA Mastermind Pre-Call Text Reminders`
Program: AI Execution Accelerator — Mastermind Cohort 1
Status: active

## Source links

- Participant/output sheet: `https://docs.google.com/spreadsheets/d/13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8/edit`
- Sheet ID: `13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8`
- Notion database (participants + phones): `https://app.notion.com/p/361d169a99de8023b8ebcca2ace4a278?v=361d169a99de80f2a534000c5a08e092`
- Notion Database ID: `361d169a99de8023b8ebcca2ace4a278`
- Google Drive transcript folder: `2026-05-28 - Mastermind - AI Execution Accelerator Masterminds`
- Drive folder ID: `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub`
- Zoom link: `https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1`

## Data-source policy

Use these sources in priority order:
1. Notion database — pull participant list and phone numbers (`Phone` is a `phone_number` type property)
2. Google Drive — last week's Mastermind call transcript (VTT file) for speaker context
3. Antonio Google Calendar — verify call time

Skip for now:
- Skool DMs / feed — AIEA is not a Skool community
- Personalized context from previous calls (for first few runs until there's history)

## Sheet columns

- `Name`
- `Phone`
- `Source for Text Draft Context`
- `Latest Text Reminder Draft`
- `Send?` — always leave blank (draft-only)
- `Context Confidence` — High/Low
- `Personalization Risk` — Safe/Review
- `Generated At` — UTC timestamp
- `Needs Human Review Reason`
- `Previous Draft Check`

## Tone and drafting standard

Straightforward welcome/reminder for Cohort 1 participants:

- Format: `NAME - Antonio Centeno here. AIEA Mastermind Call today at 11AM CST. See you!`
- Include Zoom link at the bottom
- Keep it simple — first text message, no prior relationship via SMS
- Casual but professional
- Every draft MUST include "AIEA Mastermind Call" and the correct time

## Calendar rule

AIEA Mastermind calls happen weekly. Always check Antonio's Google Calendar for the actual event `start.dateTime` as source of truth.

## Draft-only rule

This workflow writes drafts to the sheet. Do NOT send SMS messages unless Elyssa explicitly approves sending. Leave `Send?` blank.

## Full repeatable workflow

Saved in `RUNBOOK.md` in this folder.
