# SimpleTexting sending setup for RMRS pre-call reminders

Use when moving HWP/10K/AI Execution Accelerator reminders from draft-only Google Sheets into team-owned SMS sending. This captures the approved direction that Antonio does **not** want reminder-related sending work.

## When to recommend SimpleTexting

Recommend SimpleTexting over Antonio-phone click-to-send when:

- Antonio should do zero manual review/click/send work.
- The team wants a non-developer business SMS tool with contact lists, custom fields, team inbox/replies, Zapier/integrations, and registration/compliance guidance.
- The immediate goal is reliable operational sending, not building/maintaining a custom SMS API service.

Twilio may be better later for a fully custom API system, but SimpleTexting is the first practical tool for RMRS because Elyssa needs time savings and team operability.

## Setup sequence

1. Create the SimpleTexting account under an RMRS-owned/shared login, not Antonio’s personal workflow.
2. Choose a sender number:
   - Prefer a local 10DLC number for a personal/community reminder feel.
   - Consider toll-free only if SimpleTexting advises it for throughput/use case.
   - Avoid porting Antonio’s personal number unless leadership deliberately accepts the operational risk.
3. Complete SimpleTexting/TCR registration before production sending. Prepare:
   - legal business name, website, industry, EIN/tax ID, address,
   - support email and support phone,
   - expected monthly volume,
   - messaging use case,
   - two sample messages,
   - opt-in/consent method.
4. Classify the use case accurately. For pre-call reminders, consider `customer care`, `account notifications`, or `community event reminders` if those are available/accurate; do not default to generic marketing unless SimpleTexting requires it.
5. Confirm consent for existing members before importing/sending at scale. Check the signup/checkout/onboarding terms or forms for SMS consent. Going forward, add explicit phone-number language such as: `By providing your phone number, you agree to receive SMS reminders about [Program] calls and community updates from Real Men Real Style. Message and data rates may apply. Reply STOP to opt out.` Use SimpleTexting’s exact recommended compliance wording if provided.
6. Create separate lists per program: `10K Club`, `HWP`, `AI Execution Accelerator`.
7. Import contacts only after cleaning phone numbers and excluding opted-out/unclear-consent rows. Include fields: phone, first name, last/full name, email, program, opt-in source/status/date, timezone if available.
8. Add tracking columns to the source sheet before sending:
   - `SimpleTexting Contact ID`
   - `SMS Provider`
   - `SMS Status`
   - `SMS Sent At`
   - `SMS Message ID`
   - `SMS Error`
   - `SMS Reply Status`
   - `Opt-out Status`
   - `Approved By`
   - `Approval Timestamp`
9. Start approval-based, not full auto-send:
   - Hermes writes drafts.
   - Elyssa/team marks `Send? = Yes` for approved rows.
   - Zapier or API sends only rows where `Send? = Yes` and contact is not opted out.
   - Antonio does nothing.
10. First test internally with 2–3 RMRS numbers. Verify arrival, sender identity, reply inbox, STOP opt-out behavior, and sheet status writeback.
11. Controlled member test: send only 5–10 low-risk `Safe` rows with clear consent. Avoid sensitive/personal/low-attendance re-engagement rows on the first member test.
12. Production: send Safe/approved rows, skip Review rows until checked, and write back `Sent`, `Failed`, `Skipped`, `Opted out`, or `Reply received`.

## Sample registration messages

Use sample messages that clearly identify RMRS and include opt-out language if SimpleTexting expects it:

```text
Hey {{First Name}} — this is RMRS with a quick reminder: your 10K Live Call is today at 5 CT. Bring the main business priority you want help with. Reply STOP to opt out.
```

```text
Hey {{First Name}}, reminder that the HWP Live Call is today at 10 CT. If there’s one thing you want feedback on, bring it with you. Reply STOP to opt out.
```

## Automation path

Preferred first version: Google Sheets → Zapier → SimpleTexting.

- Trigger: new/updated row in Google Sheets.
- Filter: `Send?` exactly equals `Yes`.
- Action: send SMS in SimpleTexting using `Phone` and `Latest Text Reminder Draft`.
- Follow-up action: update the same row with provider/status/sent timestamp/message ID/error.

Later version: SimpleTexting API direct from Hermes after API access is approved. The API path should preserve the same guardrails: approved rows only at first, opt-out/consent checks, safe-row auto-send only after quality is proven, and sheet writeback for every attempted send.

## Pitfalls

- Do not design a workflow where Antonio must open a sheet, click SMS links, or review/send reminders.
- Do not send to existing members at scale until opt-in/consent basis is reviewed.
- Do not import opted-out numbers.
- Do not auto-send sensitive/personal/low-confidence messages; keep those as Review.
- Do not claim legal compliance certainty; use SimpleTexting guidance and RMRS/legal judgment for final wording and registration choices.
