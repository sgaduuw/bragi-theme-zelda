# ruff: noqa: F811 (the imported `client` fixture)
"""What bragi's own templates and content expect every theme to have."""

from __future__ import annotations

import re

import pytest
from bragi.core.models.attachment import Attachment
from bragi.core.models.page import Page, PageKind, PageStatus
from bragi.core.models.post import Post, PostStatus
from bragi.core.models.site import Site
from bragi.core.models.tag import Tag
from bragi.core.models.user import User

from tests.integration.test_walkthrough_pages import client  # noqa: F401

HOST = {"Host": "zelda.test"}


@pytest.fixture
def site(client, db_session) -> Site:
    site = db_session.query(Site).one()
    site.canonical_url = "https://zelda.test/"
    db_session.commit()
    return site


def _set_home(db_session, site: Site, **fields: object) -> None:
    page = Page(
        site_id=site.id,
        slug="home",
        title="Home",
        author_id=site.owner_user_id,
        status=PageStatus.PUBLISHED,
        **fields,
    )
    db_session.add(page)
    db_session.flush()
    site.home_page_id = page.id
    db_session.commit()


def _head(client, path: str = "/") -> str:
    resp = client.get(path, headers=HOST)
    assert resp.status_code == 200
    return resp.text.partition("</head>")[0]


def test_home_without_a_home_page_has_its_address(client, site) -> None:
    head = _head(client)
    assert '<link rel="canonical" href="https://zelda.test/">' in head
    assert 'name="description"' not in head


def test_home_has_no_address_when_the_site_has_none(client) -> None:
    assert 'rel="canonical"' not in _head(client)


def test_home_uses_the_home_pages_own_metadata(client, db_session, site) -> None:
    _set_home(db_session, site, meta_description="All my maps", noindex=True)
    head = _head(client)
    assert '<link rel="canonical" href="https://zelda.test/">' in head
    assert '<meta name="description" content="All my maps">' in head
    assert '<meta name="robots" content="noindex">' in head


def test_home_follows_a_canonical_address_elsewhere(client, db_session, site) -> None:
    _set_home(db_session, site, canonical_url="https://elsewhere.example/maps/")
    assert '<link rel="canonical" href="https://elsewhere.example/maps/">' in _head(
        client
    )


def test_a_profile_as_home_page_is_described_by_the_bio(
    client, db_session, site
) -> None:
    db_session.query(User).one().bio = "I map dungeons"
    _set_home(db_session, site, kind=PageKind.PROFILE)
    assert '<meta name="description" content="I map dungeons">' in _head(client)


def test_another_kind_of_home_page_does_not_render_the_bio(
    client, db_session, site, monkeypatch
) -> None:
    # Rendering a bio can call an outside service, for an embed in it.
    def fail(_user: object) -> None:
        raise AssertionError("rendered the bio")

    monkeypatch.setattr("bragi.core.profiles.profile_view", fail)
    _set_home(db_session, site)
    _head(client)


@pytest.mark.parametrize("why", ["draft", "other site"])
def test_a_home_page_visitors_cannot_see_stays_private(
    client, db_session, site, why
) -> None:
    _set_home(db_session, site, meta_description="Secret")
    page = db_session.get(Page, site.home_page_id)
    if why == "draft":
        page.status = PageStatus.DRAFT
    else:
        other = Site(
            hostname="other.test",
            slug="other",
            title="Other",
            owner_user_id=site.owner_user_id,
        )
        db_session.add(other)
        db_session.flush()
        page.site_id = other.id
    db_session.commit()
    head = _head(client)
    assert "Secret" not in head
    assert '<link rel="canonical" href="https://zelda.test/">' in head


def test_every_page_links_to_the_owners_profiles(client, db_session) -> None:
    page = client.get("/links-awakening/", headers=HOST).text
    assert 'class="profile-links"' not in page
    db_session.query(User).one().profile_links = [
        {"label": "Mastodon", "url": "https://m.example/@o"}
    ]
    db_session.commit()
    footer = client.get("/links-awakening/", headers=HOST).text.partition("<footer")[2]
    assert re.search(r'href="https://m\.example/@o"\s+rel="me">Mastodon<', footer)


def test_head_names_the_generator(client) -> None:
    assert '<meta name="generator" content="Bragi">' in _head(client)


def test_a_tag_page_links_its_own_feed(client, db_session, site) -> None:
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


def test_a_resume_page_loads_its_styles(client, db_session, site) -> None:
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


def test_every_callout_type_has_a_colour(client) -> None:
    from bragi.contrib.callouts.directive import CALLOUT_TYPES

    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    for name in CALLOUT_TYPES:
        assert re.search(
            rf"\.callout--{name}\b[^{{}}]*{{[^}}]*--callout-accent:", css
        ), name


def test_every_image_and_embed_class_of_bragi_has_a_style(client) -> None:
    from importlib.resources import files

    bragi = (files("bragi.contrib.theme_default") / "static/theme.css").read_text()
    ours = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    pattern = r"\.(?:bragi-embed|size-|align-|credit)[\w-]*"
    wanted = set(re.findall(pattern, bragi))
    assert {".bragi-embed--youtube", ".size-small", ".align-left", ".credit"} <= wanted
    assert wanted - set(re.findall(pattern, ours)) == set()


def test_a_large_image_stays_inside_the_page(client) -> None:
    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    assert re.search(r"^img \{ max-width: 100%; height: auto; \}", css, re.M)


def test_the_lists_and_dates_of_bragi_have_a_style(client) -> None:
    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    for name in ("post-list", "profile__links", "meta", "excerpt", "footnote-backref"):
        assert re.search(rf"\.{name}\b[^{{}}]*{{", css), name


def test_printing_sets_every_colour_role(client) -> None:
    """In dark mode the roles point at light colours, which paper hides."""
    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    dark = css.partition('[data-theme="gb-pocket"] {')[2].partition("}")[0]
    roles = set(re.findall(r"(--[\w-]+): var\(", dark))
    assert {"--page-fg", "--muted-fg"} <= roles
    printed = client.get("/theme/zelda/static/css/print.css", headers=HOST).text
    values = dict(re.findall(r"(--[\w-]+): (#\w+);", printed))
    assert roles - set(values) == set()
    assert values["--accent-link"] == "#000"
    assert "[data-theme][data-section] {" in printed  # a chosen theme on Ocarina
    for role in roles:
        light = role.endswith("-bg")
        assert values[role] in (("#fff",) if light else ("#000", "#444")), role


def test_printing_leaves_out_what_only_works_on_a_screen(client) -> None:
    printed = client.get("/theme/zelda/static/css/print.css", headers=HOST).text
    hidden = re.search(r"([^{}]*)\{\s*display: none !important;", printed)
    assert hidden is not None
    assert {".bragi-embed-play", ".zzz-anim"} <= set(
        re.findall(r"\.[\w.-]+", hidden[1])
    )


def test_a_wide_table_scrolls_by_itself_on_a_phone(client) -> None:
    css = client.get("/theme/zelda/static/css/theme.css", headers=HOST).text
    rule = r"table:has\(tr > :nth-child\(5\)\) \{ display: block; overflow-x: auto; \}"
    assert re.search(
        r"@media screen and \(max-width: 30rem\) \{\s*\.zelda-prose " + rule, css
    )


def test_the_head_uses_bragis_site_icon(client, db_session, site) -> None:
    if not hasattr(Site, "icon_image_id"):
        pytest.skip("this bragi has no site icon")
    icon = Attachment(
        site_id=site.id,
        filename="icon.png",
        content_type="image/png",
        size_bytes=1,
        storage_key="icon.png",
    )
    db_session.add(icon)
    db_session.flush()
    site.icon_image_id = icon.id
    db_session.commit()
    assert '<link rel="icon" href="/favicon.ico?v=' in _head(client)
