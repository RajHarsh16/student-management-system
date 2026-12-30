import tempfile
import unittest
from pathlib import Path
from app import create_app


class StudentPortalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app(Path(self.temp.name) / "test.sqlite3", "test-secret")
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def post(self, path, **data):
        with self.client.session_transaction() as session:
            session["csrf_token"] = "test-token"
        return self.client.post(path, data={"csrf_token": "test-token", **data})

    def test_registration_login_and_logout(self):
        self.assertEqual(self.post("/register", name="Alex", email="alex@example.test", password="password123").status_code, 302)
        self.assertEqual(self.post("/login", email="alex@example.test", password="password123").status_code, 302)
        self.assertIn(b"Welcome, Alex", self.client.get("/dashboard").data)
        self.assertEqual(self.post("/logout").status_code, 302)
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

    def test_duplicate_and_csrf(self):
        data = dict(name="Alex", email="alex@example.test", password="password123")
        self.post("/register", **data)
        self.assertEqual(self.post("/register", **data).status_code, 409)
        self.assertEqual(self.client.post("/register", data=data).status_code, 400)


if __name__ == "__main__":
    unittest.main()
