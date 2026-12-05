# ClientBridge

ClientBridge is a Python GitHub API client with a command-line interface and a config-driven Streamlit dashboard for monitoring GitHub profiles and public repositories.

This project was built as part of the SkillMe Forward Deployed Engineer internship tasks:

- Week 1: Wrapping a Third-Party API
- Week 2: Config-Driven Dashboard for a Client
- Week 3: Edge Cases, Support Scenarios and Logging

**GitHub Repository:** https://github.com/Mathew-Joseph06/ClientBridge

## Features

### GitHub API Integration

- Retrieve GitHub user profiles and public repositories through a reusable `ApiClient` class.
- Handle network errors, timeouts, HTTP errors and invalid JSON.
- Retry temporary network failures, server errors and rate limits.
- Respect GitHub retry timing headers when available.
- Raise a custom `ApiClientError` with readable messages.
- Support optional GitHub token authentication.

### Streamlit Dashboard

- Monitor multiple GitHub profiles using `config.json`.
- Display public repository counts, followers and locations.
- Refresh dashboard data manually.
- Display individual profile errors without interrupting other requests.
- Show the last-updated timestamp.
- Retain previously fetched data when a profile temporarily becomes unavailable.

### Resilience and Diagnostics

- Structured JSON logging using Python's `logging` module.
- Record API request duration, endpoint, HTTP status, retry attempt and outcome.
- Simulate API rate limits and partial outages for testing.
- Retry rate-limited and temporary server-error responses.
- Display stale cached data when a profile request fails.
- Validate configuration values, including duplicate usernames and invalid refresh intervals.
- Provide a Diagnostics section with API health checks, profile status, last successful fetch and recent error counts.
- Document support investigations and root-cause analysis using application logs.

## Technology

- Python
- Requests
- python-dotenv
- Streamlit
- GitHub REST API
- Python logging
- unittest

## GitHub API and Authentication

ClientBridge uses the GitHub REST API:

https://docs.github.com/en/rest

The application retrieves:

- User profile: `GET /users/{username}`
- Public repositories: `GET /users/{username}/repos`

A GitHub token is not required to retrieve public profile and repository information. Unauthenticated requests are subject to GitHub API rate limits.

For more information:

https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

An optional GitHub token can be configured to authenticate requests and increase the available API rate limit.

## Project Structure

```text
ClientBridge/
├── api_client.py
├── app.py
├── cli.py
├── config.json
├── config_loader.py
├── logging_config.py
├── support_tickets.md
├── tests/
│   ├── test_api_client.py
│   └── test_config_loader.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup

### 1. Clone the repository

```powershell
git clone https://github.com/Mathew-Joseph06/ClientBridge.git
cd ClientBridge
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Environment Configuration

A GitHub token is optional.

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_token_here
```

Never commit your actual `.env` file or expose your token in source code, screenshots or public posts.

### Resilience Testing Environment Variables

The following optional environment variables allow you to test failure scenarios:

| Variable | Purpose | Example |
|---|---|---|
| `SIMULATE_RATE_LIMIT` | Enable simulated rate-limit responses | `true` |
| `RATE_LIMIT_SIMULATION_PERCENT` | Percentage chance of simulated rate limiting | `30` |
| `SIMULATE_OUTAGE_USERNAME` | Username whose requests should simulate an outage | `torvalds` |

Example:

```env
SIMULATE_RATE_LIMIT=true
RATE_LIMIT_SIMULATION_PERCENT=30
SIMULATE_OUTAGE_USERNAME=torvalds
```

These settings are intended for testing resilience. Remove them or disable the simulations during normal usage.

## Run the CLI

From the project root:

```powershell
python cli.py
```

Enter a GitHub username when prompted. The application retrieves and displays the user's profile and public repositories.

Example username:

```text
octocat
```

## Run the Streamlit Dashboard

From the project root:

```powershell
streamlit run app.py
```

The dashboard loads its settings from `config.json`.

You can:

- View configured GitHub users.
- See profile information, public repository counts, followers and locations.
- Refresh data using the **Refresh data** button.
- View the last-updated timestamp.
- Identify failed and stale profile requests.
- Run an API health check in the Diagnostics section.

The dashboard normally runs at:

`http://localhost:8501`

## Dashboard Configuration

The dashboard is driven by `config.json`.

Example:

```json
{
  "client_name": "OpenSource Insights",
  "dashboard_title": "GitHub Developer Monitor",
  "tracked_users": [
    "octocat",
    "torvalds"
  ],
  "show_location": true,
  "show_followers": true,
  "refresh_interval_seconds": 300
}
```

Configuration fields:

- `client_name`: Name of the fictional client.
- `dashboard_title`: Dashboard title.
- `tracked_users`: GitHub usernames to monitor.
- `show_location`: Whether to display users' locations.
- `show_followers`: Whether to display follower counts.
- `refresh_interval_seconds`: Configured refresh interval preference.

The configuration loader validates:

- Required configuration keys.
- Valid data types for configuration values.
- Non-empty tracked usernames.
- Duplicate usernames, including case-insensitive duplicates.
- Boolean display preferences.
- An integer refresh interval between 30 and 86400 seconds.

Currently, dashboard data is refreshed manually. The refresh interval is a configuration preference and is not yet used for automatic periodic refresh.

## Week 3: Resilience, Logging and Diagnostics

Week 3 focused on making ClientBridge more resilient to third-party API failures and improving troubleshooting.

### Structured Logging

ClientBridge uses Python's built-in `logging` module and a custom JSON formatter.

Application logs are written to:

```text
app.log
```

Each JSON log entry can include:

- `timestamp`: UTC timestamp.
- `level`: Log severity.
- `logger`: Logger name.
- `message`: Human-readable event description.
- `event`: Event category.
- `endpoint`: Requested API endpoint.
- `attempt`: Retry attempt number.
- `duration_ms`: Request duration in milliseconds.
- `status_code`: HTTP response status.
- `outcome`: Success, error or rate-limited result.

Additional fields are included when relevant.

Example:

```json
{
  "timestamp": "2026-12-04T18:34:46.970617+00:00",
  "level": "WARNING",
  "logger": "clientbridge",
  "message": "API request error",
  "event": "api_request",
  "endpoint": "/users/torvalds",
  "attempt": 1,
  "duration_ms": 0.1,
  "status_code": 503,
  "outcome": "error"
}
```

### Rate-Limit Simulation

Rate-limit simulation introduces temporary HTTP 429 responses to test the API client's retry and backoff behaviour.

The client records each attempt, applies retry delays and continues processing after temporary failures.

### Partial Outage Simulation

A selected GitHub username can be configured to simulate repeated HTTP 503 responses.

When a profile request fails:

- Previously fetched profile information is retained in the dashboard session.
- The profile is marked as `STALE`.
- Its last successful fetch timestamp is preserved.
- The dashboard displays a warning instead of crashing.

Profiles without previously cached data are displayed as `Failed`.

### Diagnostics

The dashboard includes a Diagnostics section with:

- GitHub API reachability checks.
- Current status of tracked profiles.
- Last successful fetch timestamp for each profile.
- Recent errors from the latest dashboard refresh.

This helps investigate third-party API failures without relying only on the dashboard's visible error messages.

### Configuration Validation

Additional validation prevents duplicate usernames, unsupported data types and out-of-range refresh interval values from entering the dashboard configuration.

### Support Ticket Investigations

Three fictional client support scenarios were investigated using structured application logs:

1. Intermittent GitHub API rate limiting.
2. Temporary unavailability of a developer profile.
3. Invalid tracked GitHub username.

The evidence and root-cause analysis are documented in `support_tickets.md`.

## Run Automated Tests

Run the test suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

The tests use mocked HTTP responses, so most tests do not require an internet connection or send requests to GitHub.

The test suite covers API responses, input validation, HTTP errors, invalid JSON, network failures, retry behaviour, rate limits and configuration validation.

## Error Handling

ClientBridge raises `ApiClientError` for errors such as:

- Empty GitHub username.
- HTTP errors, including user-not-found responses.
- Network connection failures.
- Request timeouts.
- Invalid JSON responses.
- Exhausted retry attempts.
- GitHub API rate limits.

The CLI displays readable error messages instead of unhandled tracebacks.

The dashboard handles errors independently for each tracked profile, allowing other users' data to remain available.

## Limitations

- The CLI and dashboard currently focus on GitHub profile information and public repository counts.
- Repository results in the CLI use the API's default pagination; the CLI does not currently fetch every page for users with many repositories.
- Dashboard data requires manual refresh; automatic periodic refresh is not implemented.
- Cached profile data is held in the dashboard session and is not persistent across application restarts.

## Author

Built by Mathew Joseph as a learning project for the SkillMe Forward Deployed Engineer internship.