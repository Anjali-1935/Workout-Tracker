from datetime import date, timedelta
from services.progress_service import get_daily_summary, get_weekly_summary


def test_daily_summary_uses_today_by_default(monkeypatch):
    import services.progress_service as module
    captured = {}

    def fake_summary(start_date, end_date):
        captured["dates"] = (start_date, end_date)
        return {"total_workouts": 0, "total_duration": 0}

    monkeypatch.setattr(module, "_summary_for_range", fake_summary)
    result = get_daily_summary()

    assert captured["dates"] == (date.today(), date.today())
    assert result["total_workouts"] == 0


def test_weekly_summary_covers_seven_calendar_days(monkeypatch):
    import services.progress_service as module
    captured = {}

    def fake_summary(start_date, end_date):
        captured["dates"] = (start_date, end_date)
        return {"total_workouts": 0, "total_duration": 0}

    monkeypatch.setattr(module, "_summary_for_range", fake_summary)
    get_weekly_summary(date(2026, 12, 14))

    assert captured["dates"] == (date(2026, 12, 8), date(2026, 12, 14))
