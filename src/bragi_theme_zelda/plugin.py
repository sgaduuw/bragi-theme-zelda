"""bragi_theme_zelda plugin hookimpls.

Registers the Zelda (Link's Awakening) theme via `register_theme`,
exposes `section_helper` + `page_ancestors` to Jinja templates via
`register_template_globals`, and serves the pause-menu inventory homepage
via `resolve_home` when the active site's theme is "zelda". The error
pages are `delivery/error.html`, which bragi renders by itself.
"""

from __future__ import annotations

from collections.abc import Generator
from importlib.resources import files
from pathlib import Path
from typing import Any, ClassVar

import jinja2
from bragi.api import AdminNotice, ThemeSpec, hookimpl
from flask import g, render_template
from werkzeug.wrappers import Response

from bragi_theme_zelda.section import DEFAULT_SECTION_LABELS

# Resolve the package's static/ directory at import time so the path is
# stable even when the package is installed as a zip-imported wheel.
_STATIC_DIR: Path = Path(str(files("bragi_theme_zelda"))) / "static"

# Section slug map: which top-level page-slug maps to which section short
# code. Kept here (not in section.py) because it's site-specific
# configuration, whereas section.py is generic logic.
_SECTION_SLUG_MAP: dict[str, str] = {
    "links-awakening": "la",
    "ocarina-of-time": "oot",
}


class _NullSite:
    """Used by template helpers when no site is in scope (e.g. a bare
    Jinja environment in a unit test).

    Returns an empty extra_settings so the rom-sprite helpers fall
    back to placeholders silently.
    """

    slug: str = ""
    extra_settings: ClassVar[dict[str, str]] = {}


def _section_helper(page: Any) -> tuple[str, str]:
    """Wrapper exposed to Jinja as `section_helper(page)` -> (slug, label).

    Bragi's Page model exposes `parent_id` (FK int) but no `.parent`
    relationship attribute, so we walk the chain by issuing per-step
    queries against the integer FK instead of relying on
    `detect_section`'s `.parent`-attribute walk.

    Yields the section slug + label for whichever top-level page sits at
    the root of the current page's ancestor chain, looked up against
    `_SECTION_SLUG_MAP`. Returns ("", "") when the page is None or its
    root slug isn't a known section.
    """
    if page is None:
        return ("", "")

    # Deferred imports: this module loads at app boot when the bragi DB
    # may not yet be connectable; deferring keeps register_theme cheap.
    from bragi.core.db import SessionLocal
    from bragi.core.models.page import Page as _Page
    from sqlalchemy import select

    root_slug: str = page.slug
    current_parent_id: int | None = page.parent_id
    if current_parent_id is None:
        # Top-level page — its own slug is the root.
        return _resolve_root(root_slug)

    # DB unavailability is fatal here: propagate so Flask returns 500
    # rather than silently mislabelling the section.
    with SessionLocal() as db:
        # 10 is well above any realistic walkthrough depth (~5-7 levels:
        # section -> game -> dungeon -> area -> room -> collectible) and
        # guards against infinite loops on malformed parent_id chains.
        for _ in range(10):
            ancestor = db.execute(
                select(_Page).where(_Page.id == current_parent_id)
            ).scalar_one_or_none()
            if ancestor is None:
                break
            root_slug = ancestor.slug
            if ancestor.parent_id is None:
                break
            current_parent_id = ancestor.parent_id

    return _resolve_root(root_slug)


# Two call sites in _section_helper: the top-level-page early return and
# the post-walk exit. Factoring keeps both branches identical.
def _resolve_root(root_slug: str) -> tuple[str, str]:
    """Map a section-root slug to (section_code, human_label)."""
    section = _SECTION_SLUG_MAP.get(root_slug, "")
    label = DEFAULT_SECTION_LABELS.get(section, "")
    return (section, label)


def _page_ancestors(page: Any) -> list[Any]:
    """Return the chain from the section root down to `page`, inclusive.

    Bragi's Page model exposes `parent_id` but not `.parent`, so we walk
    via SQL the same way `_section_helper` does. Cap the walk at 10 hops
    against malformed parent_id chains.

    Returns an empty list if page is None. The list is ordered root-first
    (suitable for direct iteration in a breadcrumb template).
    """
    if page is None:
        return []

    # Deferred imports for the same reason as _section_helper.
    from bragi.core.db import SessionLocal
    from bragi.core.models.page import Page as _Page
    from sqlalchemy import select

    chain: list[Any] = [page]
    current_parent_id: int | None = page.parent_id
    if current_parent_id is None:
        return chain

    with SessionLocal() as db:
        # 10 is well above any realistic walkthrough depth (~5-7 levels:
        # section -> game -> dungeon -> area -> room -> collectible) and
        # guards against infinite loops on malformed parent_id chains.
        for _ in range(10):
            ancestor = db.execute(
                select(_Page).where(_Page.id == current_parent_id)
            ).scalar_one_or_none()
            if ancestor is None:
                break
            chain.append(ancestor)
            if ancestor.parent_id is None:
                break
            current_parent_id = ancestor.parent_id

    # Walked from leaf to root; reverse so the section root is first.
    chain.reverse()
    return chain


@hookimpl
def register_theme() -> ThemeSpec:
    """Return the Zelda ThemeSpec.

    Sites set `Site.theme = "zelda"` to pick this theme. `template_loader` is
    a PackageLoader rooted at this package's `templates/` directory; the
    delivery app's Jinja chain walks this loader before falling back to
    bragi's default templates, so any template at the same path as a bragi
    template shadows the default.
    """
    return ThemeSpec(
        slug="zelda",
        display_name="Zelda (Link's Awakening)",
        template_loader=jinja2.PackageLoader("bragi_theme_zelda", "templates"),
        static_dir=_STATIC_DIR,
    )


@hookimpl
def register_template_globals(env: jinja2.Environment) -> None:
    """Expose section_helper, page_ancestors, rom_sprite, rom_sprite_url.

    bragi's hookspec mutates the Jinja `env` in place (adding globals,
    filters, or tests). We inject `section_helper(page)` for the OoT
    chrome flip in base.html and `page_ancestors(page)` for the
    breadcrumb partial; both bypass `page.parent` (absent on bragi's
    Page model) by walking `parent_id` via SQL.

    Also exposes the ROM-extracted sprite helpers `rom_sprite(name, alt)`
    (returns a `<picture>` element or a placeholder `<img>`) and
    `rom_sprite_url(name, palette)` (returns the URL string only).

    Note: the hookspec signature is `(env: jinja2.Environment) -> None`,
    not `dict[str, Any]`. The plan's assumed signature differed; this
    implementation matches the actual bragi hookspec.
    """
    from bragi_theme_zelda.template_helpers import make_rom_sprite_helpers

    env.globals["section_helper"] = _section_helper
    env.globals["page_ancestors"] = _page_ancestors

    def _get_current_site() -> Any:
        # bragi puts the current site on flask.g during request resolution.
        # Guard against being called outside an app context (e.g. when the
        # callout-textbox macro is rendered from a unit test that builds a
        # bare Jinja environment): no context means no g, so fall through
        # to the null-site placeholder helpers.
        from flask import has_app_context

        if not has_app_context():
            return _NullSite()
        return getattr(g, "site", None) or _NullSite()

    rom_sprite, rom_sprite_url = make_rom_sprite_helpers(
        get_site=_get_current_site,
    )
    env.globals["rom_sprite"] = rom_sprite
    env.globals["rom_sprite_url"] = rom_sprite_url


@hookimpl(hookwrapper=True)
def resolve_home(site: Any) -> Generator[None]:
    """Pause-menu inventory grid wins at `/` when site.theme == 'zelda'.

    Implemented as a hookwrapper rather than a regular `@hookimpl` because
    bragi's `bragi.contrib.page` plugin's `resolve_home` is also decorated
    `@hookimpl(tryfirst=True)`. Two `tryfirst=True` impls compete on
    plugin-discovery order, which is non-deterministic across entry-point
    loads — surfaced when an operator imported a Ghost site whose
    `home_page_id` mapped to a `Home` page: locally the theme won, on CI
    the page plugin won.

    Hookwrapper sidesteps the ordering question entirely. We let the inner
    chain run (the page plugin's impl resolves its home page, anything
    else returns None), then `force_result` overrides with the pause-menu
    response so the theme wins deterministically. When the theme is not
    active we yield without forcing, so the chain's natural firstresult
    (page plugin's home page, then theme_default's welcome fallback)
    plays out as before.
    """
    if getattr(site, "theme", None) != "zelda":
        yield
        return

    body = render_template(
        "delivery/home/pause_menu.html",
        site=site,
        tiles=_home_tiles_for(site),
        **_home_metadata_for(site),
    )
    # pluggy injects the _Result object into the generator via .send() on
    # the yield; mypy can't see through pluggy's hookwrapper protocol, so
    # type the outcome as Any to access force_result.
    outcome: Any = yield
    outcome.force_result(Response(body, mimetype="text/html"))


def _home_metadata_for(site: Any) -> dict[str, Any]:
    """Return the canonical address, description and noindex for the head of `/`.

    From the site's home page when visitors can see it, the way bragi itself
    would fill them, so the head agrees with the sitemap.
    """
    from bragi.core.db import SessionLocal
    from bragi.core.models.page import Page as _Page
    from bragi.core.models.page import PageKind, PageStatus
    from bragi.core.models.user import User
    from bragi.core.profiles import profile_view
    from bragi.core.seo import effective_metadata

    with SessionLocal() as session:
        page = session.get(_Page, site.home_page_id) if site.home_page_id else None
        if page and page.site_id == site.id and page.status == PageStatus.PUBLISHED:
            is_profile = page.kind == PageKind.PROFILE and page.author_id
            author = session.get(User, page.author_id) if is_profile else None
            metadata = effective_metadata(
                item=page,
                site=site,
                public_path="/",
                db=session,
                page_kind=page.kind,
                profile=profile_view(author) if author else None,
            )
            return {
                "canonical_url": metadata.canonical_url,
                "meta_description": metadata.description,
                "noindex": metadata.noindex,
            }
    return {"canonical_url": f"{site.base_url}/" if site.canonical_url else None}


def _home_tiles_for(site: Any) -> list[dict[str, str]]:
    """Return the inventory-tile dict list rendered on the pause-menu home.

    Each tile carries: slug, title, url, sprite. Lists the children of the
    site's home page; without any, the [LA, OoT, About] pages. Only pages
    that visitors can open, so a fresh site has no tiles, and never the
    home page itself.

    The sprite value is the PNG filename stem under
    `static/sprites/items/`; the template appends `.png`.
    """
    # Deferred imports: this module loads at app boot when the bragi DB may
    # not yet be connectable. Deferring keeps register_theme cheap and
    # mirrors the pattern used in _section_helper above.
    from bragi.core.db import SessionLocal
    from bragi.core.models.page import Page as _Page
    from bragi.core.url import page_url_for, served_page_ids

    fallback: list[dict[str, str]] = [
        {
            "slug": "links-awakening",
            "title": "Link's Awakening",
            "url": "/links-awakening/",
            "sprite": "link_sleeping",
        },
        {
            "slug": "ocarina-of-time",
            "title": "Ocarina of Time",
            "url": "/ocarina-of-time/",
            "sprite": "kokiri_emerald",
        },
        {
            "slug": "about",
            "title": "About",
            "url": "/about/",
            "sprite": "owl_statue",
        },
    ]

    home_id = site.home_page_id
    with SessionLocal() as session:
        served = served_page_ids(session, site)

        def served_below(parent_id: int | None) -> list[Any]:
            pages = (
                session.query(_Page)
                .filter_by(site_id=site.id, parent_id=parent_id)
                .order_by(_Page.menu_order, _Page.title)
            )
            return [p for p in pages if p.id in served and p.id != home_id]

        children = served_below(home_id) if home_id is not None else []
        if not children:
            top_level = {p.slug for p in served_below(None)}
            return [tile for tile in fallback if tile["slug"] in top_level]
        return [
            {
                "slug": p.slug,
                "title": p.title,
                "url": page_url_for(p, db=session),
                # PNG name convention: slug hyphens become underscores.
                "sprite": p.slug.replace("-", "_"),
            }
            for p in children
        ]


@hookimpl
def register_admin_blueprint() -> Any:
    """Register the Zelda theme's admin Blueprint for ROM upload management.

    Wires bragi's site-resolution and role-gate callables into the
    blueprint factory so access control matches every other bragi admin
    surface.

    Note: `bragi.api` does not expose `current_site_by_slug` or
    `require_role` as of the current bragi version. We reach into
    `bragi.core.permissions` directly as a temporary boundary crossing.
    `resolve_site_or_abort` takes ``(db, site_slug)``; we wrap it in a
    closure that opens a SessionLocal so the blueprint sees the simple
    ``(site_slug: str) -> Site`` contract it expects. This should be
    replaced with a clean `bragi.api` surface once bragi exposes one.

    TODO: migrate to `bragi.api.current_site_by_slug` and
    `bragi.api.require_role` once bragi grows that hookspec surface.
    """
    # Temporary bragi.core imports: no clean bragi.api equivalent yet.
    from bragi.core.db import SessionLocal
    from bragi.core.permissions import require_role as _require_role
    from bragi.core.permissions import resolve_site_or_abort

    from bragi_theme_zelda.admin import build_admin_blueprint

    def _current_site(site_slug: str) -> Any:
        with SessionLocal() as db:
            return resolve_site_or_abort(db, site_slug)

    return build_admin_blueprint(
        current_site=_current_site,
        require_role=_require_role,
    )


@hookimpl
def register_delivery_blueprint() -> Any:
    """Register the ROM-extraction Blueprint on the delivery app.

    The route surface ``/zelda/rom/<game>/<palette>/<sprite>.png`` is
    delivery-only; this hook fires only on the delivery app so the
    admin app does not mirror the route.
    """
    from bragi_theme_zelda.delivery.rom_routes import build_rom_blueprint

    return build_rom_blueprint()


@hookimpl
def claims_root_route(site: Any) -> bool | None:
    """Claim ``/`` for zelda-themed sites.

    bragi's admin chrome (the welcome-fallback detector in
    bragi.contrib.admin_notices) consults this hookspec to know when
    a theme owns ``/`` for a given site, suppressing the false
    "Visitors are seeing the default welcome page" notice. We answer
    True for zelda-themed sites because resolve_home renders the
    pause-menu inventory grid there, and None for everything else.

    Cheap predicate by design: the hookspec contract forbids
    rendering or DB queries inside the impl, since bragi calls it
    from contexts that may lack a request context.
    """
    return True if getattr(site, "theme", None) == "zelda" else None


@hookimpl
def admin_notices(site: Any) -> list[AdminNotice]:
    """Surface a ROM-upload nudge in the admin chrome when a zelda-themed
    site has no ROM uploaded.

    Replaces the broken delivery-side banner from v0.2.0 (which couldn't
    render because bragi keeps admin and delivery session state on
    separately-scoped hostnames). The notice now lives in the admin
    chrome via bragi 1.28.0's admin_notices hookspec.
    """
    if getattr(site, "theme", None) != "zelda":
        return []
    if site.extra_settings.get("zelda_rom_la_sha256"):
        return []
    return [
        AdminNotice(
            key="zelda.rom_required",
            severity="action_required",
            title="Link's Awakening ROM required",
            body=(
                "Character portraits and item sprites fall back to placeholders "
                "until you upload your ROM."
            ),
            cta_label="Upload ROM",
            cta_endpoint="zelda_admin.upload",
            cta_endpoint_kwargs={"site_slug": site.slug},
            dismissible=False,
        )
    ]


__all__ = [
    "admin_notices",
    "claims_root_route",
    "register_admin_blueprint",
    "register_delivery_blueprint",
    "register_template_globals",
    "register_theme",
    "resolve_home",
]
