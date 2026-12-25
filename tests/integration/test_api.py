"""End-to-end test against the stack deployed on LocalStack (run `make apply` first)."""

import json
import subprocess
import time
from pathlib import Path

import pytest
import requests

TERRAFORM_DIR = Path(__file__).parents[2] / "terraform"
TARGET = "https://example.com/some/page?a=1&b=2"
# The first call of each function starts a container, which can be slow
TIMEOUT = 60


@pytest.fixture(scope="module")
def outputs():
    result = subprocess.run(
        ["terraform", f"-chdir={TERRAFORM_DIR}", "output", "-json"],
        check=True,
        capture_output=True,
        text=True,
    )
    return {name: output["value"] for name, output in json.loads(result.stdout).items()}


@pytest.fixture(scope="module")
def api(outputs):
    return outputs["api_url"]


def create_link(api):
    response = requests.post(f"{api}/links", json={"url": TARGET}, timeout=TIMEOUT)
    assert response.status_code == 201, response.text
    return response.json()


def get_stats(api, code):
    response = requests.get(f"{api}/stats/{code}", timeout=TIMEOUT)
    assert response.status_code == 200, response.text
    return response.json()


def test_create_click_and_count(api):
    link = create_link(api)
    assert get_stats(api, link["code"])["clicks"] == 0

    for _ in range(3):
        response = requests.get(link["short_url"], allow_redirects=False, timeout=TIMEOUT)
        assert response.status_code == 302, response.text
        assert response.headers["Location"] == TARGET

    # Clicks go through SQS, so the counter is updated a few seconds later
    deadline = time.monotonic() + 90
    while (stats := get_stats(api, link["code"]))["clicks"] < 3 and time.monotonic() < deadline:
        time.sleep(1)
    assert stats["clicks"] == 3
    assert stats["last_clicked_at"]


def test_invalid_url_is_rejected(api):
    response = requests.post(f"{api}/links", json={"url": "ftp://nope"}, timeout=TIMEOUT)
    assert response.status_code == 400


@pytest.mark.parametrize("path", ["/unknown", "/stats/unknown"])
def test_unknown_code_returns_404(api, path):
    assert requests.get(f"{api}{path}", timeout=TIMEOUT).status_code == 404


def test_website_is_online_and_knows_the_api(outputs):
    page = requests.get(outputs["site_url"], timeout=TIMEOUT)
    assert page.status_code == 200
    assert "<title>URL shortener</title>" in page.text

    config = requests.get(f"{outputs['site_url']}/config.js", timeout=TIMEOUT)
    assert outputs["api_url"] in config.text


def test_website_can_call_the_api(outputs):
    origin = {"Origin": outputs["site_url"]}
    preflight = requests.options(
        f"{outputs['api_url']}/links",
        headers={
            **origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
        timeout=TIMEOUT,
    )
    assert preflight.ok
    assert preflight.headers["Access-Control-Allow-Origin"] == outputs["site_url"]

    response = requests.post(
        f"{outputs['api_url']}/links", json={"url": TARGET}, headers=origin, timeout=TIMEOUT
    )
    assert response.headers["Access-Control-Allow-Origin"] == outputs["site_url"]
