"""Helpers shared by the Lambda functions."""

import json
import os
from decimal import Decimal
from functools import lru_cache

import boto3


@lru_cache
def links_table():
    """Return the links table. Cached so warm invocations reuse the connection."""
    return boto3.resource("dynamodb").Table(os.environ["LINKS_TABLE"])


def _to_json(value):
    # DynamoDB returns every number as a Decimal
    if isinstance(value, Decimal):
        return int(value)
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def json_response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": os.environ["ALLOWED_ORIGIN"],
        },
        "body": json.dumps(body, default=_to_json),
    }
