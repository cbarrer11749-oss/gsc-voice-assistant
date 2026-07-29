import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestHandleTransfer(unittest.TestCase):
    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_valid_department(self):
        from server import handle_transfer

        result = handle_transfer({"department": "service"})
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["department"], "Service")

    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_unknown_department_falls_back(self):
        from server import handle_transfer

        result = handle_transfer({"department": "nonexistent"})
        self.assertEqual(result["status"], "error")
        self.assertIn("101", result["destination"])


class TestHandleCollectContact(unittest.TestCase):
    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_collects_info(self):
        from server import handle_collect_contact, messages

        messages.clear()
        result = handle_collect_contact(
            {
                "name": "Jane Doe",
                "phone": "305-555-1234",
                "reason": "Needs maintenance",
                "department": "service",
            }
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["name"], "Jane Doe")


class TestBuildSystemPrompt(unittest.TestCase):
    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_prompt_includes_company_name(self):
        from system_prompt import build_system_prompt

        prompt = build_system_prompt()
        self.assertIn("Test Co.", prompt)

    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_prompt_includes_emergency_section(self):
        from system_prompt import build_system_prompt

        prompt = build_system_prompt()
        self.assertIn("911", prompt)
        self.assertIn("EMERGENCY", prompt)

    @patch.dict(
        "os.environ",
        {"VAPI_API_KEY": "test-key", "COMPANY_NAME": "Test Co."},
    )
    def test_prompt_includes_all_departments(self):
        from system_prompt import build_system_prompt

        prompt = build_system_prompt()
        for keyword in ["Front Desk", "Installation", "Permitting", "Service", "Accounting"]:
            self.assertIn(keyword, prompt)


if __name__ == "__main__":
    unittest.main()
