# ruff: noqa: F811 (the imported `client` fixture)
"""Every file that theme.css names is served."""

import re

from tests.integration.test_walkthrough_pages import client  # noqa: F401

HOST = {"Host": "zelda.test"}


def test_every_file_in_the_stylesheet_exists(client) -> None:
    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    urls = set(re.findall(r'url\("([^"]+)"\)', css))
    assert len(urls) >= 5
    missing = [u for u in urls if client.get(u, headers=HOST).status_code != 200]
    assert missing == []
