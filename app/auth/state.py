import hmac
import hashlib
import secrets
import time
import os


STATE_SECRET = os.getenv("SECRET_KEY").encode()
STATE_TTL_SECONDS = 300


def generate_state(session_id: str):
    nonce = secrets.token_urlsafe(16)
    timestamp = str(int(time.time()))

    message = f"{nonce}.{timestamp}.{session_id}".encode()
    signature = hmac.new(STATE_SECRET, message, hashlib.sha256).hexdigest()

    return f"{nonce}.{timestamp}.{signature}"


def verify_state(state: str, session_id: str):
    try:
        nonce, timestamp, received_sig = state.split(".")
    except ValueError:
        return False
    
    try:
        issued_at = int(timestamp)
    except ValueError:
        return False
    
    if time.time() - issued_at > STATE_TTL_SECONDS:
        return False
    
    message = f"{nonce}.{timestamp}.{session_id}".encode()
    expected_sig = hmac.new(STATE_SECRET, message, hashlib.sha256).hexdigest()

    return hmac.compare_digest(received_sig, expected_sig)