import unittest
from unittest.mock import patch

from fastapi import HTTPException

from src import app as activity_app


class SignupCapacityTests(unittest.TestCase):
    def test_signup_fills_last_available_spot(self):
        activity = {
            "max_participants": 2,
            "participants": ["existing@mergington.edu"],
        }

        with patch.dict(activity_app.activities, {"Test Activity": activity}):
            result = activity_app.signup_for_activity(
                "Test Activity", "new@mergington.edu"
            )

        self.assertEqual(
            activity["participants"],
            ["existing@mergington.edu", "new@mergington.edu"],
        )
        self.assertEqual(
            result["message"],
            "Signed up new@mergington.edu for Test Activity",
        )

    def test_signup_rejected_when_activity_is_full(self):
        participants = ["existing@mergington.edu"]
        activity = {"max_participants": 1, "participants": participants}

        with patch.dict(activity_app.activities, {"Test Activity": activity}):
            with self.assertRaises(HTTPException) as raised:
                activity_app.signup_for_activity(
                    "Test Activity", "new@mergington.edu"
                )

        self.assertEqual(raised.exception.status_code, 400)
        self.assertEqual(raised.exception.detail, "Activity is full")
        self.assertEqual(participants, ["existing@mergington.edu"])

    def test_signup_allowed_for_unlimited_activity(self):
        activity = {"max_participants": None, "participants": []}

        with patch.dict(activity_app.activities, {"Test Activity": activity}):
            activity_app.signup_for_activity(
                "Test Activity", "new@mergington.edu"
            )

        self.assertEqual(activity["participants"], ["new@mergington.edu"])

    def test_duplicate_signup_still_rejected(self):
        participants = ["existing@mergington.edu"]
        activity = {"max_participants": 1, "participants": participants}

        with patch.dict(activity_app.activities, {"Test Activity": activity}):
            with self.assertRaises(HTTPException) as raised:
                activity_app.signup_for_activity(
                    "Test Activity", "existing@mergington.edu"
                )

        self.assertEqual(raised.exception.status_code, 400)
        self.assertEqual(raised.exception.detail, "Student is already signed up")
        self.assertEqual(participants, ["existing@mergington.edu"])


if __name__ == "__main__":
    unittest.main()
