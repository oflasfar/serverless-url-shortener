"""SQS consumer: add click events to the counter of each link."""

import json
import logging
import os
import time
from functools import lru_cache

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Must be longer than the retention of the queue and of its dead-letter queue (14 days)
EVENT_TTL_SECONDS = 15 * 24 * 3600


@lru_cache
def dynamodb_client():
    return boto3.client("dynamodb")


def count_click(message_id, click):
    """Count a click exactly once.

    SQS can deliver the same message twice. The message ID is saved in the same
    transaction as the counter update, so a second delivery changes nothing.
    """
    try:
        dynamodb_client().transact_write_items(
            TransactItems=[
                {
                    "Put": {
                        "TableName": os.environ["CLICK_EVENTS_TABLE"],
                        "Item": {
                            "message_id": {"S": message_id},
                            "expires_at": {"N": str(int(time.time()) + EVENT_TTL_SECONDS)},
                        },
                        "ConditionExpression": "attribute_not_exists(message_id)",
                    }
                },
                {
                    "Update": {
                        "TableName": os.environ["LINKS_TABLE"],
                        "Key": {"code": {"S": click["code"]}},
                        "UpdateExpression": "ADD clicks :one SET last_clicked_at = :at",
                        "ConditionExpression": "attribute_exists(code)",
                        "ExpressionAttributeValues": {
                            ":one": {"N": "1"},
                            ":at": {"S": click["clicked_at"]},
                        },
                    }
                },
            ]
        )
    except ClientError as error:
        reasons = [r.get("Code") for r in error.response.get("CancellationReasons", [])]
        if "ConditionalCheckFailed" not in reasons:
            raise
        # Already counted, or the link no longer exists: retrying would not help
        logger.info("skipped message %s: %s", message_id, reasons)


def lambda_handler(event, _context):
    failures = []
    for record in event["Records"]:
        try:
            count_click(record["messageId"], json.loads(record["body"]))
        except Exception:
            # Report only this message as failed, so SQS does not redeliver the others
            logger.exception("could not process message %s", record["messageId"])
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}
