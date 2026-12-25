import base64
import json

import pytest

import create_link
from common import links_table


def post(body):
    return create_link.lambda_handler({"body": body}, None)


def test_creates_a_link():
    response = post(json.dumps({"url": "https://example.com/page"}))

    body = json.loads(response["body"])
    assert response["statusCode"] == 201
    assert response["headers"]["Access-Control-Allow-Origin"] == "http://site.test"
    assert body["short_url"] == f"https://api.test/dev/{body['code']}"
    item = links_table().get_item(Key={"code": body["code"]})["Item"]
    assert item["url"] == "https://example.com/page"
    assert item["clicks"] == 0


def test_accepts_a_base64_body():
    encoded = base64.b64encode(b'{"url": "https://example.com"}').decode()
    response = create_link.lambda_handler({"body": encoded, "isBase64Encoded": True}, None)
    assert response["statusCode"] == 201


@pytest.mark.parametrize(
    "body",
    [
        None,
        "not json",
        "[]",
        "{}",
        '{"url": 42}',
        '{"url": "example.com"}',
        '{"url": "javascript:alert(1)"}',
        '{"url": "https://"}',
        '{"url": "http://[broken"}',
        '{"url": "https://example.com/\\r\\nSet-Cookie: a=b"}',
        json.dumps({"url": "https://example.com/" + "a" * 2048}),
    ],
)
def test_rejects_invalid_input(body):
    assert post(body)["statusCode"] == 400


def test_retries_when_the_code_is_taken(link, monkeypatch):
    letters = iter("abc1234" + "new5678")
    monkeypatch.setattr(create_link.secrets, "choice", lambda _: next(letters))

    response = post('{"url": "https://other.example"}')

    assert json.loads(response["body"])["code"] == "new5678"
    # The existing link was not overwritten
    assert links_table().get_item(Key={"code": "abc1234"})["Item"]["url"] == link["url"]
