from app.auth import state


def test_oauth_state_is_bound_to_its_session_and_signing_key():
    token = state.generate_state("browser-session", "first-key")

    assert state.verify_state(token, "browser-session", "first-key")
    assert not state.verify_state(token, "another-session", "first-key")
    assert not state.verify_state(token, "browser-session", "second-key")


def test_oauth_state_rejects_malformed_and_expired_tokens(monkeypatch):
    assert not state.verify_state("not-a-valid-state", "browser-session", "key")

    monkeypatch.setattr(state.time, "time", lambda: 9000)
    expired_token = state.generate_state("browser-session", "key")
    monkeypatch.setattr(state.time, "time", lambda: 10_000)
    assert not state.verify_state(expired_token, "browser-session", "key")
