# ClientBridge

ClientBridge is a small Python CLI application that wraps the GitHub REST API and makes it easier to retrieve GitHub user profiles and public repositories.

This project was built as part of the SkillMe Forward Deployed Engineer internship task: **Wrapping a Third-Party API**.

**GitHub Repository:** https://github.com/Mathew-Joseph06/ClientBridge

## Features

- Retrieve a GitHub user's public profile
- Retrieve a user's public repositories
- Use a reusable `ApiClient` class
- Handle network errors, timeouts, HTTP errors, and invalid JSON
- Retry temporary network failures, server errors, and rate limits
- Respect GitHub's retry timing headers when available
- Raise a custom `ApiClientError` with readable messages
- Run requests through a simple command-line interface
- Automated tests using Python's `unittest` and mocked HTTP responses

## Technology

- Python
- Requests
- python-dotenv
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
├── tests/
│   └── test_api_client.py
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

## Run automated tests

Run the test suite from the project root:

```powershell
python -m unittest discover -s tests -v
```

The tests use mocked HTTP responses, so most tests do not require an internet connection or send requests to GitHub.

The test suite covers successful responses, input validation, HTTP errors, invalid JSON, network failures, retry behavior, rate limits, and recovery after temporary failures.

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

## Limitations

- The CLI currently retrieves public GitHub profile and repository information.
- Repository results use the API's default pagination; the CLI does not currently fetch every page for users with many repositories.
- The application is a CLI tool and does not currently include a web dashboard.
- Response caching has not been implemented.

## Author

Built by Mathew Joseph as a learning project for the SkillMe Forward Deployed Engineer internship.

## Week 2: Config-Driven Dashboard

ClientBridge now includes a Streamlit dashboard that displays live GitHub developer profile information using the existing `ApiClient`.

### Client Scenario

OpenSource Insights is a fictional software consultancy that monitors public GitHub profiles. Its team can add or remove developers from a configuration file without modifying application code.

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