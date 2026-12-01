# ClientBridge

ClientBridge is a Python GitHub API client that includes a command-line interface and a config-driven Streamlit dashboard for monitoring GitHub profiles and public repositories.

This project was built as part of the SkillMe Forward Deployed Engineer internship tasks: **Wrapping a Third-Party API** and **Config-Driven Dashboard for a Client**.

**GitHub Repository:** https://github.com/Mathew-Joseph06/ClientBridge

## Features

- Retrieve GitHub user profiles and public repositories through a reusable `ApiClient` class
- Handle network errors, timeouts, HTTP errors, and invalid JSON
- Retry temporary network failures, server errors, and rate limits
- Respect GitHub's retry timing headers when available
- Raise a custom `ApiClientError` with readable messages
- Run requests through a command-line interface
- Display GitHub profile information in a config-driven Streamlit dashboard
- Configure tracked GitHub users and dashboard display preferences using `config.json`
- Validate configuration and report missing or invalid settings
- Refresh dashboard data manually
- Display individual user errors without preventing other users' data from appearing
- Show the last-updated timestamp
- Automated tests using Python's `unittest` and mocked HTTP responses

## Technology

- Python
- Requests
- python-dotenv
- Streamlit
- GitHub REST API
- unittest

## GitHub API and authentication

ClientBridge uses the GitHub REST API:

https://docs.github.com/en/rest

The application retrieves:

- User profile: `GET /users/{username}`
- Public repositories: `GET /users/{username}/repos`

A GitHub token is **not required** to retrieve public profile and repository information. Unauthenticated requests are subject to GitHub's API rate limits.

For information about rate limits, see:

https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api

An optional GitHub token can be configured to authenticate requests and increase the available API rate limit.

## Project structure

```text
ClientBridge/
├── api_client.py
├── cli.py
├── app.py
├── config.json
├── config_loader.py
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

## Environment configuration

A GitHub token is optional for this project.

Create a `.env` file in the project root if you want to use an authenticated request:

```env
GITHUB_TOKEN=your_github_token_here
```

To create a token, visit GitHub Settings → Developer settings → Personal access tokens.

Never commit your actual `.env` file or expose your token in source code, screenshots, or public posts.

The `.env` file is excluded by `.gitignore` and is not included in the repository.

## Run the CLI

From the project root, run:

```powershell
python cli.py
```

Enter a GitHub username when prompted. The application retrieves and displays the user's profile and public repositories.

Example username:

```text
octocat
```

## Run the Streamlit dashboard

From the project root, run:

```powershell
streamlit run app.py
```

The dashboard loads its settings from `config.json` and uses the `ApiClient` to retrieve GitHub profile information for the configured users.

You can:

- View the configured GitHub users
- See profile details such as public repositories, followers, and location
- Refresh the data using the **Refresh data** button
- View the last-updated timestamp
- See an error for an individual user while other users' results remain visible

## Dashboard configuration

The dashboard is driven by `config.json`. You can add or remove GitHub usernames and change display preferences without modifying the application code.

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

- `client_name`: Name of the imagined client
- `dashboard_title`: Title displayed on the dashboard
- `tracked_users`: GitHub usernames to monitor
- `show_location`: Whether to display users' locations
- `show_followers`: Whether to display follower counts
- `refresh_interval_seconds`: Configured refresh interval preference

The configuration loader validates required fields and reports clear errors for missing or invalid settings.

Currently, dashboard data is refreshed manually using the **Refresh data** button. The `refresh_interval_seconds` setting is included as a configurable preference but is not yet used for automatic periodic refresh.

## Run automated tests

Run the test suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

The tests use mocked HTTP responses, so most tests do not require an internet connection or send requests to GitHub.

The test suite covers successful responses, input validation, HTTP errors, invalid JSON, network failures, retry behavior, rate limits, recovery after temporary failures, and configuration validation.

## Error handling

ClientBridge raises `ApiClientError` for errors such as:

- Empty GitHub username
- HTTP errors, including a user not found
- Network connection failures
- Request timeouts
- Invalid JSON responses
- Exhausted retry attempts
- GitHub API rate limits

The CLI catches `ApiClientError` and displays a readable error message instead of an unhandled traceback.

In the dashboard, errors are displayed for the affected user while the remaining users' results continue to render.

## Limitations

- The CLI and dashboard currently focus on GitHub profile information and public repository counts.
- Repository results in the CLI use the API's default pagination; the CLI does not currently fetch every page for users with many repositories.
- Dashboard data requires manual refresh; automatic periodic refresh is not implemented.
- Response caching has not been implemented.

## Author

Built by Mathew Joseph as a learning project for the SkillMe Forward Deployed Engineer internship.

## Week 2: Config-Driven Dashboard

ClientBridge now includes a Streamlit dashboard that displays live GitHub developer profile information using the existing `ApiClient`.

## Client scenario

OpenSource Insights is a fictional team that monitors public GitHub profiles of open-source developers. The team uses this dashboard to track selected developers' public repository counts, follower counts, and locations. The tracked usernames and display preferences are managed through a configuration file so the team can update the dashboard without changing the application code.

### Features

- Displays GitHub usernames, names, public repository counts, followers, and locations
- Loads tracked users from `config.json`
- Allows manual refresh of live profile data
- Displays the last-updated timestamp
- Handles individual profile errors without stopping the dashboard
- Validates configuration and reports missing required keys

### Configuration

The dashboard reads `config.json` from the project root.

Example:

```json
{
  "client_name": "OpenSource Insights",
  "dashboard_title": "GitHub Developer Monitor",
  "tracked_users": [
    "octocat",
    "torvalds",
    "clientbridge-user-does-not-exist-987654321987654321"
  ],
  "show_location": true,
  "show_followers": true,
  "refresh_interval_seconds": 300
}
```

To track another developer, add their GitHub username to the `tracked_users` list. Remove a username to stop tracking that profile. Save the file and click **Refresh data** in the dashboard.

The `show_location` and `show_followers` settings control which columns are displayed. `refresh_interval_seconds` is included as a configuration preference; data refresh is currently manual.

### Run the Dashboard

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit app:

```bash
python -m streamlit run app.py
```

Streamlit opens the dashboard in your browser, usually at `http://localhost:8501`.

### Run Tests

```bash
python -m unittest discover -s tests -v
```

The dashboard uses the GitHub public API. Unauthenticated API requests are subject to GitHub's rate limits. An optional `GITHUB_TOKEN` can be configured in `.env` to increase the available rate limit.