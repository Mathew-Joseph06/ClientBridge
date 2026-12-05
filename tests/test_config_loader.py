import json
import tempfile
import unittest
from pathlib import Path

from config_loader import load_config


class ConfigLoaderTests(unittest.TestCase):

    def setUp(self):
        self.valid_config = {
            "client_name": "Test Client",
            "dashboard_title": "Test Dashboard",
            "tracked_users": ["octocat"],
            "show_location": True,
            "show_followers": True,
            "refresh_interval_seconds": 300,
        }

    def write_config(self, config):
        temp_file = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            encoding="utf-8",
            delete=False,
        )

        json.dump(config, temp_file)
        temp_file.close()

        self.addCleanup(Path(temp_file.name).unlink)
        return temp_file.name

    def test_loads_valid_config(self):
        path = self.write_config(self.valid_config)

        config = load_config(path)

        self.assertEqual(config["client_name"], "Test Client")
        self.assertEqual(config["tracked_users"], ["octocat"])

    def test_missing_key_raises_clear_error(self):
        config_without_key = self.valid_config.copy()
        del config_without_key["show_location"]

        path = self.write_config(config_without_key)

        with self.assertRaisesRegex(
            ValueError,
            "Missing required config key: 'show_location'",
        ):
            load_config(path)

    def test_invalid_tracked_users_type(self):
        invalid_config = self.valid_config.copy()
        invalid_config["tracked_users"] = "octocat"

        path = self.write_config(invalid_config)

        with self.assertRaisesRegex(
            ValueError,
            "'tracked_users' must be a list",
        ):
            load_config(path)

    def test_non_string_username_is_rejected(self):
        invalid_config = self.valid_config.copy()
        invalid_config["tracked_users"] = ["octocat", 123]

        path = self.write_config(invalid_config)

        with self.assertRaisesRegex(
            ValueError,
            "'tracked_users' must contain non-empty strings",
        ):
            load_config(path)

    def test_duplicate_usernames_are_rejected(self):
        invalid_config = self.valid_config.copy()
        invalid_config["tracked_users"] = ["octocat", "Octocat"]

        path = self.write_config(invalid_config)

        with self.assertRaisesRegex(
            ValueError,
            "must not contain duplicates",
        ):
            load_config(path)

    def test_refresh_interval_below_minimum_is_rejected(self):
        invalid_config = self.valid_config.copy()
        invalid_config["refresh_interval_seconds"] = 10

        path = self.write_config(invalid_config)

        with self.assertRaisesRegex(
            ValueError,
            "between 30 and 86400",
        ):
            load_config(path)

    def test_refresh_interval_above_maximum_is_rejected(self):
        invalid_config = self.valid_config.copy()
        invalid_config["refresh_interval_seconds"] = 90000

        path = self.write_config(invalid_config)

        with self.assertRaisesRegex(
            ValueError,
            "between 30 and 86400",
        ):
            load_config(path)


if __name__ == "__main__":
    unittest.main()
