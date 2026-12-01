from datetime import datetime

import streamlit as st

from api_client import ApiClient, ApiClientError
from config_loader import load_config

st.set_page_config(
    page_title="ClientBridge Dashboard",
    page_icon="📊",
    layout="wide",
)


def fetch_profiles(usernames):
    """Fetch each GitHub profile independently."""

    client = ApiClient()
    results = []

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
            }

        except ApiClientError as error:
            row = {
                "Username": username,
                "Name": "—",
                "Public repositories": "—",
                "Followers": "—",
                "Location": "—",
                "Profile": "",
                "Error": str(error),
            }

        results.append(row)

    return results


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

if should_fetch:
    with st.spinner("Fetching GitHub profiles..."):
        st.session_state["dashboard_data"] = fetch_profiles(config["tracked_users"])
        st.session_state["last_updated"] = (
            datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
        )
        st.session_state["config_signature"] = config_signature


results = st.session_state["dashboard_data"]

successful_profiles = [row for row in results if not row["Error"]]

failed_profiles = [row for row in results if row["Error"]]

metric_columns = st.columns(3)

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

columns.extend(["Profile", "Error"])

st.dataframe(
    [{column: row[column] for column in columns} for row in results],
    use_container_width=True,
    hide_index=True,
)

if failed_profiles:
    st.warning(
        "Some profiles could not be loaded. "
        "Other profiles are still available above."
    )
