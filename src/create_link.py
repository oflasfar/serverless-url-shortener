"""POST /links: store a URL and return its short code."""

import base64
import json
import logging
import os
import secrets
import string
from datetime import UTC, datetime
from urllib.parse import urlsplit

from botocore.exceptions import ClientError

from common import json_response, links_table

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 7
MAX_ATTEMPTS = 5
MAX_URL_LENGTH = 2048


def is_valid_url(url):
    if not isinstance(url, str) or len(url) > MAX_URL_LENGTH:
        return False
    # The URL ends up in a Location header: printable ASCII only, no spaces
    if not all("!" <= char <= "~" for char in url):
        return False
    try:
        parts = urlsplit(url)
        return parts.scheme in ("http", "https") and bool(parts.hostname)
    except ValueError:
        return False


def read_url(event):
    """Return the "url" field of the JSON body, or None if the body is unusable."""
    body = event.get("body") or ""
    try:
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body)
        payload = json.loads(body)
    except ValueError:
        return None
    return payload.get("url") if isinstance(payload, dict) else None


def save_link(url):
    """Save the URL under a new random code. Never overwrites an existing link."""
    for _ in range(MAX_ATTEMPTS):
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        try:
            links_table().put_item(
                Item={
                    "code": code,
                    "url": url,
                    "clicks": 0,
                    "created_at": datetime.now(UTC).isoformat(timespec="seconds"),
                },
                ConditionExpression="attribute_not_exists(code)",
            )
            return code
        except ClientError as error:
            if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
            logger.warning("code collision, retrying")
    raise RuntimeError("could not find a free code")


def lambda_handler(event, _context):
    url = read_url(event)
    if not is_valid_url(url):
        return json_response(400, {"error": "url must be a valid http(s) URL"})

    code = save_link(url)
    logger.info("created link %s", code)
    return json_response(
        201,
        {"code": code, "short_url": f"{os.environ['API_BASE_URL']}/{code}", "url": url},
    )
