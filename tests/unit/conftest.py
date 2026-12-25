import boto3
import pytest
from moto import mock_aws

import common
import process_clicks
import redirect

REGION = "eu-west-3"


@pytest.fixture(autouse=True)
def aws(monkeypatch):
    """Fake AWS with the two tables and the queue, recreated for every test."""
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", REGION)
    monkeypatch.setenv("LINKS_TABLE", "links")
    monkeypatch.setenv("CLICK_EVENTS_TABLE", "click-events")
    monkeypatch.setenv("API_BASE_URL", "https://api.test/dev")
    monkeypatch.setenv("ALLOWED_ORIGIN", "http://site.test")

    for cached in (common.links_table, redirect.sqs_client, process_clicks.dynamodb_client):
        cached.cache_clear()

    with mock_aws():
        dynamodb = boto3.client("dynamodb")
        for table, key in (("links", "code"), ("click-events", "message_id")):
            dynamodb.create_table(
                TableName=table,
                BillingMode="PAY_PER_REQUEST",
                KeySchema=[{"AttributeName": key, "KeyType": "HASH"}],
                AttributeDefinitions=[{"AttributeName": key, "AttributeType": "S"}],
            )
        queue_url = boto3.client("sqs").create_queue(QueueName="clicks")["QueueUrl"]
        monkeypatch.setenv("CLICKS_QUEUE_URL", queue_url)
        yield


@pytest.fixture
def link():
    item = {
        "code": "abc1234",
        "url": "https://example.com/page",
        "clicks": 0,
        "created_at": "2026-01-01T10:00:00+00:00",
    }
    common.links_table().put_item(Item=item)
    return item
