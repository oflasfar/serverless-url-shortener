import json

import get_stats


def get(code):
    return get_stats.lambda_handler({"pathParameters": {"code": code}}, None)


def test_returns_the_stats(link):
    response = get(link["code"])

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {**link, "last_clicked_at": None}


def test_unknown_code_returns_404():
    assert get("unknown")["statusCode"] == 404
