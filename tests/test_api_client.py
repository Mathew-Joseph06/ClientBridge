import unittest
from unittest.mock import Mock, patch
from api_client import ApiClient, ApiClientError
import requests


class ApiClientTests(unittest.TestCase):

    def test_get_user_profile_returns_profile_data(self):
        client = ApiClient()

        username = "aryanbaiju4-hash"

        expected_profile = {"login": username, "name": "Aryan Biju", "public_repos": 2}

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        mock_response.json.return_value = expected_profile

        with patch.object(
            client.session, "get", return_value=mock_response
        ) as mock_get:

            result = client.get_user_profile(username)

        self.assertEqual(result, expected_profile)

        mock_get.assert_called_once_with(
            f"https://api.github.com/users/{username}", timeout=10
        )

    def test_get_user_repositories_returns_repository_data(self):
        client = ApiClient()

        username = "aryanbaiju4-hash"

        expected_repositories = [{"name": "ClientBridge"}, {"name": "DutyRoster"}]

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        mock_response.json.return_value = expected_repositories

        with patch.object(
            client.session, "get", return_value=mock_response
        ) as mock_get:

            result = client.get_user_repositories(username)

        self.assertEqual(result, expected_repositories)

        mock_get.assert_called_once_with(
            f"https://api.github.com/users/{username}/repos", timeout=10
        )

    def test_api_error_raises_client_error(self):
        client = ApiClient()

        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.ok = False

        with patch.object(client.session, "get", return_value=mock_response):

            with self.assertRaises(ApiClientError):
                client.get_user_profile("nonexistent-user")

    def test_network_failure_retries_three_times(self):
        client = ApiClient()

        with patch.object(
            client.session,
            "get",
            side_effect=requests.ConnectionError("Network unavailable"),
        ) as mock_get:

            with patch("api_client.time.sleep"):
                with self.assertRaises(ApiClientError):
                    client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(mock_get.call_count, 3)

    def test_empty_username_is_rejected(self):
        client = ApiClient()

        invalid_usernames = ["", "   "]

        with patch.object(client.session, "get") as mock_get:
            for username in invalid_usernames:
                with self.subTest(username=username):
                    with self.assertRaises(ApiClientError):
                        client.get_user_profile(username)

            mock_get.assert_not_called()

    def test_invalid_json_raises_client_error(self):
        client = ApiClient()

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.ok = True
        mock_response.json.side_effect = ValueError(
            "Invalid JSON"
        )

        with patch.object(
            client.session,
            "get",
            return_value=mock_response
        ):
            with self.assertRaises(ApiClientError):
                client.get_user_profile("aryanbaiju4-hash")

    def test_server_error_retries_three_times(self):
        client = ApiClient()

        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.ok = False

        with patch.object(
            client.session,
            "get",
            return_value=mock_response
        ) as mock_get:

            with patch("api_client.time.sleep"):
                with self.assertRaises(ApiClientError):
                    client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(mock_get.call_count, 3)

    def test_server_error_then_success(self):
        client = ApiClient()

        failed_response = Mock()
        failed_response.status_code = 500
        failed_response.ok = False

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.ok = True
        successful_response.json.return_value = {
            "login": "aryanbaiju4-hash"
        }

        with patch.object(
            client.session,
            "get",
            side_effect=[failed_response, successful_response]
        ) as mock_get:

            with patch("api_client.time.sleep"):
                result = client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(result["login"], "aryanbaiju4-hash")
        self.assertEqual(mock_get.call_count, 2)
        
    def test_rate_limit_retries_and_recovers(self):
        client = ApiClient()

        rate_limit_response = Mock()
        rate_limit_response.status_code = 429
        rate_limit_response.ok = False

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.ok = True
        successful_response.json.return_value = {
            "login": "aryanbaiju4-hash"
        }

        with patch.object(
            client.session,
            "get",
            side_effect=[rate_limit_response, successful_response]
        ) as mock_get:

            with patch("api_client.time.sleep"):
                result = client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(result["login"], "aryanbaiju4-hash")
        self.assertEqual(mock_get.call_count, 2)
        
    def test_network_failure_then_success(self):
        client = ApiClient()

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.ok = True
        successful_response.json.return_value = {
            "login": "aryanbaiju4-hash"
        }

        with patch.object(
            client.session,
            "get",
            side_effect=[
                requests.ConnectionError("Temporary network failure"),
                successful_response
            ]
        ) as mock_get:

            with patch("api_client.time.sleep"):
                result = client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(result["login"], "aryanbaiju4-hash")
        self.assertEqual(mock_get.call_count, 2)
        
    def test_github_rate_limit_403_retries_and_recovers(self):
        client = ApiClient()

        rate_limit_response = Mock()
        rate_limit_response.status_code = 403
        rate_limit_response.ok = False
        rate_limit_response.headers = {
            "X-RateLimit-Remaining": "0",
            "Retry-After": "2",
        }

        successful_response = Mock()
        successful_response.status_code = 200
        successful_response.ok = True
        successful_response.json.return_value = {
            "login": "aryanbaiju4-hash"
        }

        with patch.object(
            client.session,
            "get",
            side_effect=[rate_limit_response, successful_response],
        ) as mock_get:

            with patch("api_client.time.sleep") as mock_sleep:
                result = client.get_user_profile("aryanbaiju4-hash")

        self.assertEqual(result["login"], "aryanbaiju4-hash")
        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once_with(2)

if __name__ == "__main__":
    unittest.main()
