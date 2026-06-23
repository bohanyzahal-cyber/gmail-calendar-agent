from src import config, llm
from src.calendar_client import MockCalendarClient, get_calendar_client
from src.gmail_client import MockGmailClient, get_gmail_client
from src.models import Email


def test_default_mode_is_mock(monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    assert config.get_mode() == "mock"
    assert config.is_live() is False


def test_live_mode_flag(monkeypatch):
    monkeypatch.setenv("AGENT_MODE", "live")
    assert config.is_live() is True


def test_factories_return_mock_by_default(monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    assert isinstance(get_calendar_client(), MockCalendarClient)
    assert isinstance(get_gmail_client(), MockGmailClient)


def _email(body: str) -> Email:
    return Email(id="x", sender="A <a@b.com>", subject="let's meet", body=body)


def test_llm_resolves_today_hebrew():
    x = llm.classify(_email("בוא ניפגש היום בשעה 10:00"))
    assert x.start_iso == "2026-06-23T10:00:00+03:00"


def test_llm_resolves_tomorrow_hebrew():
    x = llm.classify(_email("ניפגש מחר בשעה 09:00"))
    assert x.start_iso == "2026-06-24T09:00:00+03:00"


def test_run_main_mock_mode(monkeypatch, capsys):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    monkeypatch.setattr("sys.argv", ["run"])
    from src import run
    run.main()
    out = capsys.readouterr().out
    assert "mode=mock" in out
    assert "ignored" in out  # the non-meeting emails were triaged out
