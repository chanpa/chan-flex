import pytest
from datetime import datetime, timedelta, timezone
from freezegun import freeze_time
from jose import jwt
from uuid import uuid4, UUID
from app.auth import jwt as jwt_module

# dont set to the value from auth.jwt. We want test to break if it changes
CURRENT_ACCESS_TOKEN_EXPIRATION = 15
CURRENT_ALGORITHM = "HS256"


@freeze_time("2025-01-01")
def test_create_access_token():
    test_user_id = uuid4()
    token = jwt_module.create_access_token(test_user_id)
    payload = jwt.decode(
        token,
        jwt_module.SECRET_KEY,
        algorithms=[jwt_module.ALGORITHM]
    )

    assert payload["sub"] == str(test_user_id)
    assert payload["exp"] == (datetime.now(timezone.utc) + timedelta(minutes=CURRENT_ACCESS_TOKEN_EXPIRATION)).timestamp()
    assert payload["type"] == "access"


def test_verify_access_token():
    test_user_id = uuid4()
    token = jwt_module.create_access_token(test_user_id)
    user_id = jwt_module.verify_access_token(token)
    assert user_id == test_user_id


def test_verify_access_token_reject_wrong_type():
    test_user_id = uuid4()
    payload = {
        "sub": str(test_user_id),
        "type": "refresh",
        "exp": datetime.now(timezone.utc) + timedelta(15)
    }
    token = jwt.encode(payload, jwt_module.SECRET_KEY, algorithm=CURRENT_ALGORITHM)

    with pytest.raises(Exception) as exc_info:
        jwt_module.verify_access_token(token)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid or expired token"


def test_verify_access_token_expired_token():
    test_user_id = uuid4()
    payload = {
        "sub": str(test_user_id),
        "type": "access",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=20)
    }
    token = jwt.encode(payload, jwt_module.SECRET_KEY, algorithm=CURRENT_ALGORITHM)

    with pytest.raises(Exception) as exc_info:
        jwt_module.verify_access_token(token)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid or expired token"