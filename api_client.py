import os
import time
import logging
import random
from collections.abc import Mapping

import requests
from dotenv import load_dotenv

from logging_config import configure_logging

load_dotenv()

BASE_URL = "https://api.github.com"
logger = configure_logging()


class ApiClientError(Exception):
    """Raised when the API request fails."""


class ApiClient:
    def __init__(self):
        self.session = requests.Session()
        self.simulate_rate_limit = (
            os.getenv("SIMULATE_RATE_LIMIT", "false").lower() == "true"
        )

        try:
            self.rate_limit_simulation_percent = float(
                os.getenv("RATE_LIMIT_SIMULATION_PERCENT", "30")
            )
        except ValueError:
            raise ApiClientError("RATE_LIMIT_SIMULATION_PERCENT must be a number.")

        if not 0 <= self.rate_limit_simulation_percent <= 100:
            raise ApiClientError(
                "RATE_LIMIT_SIMULATION_PERCENT must be between 0 and 100."
            )
        self.simulate_outage_username = os.getenv(
            "SIMULATE_OUTAGE_USERNAME", ""
        ).strip()

        token = os.getenv("GITHUB_TOKEN")

        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "User-Agent": "ClientBridge",
            }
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

    def _log_request(
        self,
        endpoint,
        attempt,
        started_at,
        outcome,
        status_code=None,
        error=None,
    ):
        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)

        logger.log(
            logging.WARNING if outcome != "success" else logging.INFO,
            "API request %s",
            outcome,
            extra={
                "event": "api_request",
                "endpoint": endpoint,
                "attempt": attempt,
                "duration_ms": duration_ms,
                "status_code": status_code,
                "outcome": outcome,
                "error": error,
            },
        )

    def _get(self, endpoint):
        url = f"{BASE_URL}{endpoint}"

        for attempt in range(1, 4):
            started_at = time.perf_counter()

            try:
                if self.simulate_outage_username and (
                    endpoint == f"/users/{self.simulate_outage_username}"
                    or endpoint.startswith(f"/users/{self.simulate_outage_username}/")
                ):
                    response = requests.Response()
                    response.status_code = 503
                    response.headers["Retry-After"] = "1"
                    response._content = b'{"message": "Simulated service outage"}'
                    response.url = url

                    logger.warning(
                        "Simulated API outage",
                        extra={
                            "event": "outage_simulation",
                            "endpoint": endpoint,
                            "username": self.simulate_outage_username,
                        },
                    )

                elif (
                    self.simulate_rate_limit
                    and attempt == 1
                    and random.random() < self.rate_limit_simulation_percent / 100
                ):
                    response = requests.Response()
                    response.status_code = 429
                    response.headers["Retry-After"] = "1"
                    response._content = b'{"message": "Simulated API rate limit"}'
                    response.url = url

                    logger.info(
                        "Simulated rate limit response",
                        extra={
                            "event": "rate_limit_simulation",
                            "endpoint": endpoint,
                        },
                    )
                else:
                    response = self.session.get(url, timeout=10)

                status_code = response.status_code
                rate_limited = self._is_rate_limited(response)

                if rate_limited:
                    self._log_request(
                        endpoint,
                        attempt,
                        started_at,
                        "rate_limited",
                        status_code,
                    )

                    if attempt < 3:
                        time.sleep(self._get_retry_delay(response))
                        continue

                    raise ApiClientError(
                        "GitHub API rate limit exceeded. "
                        "Please wait before trying again."
                    )

                if status_code >= 500:
                    self._log_request(
                        endpoint,
                        attempt,
                        started_at,
                        "error",
                        status_code,
                    )

                    if attempt < 3:
                        time.sleep(self._get_retry_delay(response))
                        continue

                    raise ApiClientError(f"API request failed: HTTP {status_code}")

                if not response.ok:
                    self._log_request(
                        endpoint,
                        attempt,
                        started_at,
                        "error",
                        status_code,
                    )

                    raise ApiClientError(f"API request failed: HTTP {status_code}")

                try:
                    data = response.json()
                except ValueError as exc:
                    self._log_request(
                        endpoint,
                        attempt,
                        started_at,
                        "error",
                        status_code,
                        str(exc),
                    )

                    raise ApiClientError("The API returned invalid JSON.") from exc

                self._log_request(
                    endpoint,
                    attempt,
                    started_at,
                    "success",
                    status_code,
                )

                return data

            except requests.RequestException as exc:
                self._log_request(
                    endpoint,
                    attempt,
                    started_at,
                    "error",
                    error=str(exc),
                )

                if attempt < 3:
                    time.sleep(1)
                    continue

                raise ApiClientError(f"Network request failed: {exc}") from exc

        raise ApiClientError("API request failed after 3 attempts.")

    def get_user_profile(self, username):
        if not username or not username.strip():
            raise ApiClientError("GitHub username cannot be empty.")

        return self._get(f"/users/{username.strip()}")

    def get_user_repositories(self, username):
        if not username or not username.strip():
            raise ApiClientError("GitHub username cannot be empty.")

        return self._get(f"/users/{username.strip()}/repos")
