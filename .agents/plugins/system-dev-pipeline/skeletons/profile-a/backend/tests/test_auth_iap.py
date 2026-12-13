import time
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import HTTPException
import jwt
import pytest
from core.auth import get_current_user
from core.config import settings


def _generate_es256_jwk_and_token(
    *,
    audience: str,
    issuer: str = "https://cloud.google.com/iap",
    sub: str = "accounts.google.com:123456789",
    email: str = "user@example.com",
) -> tuple[dict, str]:
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_jwk = jwt.algorithms.ECAlgorithm.to_jwk(private_key.public_key(), as_dict=True)
    public_jwk["kid"] = "test-iap-kid-1"
    public_jwk["use"] = "sig"
    public_jwk["alg"] = "ES256"
    jwks = {"keys": [public_jwk]}

    now = int(time.time())
    payload = {
        "iss": issuer,
        "aud": audience,
        "sub": sub,
        "email": email,
        "iat": now - 10,
        "exp": now + 300,
    }
    token = jwt.encode(payload, private_key, algorithm="ES256", headers={"kid": "test-iap-kid-1"})
    return jwks, token


def test_iap_jwt_es256_jwk_valid_token(monkeypatch):
    """[REQ-F-313-02] ES256署名済みIAP JWTがJWK検証を通過しAuthenticatedUserを返すこと"""
    audience = "/projects/123456/global/backendServices/7890"
    monkeypatch.setattr(settings, "DEBUG", False)
    monkeypatch.setattr(settings, "ALLOW_LOCAL_AUTH_BYPASS", False)
    monkeypatch.setattr(settings, "IAP_AUDIENCE", audience)

    jwks, token = _generate_es256_jwk_and_token(audience=audience)

    with patch("jwt.PyJWKClient.fetch_data", return_value=jwks):
        user = get_current_user(x_goog_iap_jwt_assertion=token)

    assert user.user_id == "accounts.google.com:123456789"
    assert user.email == "user@example.com"


def test_iap_jwt_invalid_issuer_rejected(monkeypatch):
    """[REQ-F-313-02] 不正なissを持つES256署名済みJWTが401で拒否されること"""
    audience = "/projects/123456/global/backendServices/7890"
    monkeypatch.setattr(settings, "DEBUG", False)
    monkeypatch.setattr(settings, "ALLOW_LOCAL_AUTH_BYPASS", False)
    monkeypatch.setattr(settings, "IAP_AUDIENCE", audience)

    jwks, token = _generate_es256_jwk_and_token(
        audience=audience,
        issuer="https://evil.example.com",
    )

    with patch("jwt.PyJWKClient.fetch_data", return_value=jwks):
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(x_goog_iap_jwt_assertion=token)

    assert exc_info.value.status_code == 401


def test_iap_jwt_missing_header_rejected(monkeypatch):
    """[REQ-F-313-02] X-Goog-IAP-JWT-Assertionヘッダー欠落時に401で拒否されること"""
    monkeypatch.setattr(settings, "DEBUG", False)
    monkeypatch.setattr(settings, "ALLOW_LOCAL_AUTH_BYPASS", False)

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(x_goog_iap_jwt_assertion=None)

    assert exc_info.value.status_code == 401
