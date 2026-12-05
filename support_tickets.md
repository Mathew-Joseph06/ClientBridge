# ClientBridge - Support Tickets and Root-Cause Analysis

## Ticket 1: Intermittent GitHub API Rate Limiting

**Issue:** Dashboard requests occasionally receive rate-limit responses.

**Log evidence:** Structured API logs record simulated HTTP 429 responses, rate-limited outcomes, retry attempts, and subsequent successful requests.

**Root cause:** GitHub API rate limiting temporarily prevented requests from completing.

**Resolution:** The API client detects rate-limit responses, applies backoff, retries requests, and logs each attempt.

**Status:** Resolved through retry handling.

---

## Ticket 2: Developer Profile Temporarily Unavailable

**Issue:** The `torvalds` profile displays stale data instead of fresh information.

**Log evidence:** The logs contain `outage_simulation` events for `/users/torvalds`, followed by three HTTP 503 responses (attempts 1, 2, and 3).

**Root cause:** The configured outage simulator deliberately injected HTTP 503 responses for the selected username.

**Resolution:** The dashboard retains the last successfully fetched profile, displays its previous successful fetch timestamp, and marks the profile as STALE.

**Status:** Gracefully handled using cached data.

---

## Ticket 3: Tracked GitHub Username Not Found

**Issue:** One tracked profile fails to load.

**Log evidence:** The API log records an HTTP 404 response for `/users/clientbridge-user-does-not-exist-987654321987654321`.

**Root cause:** The configured username does not correspond to an available GitHub user.

**Resolution:** The dashboard marks the profile as Failed and continues displaying other successfully fetched profiles.

**Status:** Handled without interrupting the dashboard.

---

## Investigation Method

All three root causes were identified using structured entries in `app.log`. The investigation used timestamps, endpoint paths, HTTP status codes, attempt numbers, event names, and outcomes.

No assumptions about the causes were made beyond what the application logs established.