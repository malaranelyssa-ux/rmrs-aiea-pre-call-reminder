# AIEA Mastermind Cohort 1 Pre-Call Reminders — Runbook

Purpose: generate draft-only personalized SMS-style reminders for AIEA Mastermind Cohort 1 participants before the weekly mastermind call.

## Current approved standard

- Draft-only. Do **not** send SMS, WhatsApp, or any other message.
- Use `AIEA Mastermind Call` in every reminder.
- Format: `NAME - Antonio Centeno here. AIEA Mastermind Call today at 11AM CST. See you!`
- Include Zoom link at the bottom of every message
- Keep it simple — this is the first SMS contact for most participants

## Key assets

- Participant/output sheet: `https://docs.google.com/spreadsheets/d/13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8/edit`
- Sheet ID: `13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8`
- Notion database ID: `361d169a99de8023b8ebcca2ace4a278`
- Notion API key: set in `.env` as `NOTION_API_KEY` (never committed)
- Transcript Drive folder ID: `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub`
- Zoom: `https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1`

## Calendar guard

Always verify Antonio Google Calendar before writing drafts:
1. Find the next AIEA Mastermind event
2. Use `start.dateTime` as source of truth
3. Write drafts only when a call is scheduled for today
4. If no matching call, skip and report

## Data sources

1. Notion database — participants + phone numbers
2. Google Drive — last week's transcript for speaker context
3. Antonio Calendar — verify call time

## Draft generation steps

1. Verify Google Workspace auth
2. Pull participants from Notion (Name + Phone)
3. Read the sheet for existing data
4. Verify next call from Antonio Calendar
5. Download last week's transcript from Drive for speaker context
6. For each participant, generate a simple reminder draft
7. Write all updated cells back to the sheet
8. Verify: all drafts contain "AIEA Mastermind Call", correct time, Zoom link
9. Report to Elyssa

## Sheet columns

- A: Name
- B: Phone
- C: Source for Text Draft Context
- D: Latest Text Reminder Draft
- E: Send? (leave blank)
- F: Context Confidence
- G: Personalization Risk
- H: Generated At
- I: Needs Human Review Reason
- J: Previous Draft Check

## Safety rules

- Never send messages automatically
- Leave `Send?` blank
- Do not store Notion API key in agent files
- Treat phone numbers as sensitive
- Draft-only workflow
