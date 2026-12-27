from pathlib import Path
import tempfile
import unittest
from fastapi import HTTPException
from pydantic import ValidationError

import app


class TestFakeJobDetectorApp(unittest.TestCase):
    def test_health_endpoint(self):
        result = app.health()
        self.assertEqual(result["status"], "healthy")
        self.assertTrue(result["model_loaded"])

    def test_home_returns_index_html(self):
        response = app.home()
        self.assertTrue(str(response.path).endswith("index.html"))

    def test_predict_genuine_sample(self):
        payload = app.JobInput(
            title="Backend Python Engineer",
            company_profile="We build cloud analytics software for retail teams across North America.",
            description="Design and maintain REST APIs in Python and FastAPI, review pull requests.",
            requirements="3+ years of Python experience, SQL databases, Bachelor's degree.",
            employment_type="Full-time",
            required_experience="Mid-Senior level",
            required_education="Bachelor's Degree",
            telecommuting=0,
            has_company_logo=1,
            has_questions=1,
        )
        result = app.predict(payload)
        self.assertIn(result["fraudulent"], (0, 1))
        self.assertEqual(result["fraudulent"], 0)
        self.assertGreaterEqual(result["probability"], 0.0)
        self.assertLessEqual(result["probability"], 1.0)
        self.assertIn("signals", result)
        self.assertIn("risk", result["signals"])
        self.assertIn("genuine", result["signals"])

    def test_predict_suspicious_sample(self):
        payload = app.JobInput(
            title="Urgent Work From Home Data Entry Clerk - $45/hr Weekly Pay",
            company_profile="",
            description=(
                "Earn $45/hr working from home! No experience needed. Immediate start. "
                "Send your bank details and SSN for direct deposit setup."
            ),
            requirements="Basic typing skills. Contact via Telegram.",
            employment_type="Unknown",
            required_experience="Unknown",
            required_education="Unknown",
            telecommuting=1,
            has_company_logo=0,
            has_questions=0,
        )
        result = app.predict(payload)
        self.assertEqual(result["fraudulent"], 1)
        self.assertGreater(result["probability"], 0.5)
        self.assertTrue(len(result["signals"]["risk"]) > 0)

    def test_blank_title_rejected(self):
        with self.assertRaises(ValidationError):
            app.JobInput(title="   ")

    def test_out_of_range_flag_rejected(self):
        with self.assertRaises(ValidationError):
            app.JobInput(title="Software Engineer", telecommuting=2)

    def test_auth_register_login_logout(self):
        orig_db = app.DB_PATH
        with tempfile.TemporaryDirectory() as tmpdir:
            app.DB_PATH = Path(tmpdir) / "test_users.db"
            app.init_db()

            reg = app.register_user(
                app.UserRegister(
                    name="Avishi Desoria",
                    phone="9876543210",
                    email="Avishi@Example.com",
                    age=22,
                )
            )
            self.assertEqual(reg["user"]["name"], "Avishi Desoria")
            self.assertEqual(reg["user"]["email"], "avishi@example.com")
            self.assertEqual(reg["user"]["age"], 22)

            with self.assertRaises(HTTPException) as dup_ctx:
                app.register_user(
                    app.UserRegister(
                        name="Duplicate",
                        phone="9876543210",
                        email="avishi@example.com",
                        age=23,
                    )
                )
            self.assertEqual(dup_ctx.exception.status_code, 409)

            logged = app.login_user(app.UserLogin(email="avishi@example.com"))
            self.assertEqual(logged["user"]["phone"], "9876543210")

            with self.assertRaises(HTTPException) as miss_ctx:
                app.login_user(app.UserLogin(email="missing@example.com"))
            self.assertEqual(miss_ctx.exception.status_code, 404)

            out = app.logout_user()
            self.assertEqual(out, {"status": "logged_out"})
        app.DB_PATH = orig_db

    def test_auth_validation(self):
        with self.assertRaises(ValidationError):
            app.UserRegister(name="Test", phone="9876543210", email="not-an-email", age=22)
        with self.assertRaises(ValidationError):
            app.UserRegister(name="Test", phone="9876543210", email="a@b.com", age=10)


if __name__ == "__main__":
    unittest.main()
