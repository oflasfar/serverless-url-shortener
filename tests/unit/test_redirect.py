import json
import os

import boto3

import redirect


def get(code):
    return redirect.lambda_handler({"pathParameters": {"code": code}}, None)


def queued_messages():
    response = boto3.client("sqs").receive_message(
        QueueUrl=os.environ["CLICKS_QUEUE_URL"], MaxNumberOfMessages=10
    )
    return [json.loads(message["Body"]) for message in response.get("Messages", [])]


def test_redirects_and_queues_the_click(link):
    response = get(link["code"])

    assert response["statusCode"] == 302
    assert response["headers"]["Location"] == link["url"]
    assert response["headers"]["Cache-Control"] == "no-store"
    assert [message["code"] for message in queued_messages()] == [link["code"]]


def test_unknown_code_returns_404():
    assert get("unknown")["statusCode"] == 404
    assert queued_messages() == []


def test_still_redirects_when_the_queue_is_down(link):
    boto3.client("sqs").delete_queue(QueueUrl=os.environ["CLICKS_QUEUE_URL"])

    assert get(link["code"])["statusCode"] == 302
