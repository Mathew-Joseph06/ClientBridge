import json
from pathlib import Path

REQUIRED_KEYS = [
    "client_name",
    "dashboard_title",
    "tracked_users",
    "show_location",
    "show_followers",
    "refresh_interval_seconds",
]


def load_config(path="config.json"):
    """Load and validate the dashboard configuration."""

    config_path = Path(path)

    try:
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except FileNotFoundError:
        raise ValueError(f"Config file not found: {config_path}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in config file: {error}")

    if not isinstance(config, dict):
        raise ValueError("Config must contain a JSON object.")

    for key in REQUIRED_KEYS:
        if key not in config:
            raise ValueError(f"Missing required config key: '{key}'")

    if not isinstance(config["client_name"], str):
        raise ValueError("'client_name' must be a string.")

    if not isinstance(config["dashboard_title"], str):
        raise ValueError("'dashboard_title' must be a string.")

    if not isinstance(config["tracked_users"], list):
        raise ValueError("'tracked_users' must be a list.")

    if not all(
        isinstance(username, str) and username.strip()
        for username in config["tracked_users"]
    ):
        raise ValueError("'tracked_users' must contain non-empty strings.")

    normalized_users = [
        username.strip().lower() for username in config["tracked_users"]
    ]

    if len(normalized_users) != len(set(normalized_users)):
        raise ValueError("'tracked_users' must not contain duplicates.")

    if not isinstance(config["show_location"], bool):
        raise ValueError("'show_location' must be true or false.")

    if not isinstance(config["show_followers"], bool):
        raise ValueError("'show_followers' must be true or false.")

    interval = config["refresh_interval_seconds"]

    if isinstance(interval, bool) or not isinstance(interval, int):
        raise ValueError("'refresh_interval_seconds' must be an integer.")

    if not 30 <= interval <= 86400:
        raise ValueError("'refresh_interval_seconds' must be between 30 and 86400.")

    return config
