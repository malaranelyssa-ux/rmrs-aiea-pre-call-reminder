# AIEA Mastermind Pre-Call SMS Reminder Agent

Sends personalized text reminders to **AI Execution Accelerator Cohort 1** participants using Notion participant data + SimpleTexting API. Draft-only workflow — writes SMS drafts to Google Sheets for human approval before any sending occurs.

---

## Table of Contents

1. [What This Agent Does](#what-this-agent-does)
2. [Why It's Simpler Than HWP/10K](#why-its-simpler-than-hwp10k)
3. [Architecture & Data Flow](#architecture--data-flow)
4. [SMS Format](#sms-format)
5. [Google Sheet Layout](#google-sheet-layout)
6. [Prerequisites](#prerequisites)
7. [Step-by-Step Setup](#step-by-step-setup)
8. [Scheduling (Cron)](#scheduling-cron)
9. [Current Status](#current-status)
10. [Troubleshooting](#troubleshooting)
11. [Safety & Guardrails](#safety--guardrails)
12. [Repository Files](#repository-files)
13. [Key Assets Reference](#key-assets-reference)

---

## What This Agent Does

The AIEA Mastermind Pre-Call Reminder Agent automates the drafting of personalized SMS reminders to Cohort 1 participants ahead of the weekly AIEA Mastermind call. Each week it:

1. **Pulls participant data** — queries the Notion database for participant names and phone numbers.
2. **Checks the calendar** — verifies Antonio's Google Calendar for the next AIEA Mastermind call's exact `start.dateTime`.
3. **Gathers context** — downloads last week's call transcript (VTT) from Google Drive to understand which participants were active speakers.
4. **Generates draft messages** — produces a simple, professional reminder for each participant.
5. **Writes to Google Sheets** — populates a shared Google Sheet with drafts, context confidence ratings, and risk assessments.
6. **Reports to Elyssa** — summarizes what was generated for human review.

**Crucially, this agent NEVER sends SMS messages automatically.** All messages are drafts that require explicit human approval (setting `Send? = Yes` in the sheet) before any sending occurs.

### The Call

- **Program:** AI Execution Accelerator — Mastermind Cohort 1
- **Day:** Saturdays (typically)
- **Time:** 11:00 AM CST
- **Zoom:** `https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1`

---

## Why It's Simpler Than HWP/10K

The AIEA pre-call agent is intentionally the simplest of the three RMRS pre-call reminder agents. Here's how it compares:

| Aspect | AIEA | HWP / 10K Club |
|--------|------|----------------|
| **SMS relationship** | First contact — no prior SMS history with participants | Ongoing relationship — participants have received previous texts |
| **Message tone** | Formal introduction: "Antonio Centeno here. AIEA Mastermind Call..." | Casual, familiar: "Hey [Name], [Program] Live Call today..." |
| **Personalization** | Minimal — just the participant's name + standard template | Deeper — uses call transcript context, attendance history |
| **Data sources** | 3 sources (Notion, Drive, Calendar) | 4+ sources (Notion, Drive, Calendar, Skool, prior drafts) |
| **Draft complexity** | One-size-fits-all template with name substitution | Personalized based on recent call participation, questions asked |
| **Review burden** | Very low — almost all drafts are "Safe" confidence | Higher — context-dependent personalization means more "Review" rows |
| **Sheets columns** | 10 columns (A–J) | 10 columns (same structure, richer content) |
| **Skool integration** | Not used (AIEA is not a Skool community) | Used for DM/feed context |

**Bottom line:** AIEA reminders are straightforward "hello + reminder" messages because this is the first SMS contact for most Cohort 1 participants. The agent focuses on correctness (right name, right time, right link) rather than deep personalization.

---

## Architecture & Data Flow

```
┌─────────────────┐
│  Notion Database │  Participants + phone numbers
│   (361d169a...)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Google Drive    │────▶│   Agent Logic    │◀────│ Antonio Calendar │
│  (transcripts)   │     │  (Hermes Agent)  │     │  (call time)     │
└─────────────────┘     └────────┬─────────┘     └─────────────────┘
                                 │
                                 │ Writes drafts
                                 ▼
                        ┌─────────────────┐
                        │  Google Sheet    │
                        │  (AIEA output)   │
                        └────────┬────────┘
                                 │
                                 │ Elyssa reviews + marks Send?=Yes
                                 ▼
                        ┌─────────────────┐
                        │  SimpleTexting   │  (future — NOT automatic)
                        │  API / Zapier    │
                        └─────────────────┘
```

### Detailed Data Flow

1. **Notion → Participant List**
   - Query database `361d169a99de8023b8ebcca2ace4a278`
   - Extract `Name` (title property) and `Phone` (phone_number type property)
   - API version: `Notion-Version: 2022-06-28`
   - **Source of truth** for who gets a reminder and what number to use.

2. **Google Calendar → Call Time Verification**
   - Check Antonio's Google Calendar for the next "AIEA Mastermind" event
   - Use `start.dateTime` as the authoritative call time
   - **Guard:** If no call is scheduled for today, skip draft generation entirely.
   - If the call time differs from the expected 11:00 AM CST, use the calendar's actual time in the draft.

3. **Google Drive → Transcript Context**
   - Download last week's Mastermind call transcript (VTT file) from Drive folder `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub`
   - Scan transcript for speaker names to identify active participants
   - Use this to populate `Source for Text Draft Context` and `Context Confidence`

4. **Draft Generation → Google Sheet**
   - For each participant: generate a reminder using the approved template
   - Populate all 10 sheet columns (A–J)
   - Write ALL rows in a single batch update for efficiency
   - Verify: every draft contains "AIEA Mastermind Call", correct time, and Zoom link

5. **Human Review → (Future) Send**
   - Elyssa reviews the Google Sheet
   - Marks approved rows with `Send? = Yes`
   - (Future) Zapier or SimpleTexting API sends only `Send? = Yes` rows
   - Antonio does NOTHING in this workflow — fully team-operated

---

## SMS Format

### Approved Draft Template

```
NAME - Antonio Centeno here. AIEA Mastermind Call today at 11AM CST. See you!

Join the call here: https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1
```

### Design Decisions

| Element | Rationale |
|---------|-----------|
| **Full name intro** | "Antonio Centeno" not "Antonio" — formal first impression since this is the first SMS most participants receive |
| **"AIEA Mastermind Call"** | Full program name every time — builds recognition with Cohort 1, no ambiguity about which call |
| **"Join the call here:"** | Explicit call-to-action phrase — clearer than just dropping a bare URL for first-time SMS recipients |
| **Time format** | "11AM CST" — consistent, readable, matches calendar event |
| **Casual but professional** | "See you!" is warm but not overly familiar for a first contact |
| **Zoom link separate** | Link on its own line so it's easy to tap on mobile |

### What Must Be in Every Draft

- ✅ Participant's first name at the start
- ✅ "Antonio Centeno here" — sender identification
- ✅ "AIEA Mastermind Call" — program identification
- ✅ Correct time from Antonio's calendar
- ✅ Zoom link at the bottom
- ✅ Draft is ~2 SMS segments (under 320 characters)

---

## Google Sheet Layout

### Output Spreadsheet

- **URL:** `https://docs.google.com/spreadsheets/d/13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8/edit`
- **Sheet ID:** `13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8`

### Column Reference (A–J)

| Col | Header | Description | Source |
|-----|--------|-------------|--------|
| **A** | Name | Participant's full or first name | Notion `Name` property |
| **B** | Phone | Participant's phone number | Notion `Phone` property (phone_number type) |
| **C** | Source for Text Draft Context | What data informed the draft (e.g., "Last week's transcript — spoke about X") | Google Drive transcript analysis |
| **D** | Latest Text Reminder Draft | The generated SMS text ready for review | Agent-generated |
| **E** | Send? | Approval flag — **always leave blank** (draft-only; Elyssa marks `Yes` to approve) | Human (Elyssa) |
| **F** | Context Confidence | How much context informed the draft: `High` (active speaker in transcript) or `Low` (minimal or no transcript presence) | Transcript analysis |
| **G** | Personalization Risk | Safety rating: `Safe` (standard template, no sensitive content) or `Review` (needs human check) | Agent assessment |
| **H** | Generated At | UTC timestamp of draft generation | System |
| **I** | Needs Human Review Reason | Why a row was flagged `Review` — blank for `Safe` rows | Agent-generated (if applicable) |
| **J** | Previous Draft Check | Diff/notes comparing to prior week's draft (useful after multiple runs) | Agent-generated |

---

## Prerequisites

### Required Services & Access

| Service | What You Need | Setup Guide |
|---------|---------------|-------------|
| **Python 3.10+** | Runtime for agent scripts | `python3 --version` |
| **Google Cloud Project** | Sheets API + Drive API + Calendar API enabled; service account or OAuth credentials | [Google Cloud Console](https://console.cloud.google.com) |
| **Google Sheets API** | Read/write access to the AIEA output spreadsheet | Enable in GCP → APIs & Services |
| **Google Drive API** | Read access to the AIEA transcript folder | Enable in GCP → APIs & Services |
| **Google Calendar API** | Read access to Antonio's calendar | Enable in GCP → APIs & Services |
| **Notion API** | Internal integration with read access to the AIEA participants database | [Notion Integrations](https://www.notion.so/my-integrations) |
| **SimpleTexting** | Account for future SMS sending (not used in draft phase) | [SimpleTexting](https://simpletexting.com) |
| **pip packages** | `requests`, `google-auth`, `google-api-python-client`, `google-auth-oauthlib`, `google-auth-httplib2` | `pip install -r requirements.txt` (create if needed) |

### Access Notes

- **Skool admin is NOT required** — AIEA Mastermind is not a Skool community. No Skool DMs, feed, or member data is used.
- **Notion API key** needs read access to the specific database `361d169a99de8023b8ebcca2ace4a278`. Create an internal integration, then "Add connections" to the database page.
- **Google service account** must be granted editor access to the AIEA output sheet and reader access to the Drive transcript folder.

---

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone <repo-url> /opt/data/repos/rmrs-aiea-pre-call-reminder
cd /opt/data/repos/rmrs-aiea-pre-call-reminder
```

### 2. Set Up Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests google-auth google-api-python-client google-auth-oauthlib google-auth-httplib2
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```env
# Required
NOTION_API_KEY=ntn_...            # From Notion Integrations page
GOOGLE_TOKEN_PATH=/path/to/service-account-key.json

# Pre-filled (can leave as-is)
NOTION_DATABASE_ID=361d169a99de8023b8ebcca2ace4a278
AIEA_SHEET_ID=13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8
AIEA_DRIVE_FOLDER_ID=1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub
ZOOM_LINK=https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1

# Future: SimpleTexting credentials for SMS sending
SIMPLETEXTING_ACCESS=
SIMPLETEXTING_REFRESH=
```

### 4. Set Up Google Cloud

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project (or use an existing one)
3. Enable APIs:
   - Google Sheets API
   - Google Drive API
   - Google Calendar API
4. Create a service account:
   - IAM & Admin → Service Accounts → Create Service Account
   - Assign roles: `Drive Reader`, `Sheets Editor`, `Calendar Reader` (or broader if needed)
   - Create a JSON key and download it
5. Set `GOOGLE_TOKEN_PATH` in `.env` to point to the downloaded JSON key file
6. **Share the Google Sheet** with the service account email (Editor access)
7. **Share the Drive folder** `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub` with the service account email (Reader access)
8. **Share Antonio's calendar** with the service account email (or ensure it has read access)

### 5. Set Up Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Create a new **Internal Integration**
3. Name it (e.g., "AIEA Pre-Call Agent")
4. Select the workspace containing the AIEA database
5. Copy the "Internal Integration Secret" → this is `NOTION_API_KEY`
6. Go to the AIEA database page in Notion
7. Click `...` → `Add connections` → select your integration
8. Verify: the integration can now query participant data from that database

### 6. (Future) Set Up SimpleTexting

When ready to move from draft-only to actual sending:

```bash
# Test the SimpleTexting API connection
python3 simpletexting_api_client.py <st-auth-access-JWT> <st-auth-refresh-UUID>

# Or with saved session:
# Save tokens to /opt/data/simpletexting_session.json as {"access":"...","refresh":"..."}
python3 simpletexting_api_client.py
```

See `references/simpletexting-api.md` for full API details and `references/simpletexting-sms-setup.md` for the production sending playbook.

### 7. Run a Manual Test

Verify that the agent can access all data sources:

```bash
python3 -c "
# Test Notion access
import os, requests
api_key = os.environ.get('NOTION_API_KEY')
db_id = '361d169a99de8023b8ebcca2ace4a278'
headers = {'Authorization': f'Bearer {api_key}', 'Notion-Version': '2022-06-28'}
resp = requests.post(f'https://api.notion.com/v1/databases/{db_id}/query', headers=headers)
print(f'Notion: {resp.status_code} — {len(resp.json().get(\"results\", []))} participants found')
"
```

### 8. Verify the Full Workflow

Run through the complete workflow as described in `RUNBOOK.md`:

1. Verify Google Workspace auth
2. Pull participants from Notion
3. Read the sheet for existing data
4. Verify next call from Antonio Calendar
5. Download last week's transcript from Drive
6. Generate reminder drafts
7. Write all updated cells back to sheet
8. Verify: all drafts contain "AIEA Mastermind Call", correct time, Zoom link
9. Report summary to Elyssa

---

## Scheduling (Cron)

### Current Status

**NOT YET SCHEDULED.** The agent is fully built and tested but has never been run on a cron timer.

### Recommended Schedule

AIEA Mastermind calls happen on **Saturdays at 11:00 AM CST**. Drafts should be generated **the day before** — typically **Fridays**.

Proposed crontab (runs Friday at 2:00 PM CST / 19:00 UTC):

```bash
# AIEA Mastermind Pre-Call Reminders — Fridays at 2:00 PM CST
0 19 * * 5 cd /opt/data/repos/rmrs-aiea-pre-call-reminder && .venv/bin/python3 generate_reminders.py >> /var/log/aiea-reminders.log 2>&1
```

### Before Enabling Cron

- [ ] Confirm the call is happening that Saturday (check Antonio's calendar)
- [ ] Verify all environment variables are set in `.env`
- [ ] Test with a dry run (write to a test sheet first)
- [ ] Ensure Elyssa knows the Friday schedule for review
- [ ] Set up monitoring/alerting for failures

### Cron Behavior

- **If a call is scheduled for tomorrow:** generate drafts, write to sheet, report.
- **If no call is found for tomorrow:** log "No AIEA Mastermind call scheduled — skipping" and exit cleanly.
- **On any error:** log the full traceback, do NOT write partial drafts, notify the operator.

---

## Current Status

| Aspect | Status |
|--------|--------|
| **Agent definition** | ✅ Complete (`agent.md`) |
| **Runbook** | ✅ Complete (`RUNBOOK.md`) |
| **Data sources configured** | ✅ Notion, Drive, Calendar all accessible |
| **Sheet structure** | ✅ 10 columns (A–J) defined |
| **Draft format** | ✅ Approved — "Antonio Centeno here. AIEA Mastermind Call..." |
| **Draft generation logic** | ✅ Ready |
| **SimpleTexting API client** | ✅ Working — token rotation, CSRF, endpoint discovery |
| **SMS sending** | ⏳ Future — draft-only until Elyssa approves production send |
| **Cron schedule** | ❌ **Not yet scheduled** — must be configured |
| **Production runs** | ❌ **Zero** — agent has never been cron'd |

**Bottom line:** The agent is ready for operation. The only remaining steps are: (1) set up the cron job, (2) run a final end-to-end dry run, and (3) when the team is ready, transition from draft-only to SimpleTexting-based sending.

---

## Troubleshooting

### Notion API returns 401 or 403

- **401:** The `NOTION_API_KEY` is invalid or expired. Regenerate from Notion Integrations.
- **403:** The integration is not connected to the database. Go to the database page → `...` → `Add connections` → select your integration.
- **404:** Wrong database ID. Verify `NOTION_DATABASE_ID` is `361d169a99de8023b8ebcca2ace4a278`.

### Notion returns 0 participants

- The database may have filters applied. The API respects saved views, so ensure the integration has access to the unfiltered database.
- Check that `Phone` property exists and is of type `phone_number`.

### Google Sheets API returns 403

- The service account doesn't have Editor access to the sheet. Share the sheet with the service account email.
- The Sheets API isn't enabled in the GCP project. Go to APIs & Services and enable it.

### Google Drive returns 404 for transcript folder

- The service account doesn't have access to the folder. Share folder `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub` with the service account email.
- The folder ID is wrong. Verify in `.env`.

### Google Calendar returns no events

- The service account doesn't have read access to Antonio's calendar. Share the calendar with the service account email.
- The calendar event title doesn't match the search phrase. Check `agent.md` for the exact event name pattern.

### SimpleTexting token rotation fails

- **`WRONG_REFRESH_TOKEN`:** The access and refresh tokens are from different sessions. Get a fresh pair from the browser.
- **Access token expired:** Access tokens expire in 60 seconds. Always rotate immediately after getting cookies.
- **403 `ERR_CSRF_TOKEN_MISSING`:** The CSRF token step was skipped. Ensure steps run in order: rotate → CSRF → API call.
- See `references/simpletexting-api.md` for full debugging guide.

### Drafts are missing the Zoom link or time

- The agent's verification step should catch this. If not, check that `ZOOM_LINK` is set in `.env` and the calendar event has a valid `start.dateTime`.

### "No call scheduled" on a Saturday when there IS a call

- The calendar event might not be visible to the service account. Check sharing settings.
- The event might be on a different calendar than expected. Verify which calendar the agent is querying.
- The event title might have changed. Update the search pattern in the agent logic.

---

## Safety & Guardrails

### Draft-Only Rule (Ironclad)

> **This workflow writes drafts to the sheet. Do NOT send SMS messages unless Elyssa explicitly approves sending.**

This is the single most important safety rule. Breaking it means sending unsolicited texts to participants.

### All Safety Rules

| Rule | Enforcement |
|------|-------------|
| **Never send automatically** | Agent has no SMS sending capability in draft mode |
| **Leave `Send?` blank** | Column E is always unset by the agent |
| **Do not store API keys in agent files** | All secrets in `.env` (gitignored) |
| **Treat phone numbers as sensitive** | Not logged, not committed, not shared |
| **Verify calendar before drafting** | Skip entirely if no call is scheduled |
| **Verify every draft** | Check for "AIEA Mastermind Call", time, Zoom link before writing |
| **Human approval required** | Only Elyssa (or designated team member) sets `Send? = Yes` |
| **Antonio does nothing** | Designed so Antonio has zero manual review/send/clicks |
| **SimpleTexting guardrails** (future) | Only send `Safe` rows, check opt-out status, write back status for every attempt |

### When Moving to Production Sending

Before enabling SimpleTexting-based sending:

1. Confirm opt-in/consent for all recipients
2. Complete SimpleTexting TCR registration
3. Use a dedicated RMRS sender number (not Antonio's personal phone)
4. Implement the approval workflow: Zapier triggers only on `Send? = Yes`
5. Add tracking columns: `SimpleTexting Contact ID`, `SMS Status`, `SMS Sent At`, `SMS Error`
6. Test internally with 2–3 RMRS numbers first
7. Controlled member test: 5–10 `Safe` rows before full scale

Full details in `references/simpletexting-sms-setup.md`.

---

## Repository Files

```
rmrs-aiea-pre-call-reminder/
├── README.md                          ← This file — comprehensive documentation
├── agent.md                           ← Agent definition, data sources, tone, workflow
├── RUNBOOK.md                         ← Step-by-step operational runbook
├── simpletexting_api_client.py        ← Python client for SimpleTexting token rotation + API
├── .env.example                       ← Environment variable template (no secrets)
├── .gitignore                         ← Git ignore rules
└── references/
    ├── setup.md                       ← Detailed setup notes for the AIEA agent
    ├── simpletexting-api.md           ← SimpleTexting API reverse-engineering notes
    └── simpletexting-sms-setup.md     ← Production SMS sending playbook
```

---

## Key Assets Reference

| Asset | Identifier | Link |
|-------|-----------|------|
| **Output Google Sheet** | `13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8` | [Open Sheet](https://docs.google.com/spreadsheets/d/13kNIqnhrdUi3EykHW_0iTubb10xCFev4DgEJlS1Fxv8/edit) |
| **Notion Database** | `361d169a99de8023b8ebcca2ace4a278` | [Open in Notion](https://app.notion.com/p/361d169a99de8023b8ebcca2ace4a278?v=361d169a99de80f2a534000c5a08e092) |
| **Drive Transcripts Folder** | `1OmA_FrCXjL4WHF4TYhmhhElqNNgwZaub` | AIEA Mastermind call transcripts |
| **Zoom Link** | — | `https://us02web.zoom.us/j/89944611421?pwd=jz2eDNK7F6Fakyf7anI3vfCwZLGfr1.1` |
| **SimpleTexting API** | `app2.simpletexting.com/rest/*` | Token rotation + CSRF auth (see `references/simpletexting-api.md`) |

---

## Related Agents

- **HWP Pre-Call Reminders** — More complex: uses Skool data, deeper personalization, ongoing SMS relationship
- **10K Club Pre-Call Reminders** — More complex: uses Skool data, deeper personalization, ongoing SMS relationship

These agents share the same sheet structure and draft-only philosophy but differ in data sources and personalization depth.

---

*Last updated: June 2026 — Agent ready, cron not yet scheduled.*
