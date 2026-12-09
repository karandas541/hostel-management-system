"""Unit tests for dev-only Quick Login configuration loader (`utils/demo_accounts.py`)."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import config
from utils.demo_accounts import is_quick_login_enabled, load_dev_quick_login_groups


class TestDemoAccountsLoader(unittest.TestCase):
    def test_disabled_when_environment_is_production(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump({"groups": [{"group_name": "Test", "accounts": []}]}, tmp)
            tmp_path = tmp.name
        try:
            with patch.dict(
                os.environ,
                {
                    "ENVIRONMENT": "production",
                    "HOSTEL_QUICK_LOGIN": "true",
                    "HOSTEL_DEMO_CREDENTIALS_FILE": tmp_path,
                },
            ):
                self.assertFalse(is_quick_login_enabled())
                self.assertEqual(load_dev_quick_login_groups(), [])
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_disabled_when_flag_is_false_or_file_missing(self):
        with patch.object(config, "IS_PRODUCTION", False):
            with patch.dict(
                os.environ,
                {
                    "ENVIRONMENT": "development",
                    "HOSTEL_QUICK_LOGIN": "false",
                    "HOSTEL_DEMO_CREDENTIALS_FILE": "nonexistent_demo_file_12345.json",
                },
            ):
                self.assertFalse(is_quick_login_enabled())
                self.assertEqual(load_dev_quick_login_groups(), [])

            with patch.dict(
                os.environ,
                {
                    "ENVIRONMENT": "development",
                    "HOSTEL_QUICK_LOGIN": "true",
                    "HOSTEL_DEMO_CREDENTIALS_FILE": "nonexistent_demo_file_12345.json",
                },
            ):
                self.assertFalse(is_quick_login_enabled())
                self.assertEqual(load_dev_quick_login_groups(), [])

    def test_invalid_json_returns_empty_list_safely(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            tmp.write("{invalid-json")
            tmp_path = tmp.name
        try:
            with patch.object(config, "IS_PRODUCTION", False):
                with patch.dict(
                    os.environ,
                    {
                        "ENVIRONMENT": "development",
                        "HOSTEL_QUICK_LOGIN": "true",
                        "HOSTEL_DEMO_CREDENTIALS_FILE": tmp_path,
                    },
                ):
                    self.assertTrue(is_quick_login_enabled())
                    self.assertEqual(load_dev_quick_login_groups(), [])
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_valid_json_groups_loaded_in_development(self):
        sample_payload = {
            "groups": [
                {
                    "group_name": "Management",
                    "accounts": [{"dashboard_name": "Owner", "role": "owner", "username": "owner"}],
                }
            ]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(sample_payload, tmp)
            tmp_path = tmp.name
        try:
            with patch.object(config, "IS_PRODUCTION", False):
                with patch.dict(
                    os.environ,
                    {
                        "ENVIRONMENT": "development",
                        "HOSTEL_QUICK_LOGIN": "true",
                        "HOSTEL_DEMO_CREDENTIALS_FILE": tmp_path,
                    },
                ):
                    self.assertTrue(is_quick_login_enabled())
                    groups = load_dev_quick_login_groups()
                    self.assertEqual(len(groups), 1)
                    self.assertEqual(groups[0]["group_name"], "Management")
        finally:
            Path(tmp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
