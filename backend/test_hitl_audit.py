"""F-A3: HITL audit uçu (/api/v1/review/hitl) kimlik koruması testi."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

import app as backend_app


class TestHitlAudit(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(backend_app.app)

    def test_hitl_endpoint_requires_auth(self) -> None:
        """Token olmadan HITL kararı reddedilmelidir (401/403)."""
        resp = self.client.post(
            "/api/v1/review/hitl",
            json={"session_id": "SES-X", "finding_key": "k", "decision": "onayla"},
        )
        self.assertIn(resp.status_code, (401, 403))

    def test_hitl_endpoint_registered(self) -> None:
        """Endpoint OpenAPI şemasında kayıtlı olmalıdır."""
        schema = backend_app.app.openapi()
        self.assertIn("/api/v1/review/hitl", schema.get("paths", {}))


if __name__ == "__main__":
    unittest.main()
