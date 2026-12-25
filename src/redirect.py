"""GET /{code}: redirect to the original URL and queue a click event."""

import json
import logging
import os
from datetime import UTC, datetime
from functools import lru_cache

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from common import json_response, links_table

logger = logging.getLogger()
logger.setLevel(logging.INFO)


@lru_cache
def sqs_client():
    return boto3.client("sqs")


def queue_click(code):
    message = {"code": code, "clicked_at": datetime.now(UTC).isoformat(timespec="seconds")}
    try:
        sqs_client().send_message(
            QueueUrl=os.environ["CLICKS_QUEUE_URL"], MessageBody=json.dumps(message)
        )
    except (BotoCoreError, ClientError):
        # Losing one click is better than breaking the redirect for the visitor
        logger.exception("could not queue click for %s", code)


def lambda_handler(event, _context):
    code = event["pathParameters"]["code"]
    link = links_table().get_item(Key={"code": code}).get("Item")
    if link is None:
        return json_response(404, {"error": "link not found"})

    queue_click(code)
    return {
        "statusCode": 302,
        # no-store: a cached redirect would never reach us and would not be counted
        "headers": {"Location": link["url"], "Cache-Control": "no-store"},
        "body": "",
    }
