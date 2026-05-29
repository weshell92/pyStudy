import os
import tempfile
import unittest

from fastapi.testclient import TestClient

os.environ["APP_DB_PATH"] = tempfile.NamedTemporaryFile(suffix=".db", delete=False).name

from app.db import init_db
from app.main import app


class APITestCase(unittest.TestCase):
    def setUp(self):
        init_db()
        self.client = TestClient(app)

    def _auth(self):
        self.client.post(
            "/api/auth/register",
            json={"email": "u@example.com", "password": "123456", "nickname": "user"},
        )
        login = self.client.post("/api/auth/login", json={"email": "u@example.com", "password": "123456"})
        token = login.json()["access_token"]
        return {"Authorization": "Bearer " + token}

    def test_course_flow_and_dashboard(self):
        headers = self._auth()
        created = self.client.post(
            "/api/courses", json={"title": "Python 基础", "track": "core", "level": "rookie"}, headers=headers
        )
        course_id = created.json()["id"]
        self.client.post(f"/api/courses/{course_id}/enroll", headers=headers)
        self.client.patch(f"/api/courses/{course_id}/progress", params={"progress": 100}, headers=headers)
        dashboard = self.client.get("/api/users/me/dashboard", headers=headers)
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(dashboard.json()["enrolled_courses"], 1)

    def test_problem_judge_flow(self):
        headers = self._auth()
        problem = self.client.post(
            "/api/problems",
            json={
                "title": "加法",
                "difficulty": "easy",
                "description": "输入两个整数输出和",
                "starter_code": "a,b=map(int,input().split());print(a+b)",
                "testcases": [{"input": "1 2", "output": "3"}],
            },
            headers=headers,
        )
        pid = problem.json()["id"]
        submit = self.client.post(
            f"/api/problems/{pid}/submit",
            json={"code": "a,b=map(int,input().split());print(a+b)"},
            headers=headers,
        )
        self.assertEqual(submit.status_code, 200)
        self.assertEqual(submit.json()["status"], "accepted")


if __name__ == "__main__":
    unittest.main()
