"""Birim ve API testleri: W9 eksik uçlar (/auth/me, /sessions liste, /admin/*)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

import app as backend_app


class TestApiCompleteness(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._old_sqlite = backend_app.SQLITE_PATH
        backend_app.SQLITE_PATH = Path(self._tmp.name) / "sessions.db"
        conn = backend_app._db()
        conn.close()
        self.client = TestClient(backend_app.app)

    def tearDown(self) -> None:
        backend_app.SQLITE_PATH = self._old_sqlite
        self._tmp.cleanup()

    def test_auth_me_requires_authentication(self) -> None:
        res = self.client.get("/api/v1/auth/me")
        self.assertIn(res.status_code, (401, 403))

    def test_admin_users_and_audit_require_authentication(self) -> None:
        r1 = self.client.get("/api/v1/admin/users")
        r2 = self.client.get("/api/v1/admin/audit-log")
        self.assertIn(r1.status_code, (401, 403))
        self.assertIn(r2.status_code, (401, 403))

    def test_list_sessions_returns_created_session(self) -> None:
        create_res = self.client.post(
            "/api/v1/sessions",
            json={
                "address": "Moda Cad. No:42 Kadıköy",
                "facility_class": "konut",
                "earthing_system": "TT",
                "installation_status": "mevcut_degismeyen",
                "supply_phase": "1F_230V",
                "user_role": "alici",
                "client_platform": "web",
            },
        )
        self.assertEqual(create_res.status_code, 200)
        sid = create_res.json()["session_id"]

        list_res = self.client.get("/api/v1/sessions")
        self.assertEqual(list_res.status_code, 200)
        body = list_res.json()
        self.assertGreaterEqual(body["count"], 1)
        self.assertTrue(any(s["session_id"] == sid for s in body["sessions"]))


if __name__ == "__main__":
    unittest.main()
