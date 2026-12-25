import json

import process_clicks
from common import links_table

CLICKED_AT = "2026-01-02T10:00:00+00:00"


def record(message_id, code="abc1234"):
    return {
        "messageId": message_id,
        "body": json.dumps({"code": code, "clicked_at": CLICKED_AT}),
    }


def process(*records):
    return process_clicks.lambda_handler({"Records": list(records)}, None)


def saved_link():
    return links_table().get_item(Key={"code": "abc1234"})["Item"]


def test_counts_every_click(link):
    assert process(record("1"), record("2")) == {"batchItemFailures": []}
    assert saved_link()["clicks"] == 2
    assert saved_link()["last_clicked_at"] == CLICKED_AT


def test_counts_a_redelivered_message_once(link):
    process(record("1"))
    assert process(record("1")) == {"batchItemFailures": []}
    assert saved_link()["clicks"] == 1


def test_ignores_clicks_on_a_missing_link():
    assert process(record("1", code="missing")) == {"batchItemFailures": []}
    # The worker must not create a half-empty link
    assert "Item" not in links_table().get_item(Key={"code": "missing"})


def test_reports_only_the_failed_message(link):
    broken = {"messageId": "bad", "body": "not json"}

    assert process(broken, record("1")) == {"batchItemFailures": [{"itemIdentifier": "bad"}]}
    assert saved_link()["clicks"] == 1


def test_database_errors_are_retried(link, monkeypatch):
    monkeypatch.setenv("LINKS_TABLE", "does-not-exist")

    assert process(record("1")) == {"batchItemFailures": [{"itemIdentifier": "1"}]}
