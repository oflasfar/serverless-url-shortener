"""GET /stats/{code}: return the statistics of a link."""

from common import json_response, links_table


def lambda_handler(event, _context):
    code = event["pathParameters"]["code"]
    link = links_table().get_item(Key={"code": code}).get("Item")
    if link is None:
        return json_response(404, {"error": "link not found"})

    return json_response(
        200,
        {
            "code": link["code"],
            "url": link["url"],
            "clicks": link["clicks"],
            "created_at": link["created_at"],
            "last_clicked_at": link.get("last_clicked_at"),
        },
    )
