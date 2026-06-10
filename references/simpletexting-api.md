# SimpleTexting API Connection Notes

Last updated: 2026-06-03 after live API exploration session.

## Critical discovery: real app domain and API path

The SimpleTexting SPA is served from **`app2.simpletexting.com`** (not `app.simpletexting.com`).
`app.simpletexting.com/login` 308-redirects to `app2.simpletexting.com/login` (sometimes with a 404).

The internal REST API is at **`app2.simpletexting.com/rest/*`** (not `/api/*`).
The `/api/*` prefix is caught by nginx and served the SPA HTML — all those 308s/200s were the SPA, not the API.

## Auth: session cookies, not API-key-based

The `/rest/*` API uses **session-based authentication** via two cookies set after email+password login:

### Required cookies

| Cookie | Domain | Path | HttpOnly | Secure | Format |
|--------|--------|------|----------|--------|--------|
| `st-auth-access` | `.simpletexting.com` | `/` | ✓ | ✓ | RS512-signed JWT |
| `st-auth-refresh` | `.simpletexting.com` | `/auth-rest` | ✓ | ✓ | UUID v4 string |

Both must be sent together: `Cookie: st-auth-access=<JWT>; st-auth-refresh=<uuid>`

The JWT payload contains: `owner`, `standUrl`, `iss` (\"st-auth\"), `tenantId`, `userId`, `jti`, `authHash`, `username`, `exp`, `twoFAConfirmed`, `rememberMe`.

### CSRF protection

After authenticating with cookies, most `/rest/*` endpoints return **HTTP 403 `ERR_CSRF_TOKEN_MISSING`**. The CSRF mechanism uses:

1. A dedicated endpoint: **`PUT /rest/csrf-token`** (found via JS: `${He.AppRest}/csrf-token`)
2. The response contains a CSRF token `{"id": "<token>"}` 
3. That token is sent as header **`X-CSRF-Token: <token>`** on subsequent requests

The SPA's axios config also uses `xsrfCookieName: "XSRF-TOKEN"` and `xsrfHeaderName: "X-XSRF-TOKEN"` as fallback.

The JS code explicitly mentions `skipCsrfCheck:!0` on the token-rotation and auth endpoints — only the `/rest/*` business endpoints enforce CSRF.

### Token rotation (fully working)

Endpoint: **`POST /auth-rest/rotate-tokens`** — skips CSRF check.

Send both cookies, get back:
```json
{"accessTokenExpiresAt":1780500335154,"twoFAConfirmed":false,"refreshTokenExpiresAt":1788276275147}
```
Plus `Set-Cookie` headers with new `st-auth-access` and `st-auth-refresh`.

**Critical timing detail:** The access JWT expires in **60 seconds** (not 1 hour). The `Max-Age: 60` in the Set-Cookie confirms this. This means:
- By the time a human copies cookies and pastes them, the access token is already expired
- Any automation MUST call `rotate-tokens` immediately to get a fresh pair
- The refresh token lasts 90 days (path `/auth-rest`, Secure + HttpOnly)

**Cookie pairing requirement:** The access and refresh tokens are paired. When rotation happens, the old pair is invalidated. You cannot use a new access token with an old refresh token (returns `WRONG_REFRESH_TOKEN`). Always extract both from the same `Set-Cookie` response.

### Successful auth flow (verified end-to-end)

```
1. GET fresh cookie pair from browser session
   (st-auth-access JWT + st-auth-refresh UUID)

2. POST /auth-rest/rotate-tokens  → 200 + new cookies
   (skip CSRF, extend session)

3. PUT /rest/csrf-token  → 200  {"id": "<csrf>"}
   (get CSRF token for business endpoints)

4. GET/POST /rest/* with:
   Cookie: st-auth-access=<new>; st-auth-refresh=<new>
   X-CSRF-Token: <csrf>
```

Steps 2-3-4 must execute within 60 seconds or the access token expires again. The Python script at `scripts/simpletexting_api_client.py` handles this in one sequence.

### What doesn't work

The API key from **Settings → API Keys** does NOT work as a Bearer token, Basic auth, X-API-Key header, or query parameter on any `/rest/*` endpoint. All return HTTP 401. The Settings API key is likely for Zapier/Workato integrations only.

## Full endpoint map (extracted from JS bundles)

The SPA's JS bundle `AuthModule-*.js` contains all endpoint definitions.
Find them at `https://app2.simpletexting.com/assets/` — the filenames have content hashes (e.g., `AuthModule-u8VgwsVV.js`).

### How to extract endpoints

```bash
# Fetch the auth module and extract all REST URLs
curl -s "https://app2.simpletexting.com/assets/AuthModule-*.js" \
  | grep -oP 'url:"/rest/[^"]*"' | sort -u
```

### Key endpoint categories (non-exhaustive)

**Messaging / Campaigns:**
- `/rest/campaign` — campaigns (messaging campaigns)
- `/rest/campaign/archive`
- `/rest/campaign/calculate-summary`
- `/rest/campaign/validate`
- `/rest/message/assistant/generate-phrases`
- `/rest/message/assistant/rephrase`
- `/rest/message/assistant/accept-terms`

**Inbox / Conversations:**
- `/rest/inbox/conversations/list`
- `/rest/inbox/conversation/unread/count`
- `/rest/inbox/conversations/scheduled-messages-count`
- `/rest/inbox/settings`
- `/rest/inbox/settings/contact-panel`

**Subscribers:**
- `/rest/subscribers` — subscriber CRUD
- `/rest/subscribers/counters`
- `/rest/subscribers/export-key`
- `/rest/subscribers/opt-in`
- `/rest/subscribers/opt-out-from-groups`
- `/rest/subscribers/delete-by-filter`
- `/rest/subscribers/imports`

**Lists:**
- `/rest/lists`
- `/rest/lists/by-filter`
- `/rest/lists/merge`
- `/rest/lists/export-key`

**Segments:**
- `/rest/segments`
- `/rest/segments/by-filter`
- `/rest/segments/export-key`

**Keywords / Short codes:**
- `/rest/keywords-new`
- `/rest/keywords-new/by-filter`

**Phone numbers:**
- `/rest/tenant-phones`
- `/rest/tenant-phones/current`
- `/rest/tenant/tenant-phones`
- `/rest/tenant/tenant-phones/local`
- `/rest/tenant/tenant-phones/tollfree`

**Account / Tenant:**
- `/rest/tenant`
- `/rest/tenant-general-info`
- `/rest/tenant/groups`
- `/rest/user`
- `/rest/user-settings`
- `/rest/company-info`
- `/rest/common/info`
- `/rest/feature-toggles`

**Billing:**
- `/rest/billing`
- `/rest/billing/history`
- `/rest/billing/payment-method`
- `/rest/billing/plans/subscriptions`

**Templates:**
- `/rest/templates`

**Webforms:**
- `/rest/webforms`

**Apps (Text2Vote, Text2Win, Data Collection, etc.):**
- `/rest/apps/text2vote`
- `/rest/apps/text2win`
- `/rest/apps/data-collection`
- `/rest/apps/birthday-text`
- `/rest/apps/group-text-from-phone`
- `/rest/apps/poll-subscribers`

**Custom fields:**
- `/rest/custom-fields`
- `/rest/custom-fields/default`

**Shortener (link shortening):**
- `/rest/shortener-settings`
- `/rest/shortener-settings/custom-domain`

**Integrations:**
- `/rest/workato/auth-token` — Workato integration
- `/rest/mailchimp/settings` — Mailchimp

**DNS note:** `api.simpletexting.com` does NOT resolve (NXDOMAIN). `api-app.simpletexting.com` also NXDOMAIN.
Only `app.simpletexting.com`, `app2.simpletexting.com`, and `tp.simpletexting.net` resolve (all to 209.151.166.37).
`tp.simpletexting.net` returns `false` on `/` and 404s on all API paths — it's in the CSP as a connect-src but doesn't serve the REST API.

## Reverse-engineering technique

When you need to find endpoints for a SaaS app behind a SPA:

1. Navigate to the app in a browser (`app2.simpletexting.com`)
2. Open DevTools → Sources tab → look for JS bundles under `assets/`
3. **Key bundles to search:**
   - Any file named `endpoints-*.js` — contains endpoint definitions directly
   - `AuthModule-*.js` — contains the axios instance + all endpoint definitions (largest bundle, most valuable)
   - `index-*.js` — top-level routes, lazy-loaded chunk references
   - `Settings-*.js`, `Nav*.js` — feature-specific endpoints
4. Search the bundle content for `url:"/rest/` or `url:\`/rest/` or `/rest/`
5. Sort + dedupe to get the full API surface
6. Test endpoints with the auth mechanism the SPA uses (session cookie, not API key)

This technique works for any SPA that bundles its endpoint definitions into static JS assets.

## JS bundle discovery via console

If you can open the browser but the JS bundle filenames change (content hashes), use the console:

```javascript
// Get all loaded JS bundle URLs
performance.getEntriesByType('resource')
  .filter(e => e.name.includes('/assets/') && e.name.endsWith('.js'))
  .map(e => e.name)
```

This reveals the current bundle filenames with their content hashes (e.g., `AuthModule-u8VgwsVV.js`).

## Connection path (revised after live API exploration — 2026-06-03)

Goal: Elyssa reviews draft rows in Google Sheets, marks `Send? = Yes`, tells Hermes "send", and Hermes sends via SimpleTexting API directly.

### What works

1. **Cookie-based session auth** — the only viable auth path. API keys from Settings don't work on `/rest/*`.
2. **Token rotation** — `POST /auth-rest/rotate-tokens` keeps the session alive indefinitely if called within 60s.
3. **CSRF via dedicated endpoint** — `PUT /rest/csrf-token` + `X-CSRF-Token` header.

### What's needed to complete the automation

1. **Browser session initiation** — Login is blocked by ReCaptcha in headless mode. Elyssa must log in manually and share both cookies (`st-auth-access` + `st-auth-refresh`) once. After that, the Python script (`scripts/simpletexting_api_client.py`) can rotate tokens automatically.
2. **Message sending endpoint** — still needs discovery. Candidates: `POST /rest/campaign`, `POST /rest/inbox/conversations/list` (then send within a conversation). The next session should navigate the SPA with valid cookies to find the send-message network request.
3. **Google Sheets integration** — read `Send? = Yes` rows, send via API, write back status.

### Script

See `scripts/simpletexting_api_client.py` for the full token-rotation + CSRF + API-call flow.

## Guardrails (unchanged)

- Only send rows where `Send? = Yes`
- Skip opted-out contacts
- Only send `Safe` risk-labeled rows; hold `Review` rows
- Write back status for every attempted send
- Antonio does nothing
