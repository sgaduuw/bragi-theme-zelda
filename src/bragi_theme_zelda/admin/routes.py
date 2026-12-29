"""Admin blueprint routes for the Zelda theme's ROM management.

The factory ``build_admin_blueprint`` accepts callables for site
resolution and role gating so the blueprint can be tested without
standing up a full bragi admin app. In production
:mod:`bragi_theme_zelda.plugin` wires bragi's real implementations.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from bragi.api import invalidate_admin_notices
from bragi.settings import settings
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from bragi_theme_zelda.rom.cache import _cache_clear
from bragi_theme_zelda.rom.manifest_la import SPRITES_LA
from bragi_theme_zelda.rom.upload import (
    MAX_ROM_SIZE,
    RomValidationError,
    rom_path_for_site,
    store_rom,
    validate_la_rom,
)
from bragi_theme_zelda.template_helpers import THEME_VERSION

SiteResolver = Callable[[str], Any]
RoleChecker = Callable[[str, int], None]


def _persist_site_extra_setting(site: Any, key: str, value: str | None) -> None:
    """Persist a single key/value to ``site.extra_settings``. ``value=None``
    removes the key.

    Opens a fresh ``SessionLocal``, re-attaches the site via
    ``session.get(Site, site.id)`` (the ``site`` parameter is detached
    because the resolver closure already closed its session), mutates the
    ``MutableDict``-wrapped JSON column, commits. Tests stub this function
    at module level to avoid hitting a real bragi DB.
    """
    from bragi.core.db import SessionLocal
    from bragi.core.models import Site

    with SessionLocal() as session:
        db_site = session.get(Site, site.id)
        if db_site is None:
            return
        if value is None:
            db_site.extra_settings.pop(key, None)
        else:
            db_site.extra_settings[key] = value
        session.commit()


def build_admin_blueprint(
    *,
    current_site: SiteResolver,
    require_role: RoleChecker,
) -> Blueprint:
    """Build the ROM-management admin blueprint.

    Parameters
    ----------
    current_site
        Callable ``(site_slug: str) -> Site | None``. Returns
        ``None`` (or raises ``abort(404)`` directly) if no such site
        or the user can't see it. The route handler guards on
        ``None`` for safety.
    require_role
        Callable ``(role: str, site_id: int) -> None`` that aborts
        with 403 if the user lacks the role. Bragi's standard
        implementation; pass the real ``bragi.api.require_role``
        in production.
    """
    bp = Blueprint(
        "zelda_admin",
        __name__,
        template_folder="templates",
        url_prefix="/admin/sites/<site_slug>/zelda/rom",
    )

    @bp.route("/upload", methods=["GET", "POST"])
    def upload(site_slug: str):  # type: ignore[no-untyped-def]
        site = current_site(site_slug)
        if site is None:
            abort(404)
        require_role("editor", site.id)

        if request.method == "POST":
            return _handle_post(site)

        return render_template(
            "admin/zelda_rom.html",
            site=site,
            rom_sha=site.extra_settings.get("zelda_rom_la_sha256"),
            sprite_names=list(SPRITES_LA.keys()),
            theme_version=THEME_VERSION,
        )

    def _handle_post(site: Any):  # type: ignore[no-untyped-def]
        action = request.form.get("action", "")
        if action == "upload" or action == "replace":
            return _handle_upload(site)
        if action == "delete":
            return _handle_delete(site)
        abort(400)

    def _handle_upload(site: Any):  # type: ignore[no-untyped-def]
        # Cap the multipart body BEFORE accessing request.files: that
        # access triggers Werkzeug's body parsing and would buffer the
        # whole upload. Content-Length is the multipart envelope size
        # (file + form fields + boundaries), so MAX_ROM_SIZE plus a 64 KiB
        # envelope margin is the right cap. Missing Content-Length means
        # a chunked or otherwise unbounded request; reject defensively
        # since browser admin uploads always send the header.
        cl = request.content_length
        if cl is None or cl > MAX_ROM_SIZE + 64 * 1024:
            abort(413)

        uploaded = request.files.get("rom")
        if not uploaded or not uploaded.filename:
            flash("No file selected.", "error")
            return redirect(url_for(".upload", site_slug=site.slug))

        data = uploaded.read()
        try:
            validate_la_rom(data)
        except RomValidationError as exc:
            flash(f"Rejected: {exc}", "error")
            return redirect(url_for(".upload", site_slug=site.slug))

        attachments_root = Path(settings.attachments_root)
        try:
            sha = store_rom(
                data,
                attachments_root=attachments_root,
                folder=site.upload_folder,
                game="la",
            )
        except OSError as exc:
            flash(f"Failed to write ROM: {exc}", "error")
            return redirect(url_for(".upload", site_slug=site.slug))
        _persist_site_extra_setting(site, "zelda_rom_la_sha256", sha)

        # Bust LRU so the next request sees the new ROM if the path is identical.
        _cache_clear()
        # Flip the ROM-required notice off immediately; without this the admin
        # chrome would still show the nudge until bragi's 30s per-worker TTL
        # expires, even though the ROM is now present.
        invalidate_admin_notices(site)

        flash(f"ROM uploaded. sha256: {sha[:12]}…", "success")
        return redirect(url_for(".upload", site_slug=site.slug))

    def _handle_delete(site: Any):  # type: ignore[no-untyped-def]
        attachments_root = Path(settings.attachments_root)
        path = rom_path_for_site(attachments_root, site.upload_folder, "la")
        if path.exists():
            path.unlink()
        _persist_site_extra_setting(site, "zelda_rom_la_sha256", None)
        _cache_clear()
        # Flip the ROM-required notice back on immediately; without this the
        # admin chrome would not show the nudge until the 30s TTL expires.
        invalidate_admin_notices(site)
        flash("ROM removed. Sprites reverted to placeholders.", "success")
        return redirect(url_for(".upload", site_slug=site.slug))

    return bp
