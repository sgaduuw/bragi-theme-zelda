"""What bragi's own templates and content expect every theme to have."""

from __future__ import annotations

import re

import pytest
from bragi.core.models.page import Page, PageKind, PageStatus
from bragi.core.models.post import Post, PostStatus
from bragi.core.models.site import Site
from bragi.core.models.tag import Tag
from bragi.core.models.user import User

from tests.integration.test_walkthrough_pages import client  # noqa: F401

HOST = {"Host": "zelda.test"}


@pytest.fixture
def site(client, db_session) -> Site:  # noqa: F811
    site = db_session.query(Site).one()
    site.canonical_url = "https://zelda.test/"
    db_session.commit()
    return site


def _set_home(db_session, site: Site, **fields: object) -> None:
    fields = {"status": PageStatus.PUBLISHED, **fields}
    page = Page(
        site_id=site.id,
        slug="home",
        title="Home",
        author_id=site.owner_user_id,
        **fields,
    )
    db_session.add(page)
    db_session.flush()
    site.home_page_id = page.id
    db_session.commit()


def _head(client, path: str = "/") -> str:  # noqa: F811
    resp = client.get(path, headers=HOST)
    assert resp.status_code == 200
    return resp.text.partition("</head>")[0]


def test_home_without_a_home_page_has_its_address(client, site) -> None:  # noqa: F811
    head = _head(client)
    assert '<link rel="canonical" href="https://zelda.test/">' in head
    assert 'name="description"' not in head


def test_home_has_no_address_when_the_site_has_none(client) -> None:  # noqa: F811
    assert 'rel="canonical"' not in _head(client)


def test_home_uses_the_home_pages_own_metadata(client, db_session, site) -> None:  # noqa: F811
    _set_home(db_session, site, meta_description="All my maps", noindex=True)
    head = _head(client)
    assert '<link rel="canonical" href="https://zelda.test/">' in head
    assert '<meta name="description" content="All my maps">' in head
    assert '<meta name="robots" content="noindex">' in head


def test_a_draft_home_page_stays_private(client, db_session, site) -> None:  # noqa: F811
    _set_home(db_session, site, meta_description="Secret", status=PageStatus.DRAFT)
    head = _head(client)
    assert "Secret" not in head
    assert '<link rel="canonical" href="https://zelda.test/">' in head


def test_every_page_links_to_the_owners_profiles(client, db_session) -> None:  # noqa: F811
    page = client.get("/links-awakening/", headers=HOST).text
    assert 'class="profile-links"' not in page
    db_session.query(User).one().profile_links = [
        {"label": "Mastodon", "url": "https://m.example/@o"}
    ]
    db_session.commit()
    footer = client.get("/links-awakening/", headers=HOST).text.partition("<footer")[2]
    assert re.search(r'href="https://m\.example/@o"\s+rel="me">Mastodon<', footer)


def test_head_names_the_generator(client) -> None:  # noqa: F811
    assert '<meta name="generator" content="Bragi">' in _head(client)


def test_a_tag_page_links_its_own_feed(client, db_session, site) -> None:  # noqa: F811
    db_session.add(
        Page(
            site_id=site.id,
            slug="blog",
            title="Blog",
            kind=PageKind.POST_INDEX,
            status=PageStatus.PUBLISHED,
            author_id=site.owner_user_id,
        )
    )
    tag = Tag(site_id=site.id, slug="maps", label="Maps")
    post = Post(
        site_id=site.id,
        slug="one",
        title="One",
        status=PostStatus.PUBLISHED,
        author_id=site.owner_user_id,
    )
    post.tags.append(tag)
    db_session.add_all([tag, post])
    db_session.commit()
    feeds = re.findall(
        r'application/atom\+xml"[^>]* href="([^"]+)"', _head(client, "/blog/tag/maps/")
    )
    assert feeds[0] == "/feed.xml"
    assert feeds[1].endswith("/blog/tag/maps/feed.xml")
    assert client.get(feeds[1], headers=HOST).status_code == 200


def test_a_resume_page_loads_its_styles(client, db_session, site) -> None:  # noqa: F811
    db_session.add(
        Page(
            site_id=site.id,
            slug="cv",
            title="CV",
            kind=PageKind.RESUME,
            status=PageStatus.PUBLISHED,
            author_id=site.owner_user_id,
        )
    )
    db_session.commit()
    sheets = re.findall(r'rel="stylesheet" href="([^"]+)"', _head(client, "/cv/"))
    assert any(sheet.endswith("/resume.css") for sheet in sheets)
    for sheet in sheets:
        assert client.get(sheet, headers=HOST).status_code == 200, sheet


def test_every_callout_type_has_a_colour(client) -> None:  # noqa: F811
    from bragi.contrib.callouts.directive import CALLOUT_TYPES

    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    for name in CALLOUT_TYPES:
        assert re.search(
            rf"\.callout--{name}\b[^{{}}]*{{[^}}]*--callout-accent:", css
        ), name
