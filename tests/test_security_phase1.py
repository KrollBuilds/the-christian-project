from concurrent.futures import ThreadPoolExecutor

import pytest

from app.limits import reserve


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("QUESTION_DB", str(tmp_path / "usage.db"))
    monkeypatch.setenv("SESSION_HOURLY_LIMIT", "20")
    monkeypatch.setenv("DAILY_QUESTION_LIMIT", "200")


def test_hour(monkeypatch):
    monkeypatch.setenv("SESSION_HOURLY_LIMIT", "1")
    session = {}
    assert reserve(session, 0) is None
    assert "hourly" in reserve(session, 3599)
    assert reserve({}, 3599) is None
    assert reserve(session, 3600) is None


def test_minute():
    session = {}
    for i in range(10):
        assert reserve(session, i) is None
    assert "minute" in reserve(session, 59)
    assert reserve(session, 60) is None


def test_global_atomic_and_utc_reset(monkeypatch):
    monkeypatch.setenv("DAILY_QUESTION_LIMIT", "3")
    with ThreadPoolExecutor(8) as pool:
        assert list(pool.map(lambda _: reserve({}, 86399), range(20))).count(None) == 3
    assert reserve({}, 86400) is None


def test_invalid_cap_fails_closed(monkeypatch):
    monkeypatch.setenv("DAILY_QUESTION_LIMIT", "oops")
    assert reserve({}, 42)


def test_streamlit_denial_precedes_client(monkeypatch):
    from pathlib import Path
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest

    monkeypatch.delenv("SAMPLE_DEMO", raising=False)
    monkeypatch.setenv("DAILY_QUESTION_LIMIT", "0")
    monkeypatch.setenv("OPENAI_API_KEY", "your-key-here")
    with patch("openai.OpenAI") as client:
        app = AppTest.from_file(str(Path("app/Home.py").resolve()), default_timeout=90).run()
        assert not app.exception
        app.chat_input[0].set_value("What is grace?").run()
        assert not app.exception
        assert any("midnight UTC" in w.value for w in app.warning)
        client.assert_not_called()
