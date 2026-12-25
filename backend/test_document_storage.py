"""Birim testleri: backend/documents/storage.py (yerel ve OCI çift mod)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from documents import storage


class _FakeServiceError(Exception):
    def __init__(self, status: int, message: str = "error") -> None:
        super().__init__(message)
        self.status = status


class TestDocumentStorage(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_local_save_sign_and_delete(self) -> None:
        with patch.dict(os.environ, {"OCI_ENABLED": "false"}, clear=False), patch.object(
            storage, "BACKEND_DIR", self.tmp_path
        ), patch.object(storage, "STORAGE_DIR", self.tmp_path / "storage" / "documents"):
            storage.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
            rel_path = storage.save_file(b"%PDF-1.4 test", "belge.pdf", user_id=7, doc_id=42)
            self.assertTrue(rel_path.startswith("storage/documents/7_42_"))
            self.assertTrue(rel_path.endswith(".pdf"))

            abs_path = storage.resolve_absolute_path(rel_path)
            self.assertTrue(abs_path.exists())

            url = storage.get_signed_url(rel_path, expiry_seconds=600)
            self.assertTrue(url.startswith("/api/v1/documents/download/42?exp="))
            self.assertIn("&sig=", url)

            self.assertTrue(storage.delete_file(rel_path))
            self.assertFalse(abs_path.exists())
            self.assertTrue(storage.delete_file(rel_path))

    def test_empty_and_oversize_rejected(self) -> None:
        with self.assertRaises(ValueError):
            storage.save_file(b"", "bos.pdf", user_id=1, doc_id=1)
        with self.assertRaises(ValueError):
            storage.save_file(b"x" * (storage.MAX_FILE_SIZE + 1), "buyuk.pdf", user_id=1, doc_id=1)

    def test_oci_missing_settings_raises(self) -> None:
        env = {
            "OCI_ENABLED": "true",
            "OCI_BUCKET_NAME": "saha-karar-docs",
            "OCI_NAMESPACE": "",
            "OCI_REGION": "eu-frankfurt-1",
        }
        with patch.dict(os.environ, env, clear=False):
            with self.assertRaises(RuntimeError) as ctx:
                storage.save_file(b"data", "belge.pdf", user_id=1, doc_id=2)
            self.assertIn("OCI_NAMESPACE", str(ctx.exception))

    def test_oci_save_file_uploads_and_returns_uri(self) -> None:
        fake_client = MagicMock()
        env = {
            "OCI_ENABLED": "true",
            "OCI_BUCKET_NAME": "saha-karar-docs",
            "OCI_NAMESPACE": "freogaxmtw6k",
            "OCI_REGION": "eu-frankfurt-1",
        }
        with patch.dict(os.environ, env, clear=False), patch.object(
            storage, "_get_oci_client", return_value=fake_client
        ):
            uri = storage.save_file(b"jpeg-bytes", "kimlik.jpg", user_id=3, doc_id=9)

        self.assertTrue(uri.startswith("oci://saha-karar-docs/documents/3_9_"))
        self.assertTrue(uri.endswith(".jpg"))
        fake_client.put_object.assert_called_once()
        kwargs = fake_client.put_object.call_args.kwargs
        self.assertEqual(kwargs["namespace_name"], "freogaxmtw6k")
        self.assertEqual(kwargs["bucket_name"], "saha-karar-docs")
        self.assertEqual(kwargs["put_object_body"], b"jpeg-bytes")
        self.assertEqual(kwargs["content_type"], "image/jpeg")

    def test_oci_get_signed_url_uses_par(self) -> None:
        fake_client = MagicMock()
        fake_client.create_preauthenticated_request.return_value = SimpleNamespace(
            data=SimpleNamespace(
                full_path="",
                access_uri="/p/secret-token/n/freogaxmtw6k/b/saha-karar-docs/o/documents/3_9_abc.pdf",
            )
        )
        fake_details = object()
        env = {
            "OCI_ENABLED": "true",
            "OCI_BUCKET_NAME": "saha-karar-docs",
            "OCI_NAMESPACE": "freogaxmtw6k",
            "OCI_REGION": "eu-frankfurt-1",
        }
        with patch.dict(os.environ, env, clear=False), patch.object(
            storage, "_get_oci_client", return_value=fake_client
        ), patch.object(storage, "_create_par_details", return_value=fake_details) as par_mock:
            url = storage.get_signed_url("oci://saha-karar-docs/documents/3_9_abc.pdf", expiry_seconds=3600)

        self.assertEqual(
            url,
            "https://objectstorage.eu-frankfurt-1.oraclecloud.com/p/secret-token/n/freogaxmtw6k/b/saha-karar-docs/o/documents/3_9_abc.pdf",
        )
        par_mock.assert_called_once()
        fake_client.create_preauthenticated_request.assert_called_once_with(
            namespace_name="freogaxmtw6k",
            bucket_name="saha-karar-docs",
            create_preauthenticated_request_details=fake_details,
        )

    def test_oci_get_signed_url_prefers_full_path(self) -> None:
        fake_client = MagicMock()
        fake_client.create_preauthenticated_request.return_value = SimpleNamespace(
            data=SimpleNamespace(
                full_path="https://freogaxmtw6k.objectstorage.eu-frankfurt-1.oci.customer-oci.com/p/tok/n/freogaxmtw6k/b/saha-karar-docs/o/documents/1_1_x.png",
                access_uri="/p/tok/...",
            )
        )
        env = {
            "OCI_ENABLED": "true",
            "OCI_BUCKET_NAME": "saha-karar-docs",
            "OCI_NAMESPACE": "freogaxmtw6k",
            "OCI_REGION": "eu-frankfurt-1",
        }
        with patch.dict(os.environ, env, clear=False), patch.object(
            storage, "_get_oci_client", return_value=fake_client
        ), patch.object(storage, "_create_par_details", return_value=object()):
            url = storage.get_signed_url("oci://saha-karar-docs/documents/1_1_x.png")
        self.assertTrue(url.startswith("https://freogaxmtw6k.objectstorage.eu-frankfurt-1.oci.customer-oci.com/p/"))

    def test_oci_delete_file_and_404_idempotent(self) -> None:
        fake_client = MagicMock()
        env = {
            "OCI_ENABLED": "true",
            "OCI_BUCKET_NAME": "saha-karar-docs",
            "OCI_NAMESPACE": "freogaxmtw6k",
            "OCI_REGION": "eu-frankfurt-1",
        }
        with patch.dict(os.environ, env, clear=False), patch.object(
            storage, "_get_oci_client", return_value=fake_client
        ):
            self.assertTrue(storage.delete_file("oci://saha-karar-docs/documents/3_9_abc.pdf"))
            fake_client.delete_object.assert_called_once_with(
                namespace_name="freogaxmtw6k",
                bucket_name="saha-karar-docs",
                object_name="documents/3_9_abc.pdf",
            )

            fake_client.delete_object.side_effect = _FakeServiceError(404, "NotFound")
            self.assertTrue(storage.delete_file("oci://saha-karar-docs/documents/3_9_abc.pdf"))

            fake_client.delete_object.side_effect = _FakeServiceError(500, "ServerError")
            self.assertFalse(storage.delete_file("oci://saha-karar-docs/documents/3_9_abc.pdf"))

    def test_resolve_absolute_path_rejects_oci_uri(self) -> None:
        with self.assertRaises(ValueError):
            storage.resolve_absolute_path("oci://saha-karar-docs/documents/3_9_abc.pdf")


if __name__ == "__main__":
    unittest.main()
