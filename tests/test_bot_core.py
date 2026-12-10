"""Regression tests for BENTECH's deterministic core behavior."""

import os
from types import SimpleNamespace

os.environ.setdefault("BOT_TOKEN", "123456:unit-test-token")

import main  # noqa: E402


def test_format_news_escapes_html_in_title_and_source():
    result = main.format_news(
        [{"title": "<breaking>", "url": "https://example.com/story", "source": "A&B <News>"}]
    )
    assert "&lt;breaking&gt;" in result
    assert "A&amp;B &lt;News&gt;" in result
    assert 'href="https://example.com/story"' in result


def test_format_news_empty_list_has_fallback_message():
    assert main.format_news([]) == "در حال حاضر خبر تازه‌ای دریافت نشد."


def test_user_preferences_persist_in_sqlite(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.sqlite3"))
    main.init_db()
    user = SimpleNamespace(id=42, first_name="Test", username="tester")

    main.register_user(user)
    main.set_city(user.id, "Qazvin")
    main.set_subscription(user.id, False)
    main.register_user(user)

    assert main.get_city(user.id) == "Qazvin"
    assert main.recipients() == []
    assert main.stats() == (1, 0)


def test_unknown_user_has_no_saved_city(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.sqlite3"))
    main.init_db()

    assert main.get_city(999) == ""



def test_new_user_is_not_subscribed_by_default(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "test.sqlite3"))
    main.init_db()
    user = SimpleNamespace(id=77, first_name="New", username="new_user")

    main.register_user(user)

    assert main.stats() == (1, 0)
    assert main.recipients() == []


def test_format_news_escapes_unsafe_url_attributes():
    result = main.format_news(
        [{"title": "News", "url": 'https://example.com/" onmouseover="alert(1)',
          "source": "Source"}]
    )
    assert 'onmouseover=&quot;alert(1)' in result
