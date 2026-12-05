from datetime import datetime
import logging
import os
import json
from pathlib import Path

import streamlit as st

from api_client import ApiClient, ApiClientError
from config_loader import load_config
from logging_config import configure_logging

logger = configure_logging()

LOG_FILE = Path(__file__).resolve().parent / "app.log"

st.set_page_config(
    page_title="ClientBridge Dashboard",
    page_icon="📊",
    layout="wide",
)


def fetch_profiles(usernames, cached_profiles=None):
    """Fetch profiles and fall back to cached data when requests fail."""

    client = ApiClient()
    results = []
    cached_profiles = cached_profiles or {}

    for username in usernames:
        try:
            profile = client.get_user_profile(username)

            row = {
                "Username": username,
                "Name": profile.get("name") or "—",
                "Public repositories": profile.get("public_repos", 0),
                "Followers": profile.get("followers", 0),
                "Location": profile.get("location") or "—",
                "Profile": profile.get("html_url", ""),
                "Error": "",
                "Status": "Fresh",
                "Last successful fetch": (
                    datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
                ),
            }

            cached_profiles[username] = row

        except ApiClientError as error:
            if username in cached_profiles:
                row = cached_profiles[username].copy()
                row["Error"] = str(error)
                row["Status"] = "STALE"
            else:
                row = {
                    "Username": username,
                    "Name": "—",
                    "Public repositories": "—",
                    "Followers": "—",
                    "Location": "—",
                    "Profile": "",
                    "Error": str(error),
                    "Status": "Failed",
                    "Last successful fetch": "Never",
                }

        results.append(row)

    return results, cached_profiles


def read_recent_logs(limit=200):
    """Read recent structured log entries from app.log."""

    if not LOG_FILE.exists():
        return []

    entries = []

    try:
        with LOG_FILE.open("r", encoding="utf-8") as log_file:
            for line in log_file:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    except OSError as error:
        logger.error("Could not read application log: %s", error)
        return []

    return entries[-limit:]


def check_api_reachability():
    """Check whether the GitHub API is reachable."""

    try:
        ApiClient()._get("/rate_limit")
        return True, "GitHub API is reachable."

    except ApiClientError as error:
        return False, str(error)


st.title("📊 ClientBridge")
st.caption("A config-driven GitHub developer dashboard")

try:
    config = load_config()
except ValueError as error:
    st.error(f"Configuration error: {error}")
    st.stop()


st.subheader(config["dashboard_title"])
st.write(f"Client: **{config['client_name']}**")

refresh_clicked = st.button("🔄 Refresh data")

simulate_outage = st.checkbox("Simulate API outage for torvalds (testing)")

if simulate_outage:
    os.environ["SIMULATE_OUTAGE_USERNAME"] = "torvalds"
else:
    os.environ.pop("SIMULATE_OUTAGE_USERNAME", None)

# Detect configuration changes so editing config.json
# and rerunning the app updates the tracked usernames.
config_signature = (
    tuple(config["tracked_users"]),
    config["show_location"],
    config["show_followers"],
)

should_fetch = (
    "dashboard_data" not in st.session_state
    or st.session_state.get("config_signature") != config_signature
    or refresh_clicked
)

if "cached_profiles" not in st.session_state:
    st.session_state["cached_profiles"] = {}

if should_fetch:
    logger.info(
        "Dashboard refresh started",
        extra={
            "event": "dashboard_refresh",
            "outcome": "started",
        },
    )

    with st.spinner("Fetching GitHub profiles..."):
        refresh_errors = []
        dashboard_data, cached_profiles = fetch_profiles(
            config["tracked_users"],
            st.session_state["cached_profiles"],
        )

        refresh_errors = [
            {
                "username": row["Username"],
                "error": row["Error"],
            }
            for row in dashboard_data
            if row["Error"]
        ]

        st.session_state["refresh_errors"] = refresh_errors

        st.session_state["dashboard_data"] = dashboard_data
        st.session_state["cached_profiles"] = cached_profiles
        st.session_state["last_updated"] = (
            datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
        )
        st.session_state["config_signature"] = config_signature

        results = st.session_state["dashboard_data"]
        successful_count = sum(1 for row in results if not row["Error"])
        failed_count = len(results) - successful_count

        logger.info(
            "Dashboard refresh completed",
            extra={
                "event": "dashboard_refresh",
                "outcome": "completed",
                "successful_count": successful_count,
                "failed_count": failed_count,
            },
        )

results = st.session_state["dashboard_data"]

successful_profiles = [row for row in results if row["Status"] == "Fresh"]

stale_profiles = [row for row in results if row["Status"] == "STALE"]

failed_profiles = [row for row in results if row["Status"] == "Failed"]

metric_columns = st.columns(4)

metric_columns[0].metric(
    "Tracked developers",
    len(config["tracked_users"]),
)

metric_columns[1].metric(
    "Loaded successfully",
    len(successful_profiles),
)

metric_columns[2].metric(
    "Failed",
    len(failed_profiles),
)

metric_columns[3].metric(
    "Stale cached",
    len(stale_profiles),
)

st.caption(f"Last updated: {st.session_state.get('last_updated', 'Not yet updated')}")

# Choose visible columns based on config settings.
columns = [
    "Username",
    "Name",
    "Public repositories",
]

if config["show_followers"]:
    columns.append("Followers")

if config["show_location"]:
    columns.append("Location")

columns.extend(
    [
        "Profile",
        "Status",
        "Last successful fetch",
        "Error",
    ]
)

st.dataframe(
    [{column: row[column] for column in columns} for row in results],
    use_container_width=True,
    hide_index=True,
)

if stale_profiles:
    stale_usernames = ", ".join(row["Username"] for row in stale_profiles)

    st.warning(
        f"STALE DATA: Showing previously cached profiles for "
        f"{stale_usernames}. The latest API requests failed."
    )

if failed_profiles:
    st.error("Some profiles could not be loaded and no cached data is available.")

st.divider()
st.header("🔍 Diagnostics")

if st.button("Run API health check"):
    with st.spinner("Checking GitHub API..."):
        is_reachable, health_message = check_api_reachability()

    st.session_state["api_health"] = {
        "reachable": is_reachable,
        "message": health_message,
    }

if "api_health" in st.session_state:
    health = st.session_state["api_health"]

    if health["reachable"]:
        st.success(health["message"])
    else:
        st.error(health["message"])

refresh_errors = st.session_state.get("refresh_errors", [])

st.metric(
    "Errors in latest refresh",
    len(refresh_errors),
)

diagnostic_rows = []

for username in config["tracked_users"]:
    cached = st.session_state["cached_profiles"].get(username, {})
    current = next(
        (row for row in results if row["Username"] == username),
        {},
    )

    user_errors = sum(1 for error in refresh_errors if error["username"] == username)

    diagnostic_rows.append(
        {
            "Username": username,
            "Current status": current.get("Status", "Unknown"),
            "Last successful fetch": cached.get("Last successful fetch", "Never"),
            "Recent errors": user_errors,
        }
    )

st.subheader("Tracked profile diagnostics")
st.dataframe(
    diagnostic_rows,
    use_container_width=True,
    hide_index=True,
)
