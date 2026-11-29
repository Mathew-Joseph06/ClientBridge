import os
import time
from collections.abc import Mapping
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.github.com"


class ApiClientError(Exception):
    """Raised when the Api request fails."""


class ApiClient:
    def __init__(self):
        self.session = requests.Session()

        token = os.getenv("GITHUB_TOKEN")

        self.session.headers.update(
            {"Accept": "application/vnd.github+json", "User-Agent": "ClientBridge"}
        )

        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def _is_rate_limited(self, response):
        if response.status_code == 429:
            return True

        if response.status_code != 403:
            return False

        headers = response.headers

        if not isinstance(headers, Mapping):
            headers = {}

        retry_after = headers.get("Retry-After")
        remaining = headers.get("X-RateLimit-Remaining")

        if retry_after is not None or remaining == "0":
            return True

        response_text = getattr(response, "text", "")

        if isinstance(response_text, str):
            return "rate limit" in response_text.lower()

        return False

    def _get_retry_delay(self, response):
        headers = response.headers

        if not isinstance(headers, Mapping):
            headers = {}

        retry_after = headers.get("Retry-After")

        if retry_after is not None:
            try:
                return max(0, float(retry_after))
            except (ValueError, TypeError):
                pass

        reset_time = headers.get("X-RateLimit-Reset")

        if reset_time is not None:
            try:
                seconds_until_reset = float(reset_time) - time.time()
                return max(0, seconds_until_reset)
            except (ValueError, TypeError):
                pass

        return 1

    def _get(self, endpoint):
        url = f"{BASE_URL}{endpoint}"

        for attempt in range(3):
            try:
                response = self.session.get(url, timeout=10)

                status_code = response.status_code
                rate_limited = self._is_rate_limited(response)

                should_retry = status_code >= 500 or rate_limited

                if should_retry and attempt < 2:
                    time.sleep(self._get_retry_delay(response))
                    continue

                if not response.ok:
                    if rate_limited:
                        raise ApiClientError(
                            "GitHub API rate limit exceeded. "
                            "Please wait before trying again."
                        )

                    raise ApiClientError(
                        f"API request failed: HTTP {status_code}"
                    )

                try:
                    return response.json()
                except ValueError as exc:
                    raise ApiClientError(
                        "The API returned invalid JSON."
                    ) from exc

            except requests.RequestException as exc:
                if attempt < 2:
                    time.sleep(1)
                    continue

                raise ApiClientError(
                    f"Network request failed: {exc}"
                ) from exc

        raise ApiClientError(
            "API request failed after 3 attempts."
        )

    def get_user_profile(self, username):
        if not username or not username.strip():
            raise ApiClientError("GitHub username cannot be empty.")

        return self._get(f"/users/{username.strip()}")

    def get_user_repositories(self, username):
        if not username or not username.strip():
            raise ApiClientError("GitHub username cannot be empty.")

        return self._get(f"/users/{username.strip()}/repos")
