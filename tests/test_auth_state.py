from app.auth import state


def test_oauth_state_is_bound_to_its_session():
    token = state.generate_state("browser-session")

    assert state.verify_state(token, "browser-session") is True
    assert state.verify_state(token, "another-session") is False


def test_oauth_state_rejects_malformed_and_expired_tokens(monkeypatch):
    assert state.verify_state("not-a-valid-state", "browser-session") is False

    monkeypatch.setattr(state.time, "time", lambda: 10_000)
    expired_token = f"nonce.9000.{ '0' * 64 }"
    assert state.verify_state(expired_token, "browser-session") is False
