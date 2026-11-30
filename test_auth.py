
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import jwt

from auth_utils import create_access_token, credential_version, password_hash
from database import get_async_session
from main import app


class AuthenticationTests(unittest.TestCase):
    def test_password_hash_and_token_subject(self):
        password = "test password for hash"
        encoded = password_hash.hash(password)
        self.assertNotEqual(encoded, password)
        self.assertTrue(password_hash.verify(password, encoded))
        key = "test-signing-key-with-at-least-thirty-two-bytes"
        with patch("auth_utils.signing_key", return_value=key):
            token = create_access_token(12, encoded)
        claims = jwt.decode(token, key, algorithms=["HS256"], issuer="todo-api")
        self.assertEqual(claims["sub"], "12")
        self.assertEqual(claims["ver"], credential_version(encoded))
        self.assertNotIn(encoded, token)

    def test_auth_validation_does_not_echo_password(self):
        password = "short"
        async def unused_session():
            yield None

        with patch.dict(app.dependency_overrides, {get_async_session: unused_session}):
            response = TestClient(app).post("/api/v2/auth/register", json={
                "nickname": "demo", "email": "demo@example.com", "password": password,
            })
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("input", response.json()["detail"][0])
        self.assertEqual(response.json()["detail"][0]["loc"], ["body", "password"])
