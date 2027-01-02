# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- A table with five or more columns scrolls by itself on a phone if it is
  too wide. The whole page scrolled sideways.
- The play sign of a video and the sleeping Zs on the 404 page are not
  printed. They came out white.

## [0.6.0] - 2027-01-02

### Added

- The site icon you choose in bragi 1.60 is named in the head of every page,
  so browsers show a new one right away.
- Styles for lists of posts, dates, the links on a profile page and the
  link back from a footnote.

### Fixed

- The text of a printed page is readable. Code, table headings and links in
  text boxes came out white, and in dark mode quotes and footnotes did too or
  were light grey.

### Changed

- The images are built on bragi 1.60.0, which has a database migration. Back
  up your data first. The theme itself still works with bragi 1.57.0.

## [0.5.1] - 2026-12-30

### Fixed

- The tiles on the home page and the parts of the breadcrumbs are level. All
  but the first sat 4 pixels too low.

### Changed

- The images are built on bragi 1.57.3. It has no database migration, and
  the theme still works with bragi 1.57.0.

## [0.5.0] - 2026-12-30

### Added

- The footer shows the profile links of the site's owner (with `rel="me"`),
  as bragi's own themes do. Without links in the owner's profile nothing
  changes.
- Styles for the Markdown callouts (`::: note`, `tip`, `info`, `warning`
  and `danger`) and for the résumé page, which asked for a stylesheet the
  theme didn't have.
- The home page has a canonical address, if the site has a canonical URL,
  and the description and "noindex" setting of the page you chose as home
  page.
- Styles for YouTube videos and other embeds, for the image sizes and
  alignment you choose in the editor, and for photo credits.
- A tag page links to the feed of that tag.
- Every page names bragi as its generator.

### Fixed

- A large image no longer runs off the side of the page.
- A divider between two parts of a text shows its heart containers. It was
  an empty space, because the styles named a file that doesn't exist.
- Printing with the dark theme chosen no longer leaves the rest of the last
  page black.

### Changed

- The images are built on bragi 1.57.2. It has no database migration, and
  the theme still works with bragi 1.57.0. If your uploads folder is a
  symbolic link, read bragi's notes about backups before upgrading.
- Building the images waits about 30 minutes for PyPI to list the new
  theme version. The images of 0.4.20 came late, because PyPI wasn't up to
  date everywhere when they were first built.

## [0.4.20] - 2026-12-29

### Changed

- The images are built on bragi 1.57.1. It has no database migration, and
  the theme still works with bragi 1.57.0.

### Fixed

- The theme no longer replaces the error pages of your other sites. It
  now ships `delivery/error.html` instead of its own error handling, so
  bragi's redirect rules apply too: a page that was renamed and renamed
  back redirects, where it gave an error 500.
- Addresses that are gone for good (410) get a themed page, and error
  pages tell search engines not to index them.
- The tiles on the home page link to the right address for pages below
  the home page. Pages that visitors can't open get no tile, which also
  goes for the built-in Link's Awakening, Ocarina of Time and About tiles.

## [0.4.19] - 2026-12-29

### Changed

- The theme needs bragi 1.57.0 or later, and the images are built on it.
  The `v0.4.18` images used bragi 1.36.0. Coming from those, make a backup
  and read bragi's changelog from 1.37.0 to 1.57.0 first: the upgrade
  changes the database, and the old images can't undo that. Upgrade the
  admin and delivery images together. If you use `bragi-tracking`, you
  already have bragi 1.57.0.

### Fixed

- The uploaded ROM is still found after the site's slug changes. Before,
  the sprites went blank while the admin still showed the ROM as active.
  If you changed the slug before this update and sprites are missing or
  come from an older ROM, upload the ROM again.
- Installing the theme no longer downgrades Pillow to version 12, while
  bragi 1.55.0 and later need 13. This affected the `bragi-tracking`
  images.

## [0.4.18] - 2026-06-20

### Fixed

- Prose links no longer read as ordinary underlined body text. On the GB
  palette a link dark enough to clear WCAG AA against the page necessarily
  sits on the near-black body-text colour (link-vs-text contrast was
  ~1.0-1.3:1 in every mode), so links were distinguishable only by a thin
  underline and had no `:hover`/`:focus` feedback. Body links inside the
  new `.zelda-prose` content wrapper now carry a colour-axis-independent
  affordance: `font-weight: 600`, a 2px underline, a hover brighten, and a
  keyboard `:focus-visible` ring. The Light/LA link green is also nudged
  from `#08400a` to `#0a4a0c` (still AA against the page, slightly more
  distinct from the text). The MAP nav, breadcrumbs, and pause-menu chrome
  are unaffected.

### Changed

- A theme release now also refreshes the `:bragi-tracking` tag and
  stamps the immutable `:vX.Y.Z-bragi-vA.B.C` combo tag on the variant
  images, reusing the image `release.yml` already builds. Previously
  these were written only by `bragi-released-rebuild.yml` on a bragi
  dispatch, so a theme release left `:bragi-tracking` lagging until the
  next bragi release. Operators on `:bragi-tracking` now pick up theme
  releases automatically.

## [0.4.17] - 2026-06-18

### Changed

- PUSH START splash brand text changed from `ZELDA.NL` to `ZELDA`
  (the `.nl` domain isn't owned).

## [0.4.16] - 2026-06-16

### Fixed

- Manual theme toggle (`data-theme="la-green"` / `"gb-pocket"`) no
  longer leaks a mismatched link/callout colour from the OS
  `prefers-color-scheme`. Force-selecting the green theme under an OS
  dark setting previously drew links in the dark-mode grey-purple
  (`#a8a8c8`) on the green page (`#9bbc0f`) at ~1:1 contrast,
  effectively invisible. Both manual-theme blocks now re-declare the
  accent tokens; the OoT section keeps its blue link tint under a
  forced theme via combined selectors.

### Changed

- Bumps bragi base from v1.33.0 to v1.36.0 (PRs #97, #104, dispatched
  by bragi's `notify-themes` job). Carries the intervening base-image
  changes into the variant images; the theme's own surface is
  otherwise unchanged by these bumps. See bragi's CHANGELOG for the
  base-image change sets.

### Internal

- CI reshaped to the Tier-C model (PR #101): `ci.yml` is a
  pull-request-only test gate; `release.yml` (on `release: published`)
  builds + publishes without re-running tests. No runtime effect.

## [0.4.15] - 2026-06-13

### Changed

- Bumps bragi base from v1.32.0 to v1.33.0 (PR #94, dispatched
  by bragi's `notify-themes` job on bragi v1.33.0 release).
  Carries bragi's page-slug recompute feature (edit-form preview,
  page-list inline, and bulk recompute of a page's slug from its
  title, plus a full-URL-path column in the page list) into the
  variant images. The theme's own surface is unchanged; this is a
  base-image PATCH. See bragi CHANGELOG 1.33.0 for the full
  base-image change set.

## [0.4.14] - 2026-06-13

### Changed

- Bumps bragi base from v1.31.0 to v1.32.0 (PR #91, dispatched
  by bragi's `notify-themes` job on bragi v1.32.0 release).
  Carries bragi's datasets feature (per-site DuckDB-backed data
  file registry, admin explore console, `::: dataset :::` markdown
  directive) into the variant images. The theme's own surface is
  unchanged; this is a base-image PATCH. See bragi CHANGELOG 1.32.0
  for the full base-image change set.

## [0.4.13] - 2026-06-11

### Changed

- Bumps bragi base from v1.30.0 to v1.31.0 (PR #87, dispatched
  by bragi's `notify-themes` job on bragi v1.31.0 release).
  Carries bragi's Python 3.14 floor and the runtime-dep refresh
  (gunicorn 26, argon2-cffi 25, markdown-it-py 4,
  mdit-py-plugins 0.6, markdownify 1.2) into the variant images.
  See bragi CHANGELOG 1.31.0 for the full base-image change set.

## [0.4.12] - 2026-06-10

### Added

- `.github/workflows/bragi-released-rebuild.yml` rebuilds the
  variant images against the new bragi base on every
  `bragi-released` dispatch, in parallel with the existing
  dispatcher PR workflow. Two new tag shapes published on
  `bragi-admin-zelda` / `bragi-delivery-zelda`:
  `:bragi-tracking` (mutable, follows latest+latest) and
  `:vX.Y.Z-bragi-vA.B.C` (immutable, one per theme/bragi combo).
  Operators can now pull a bragi-refreshed variant image without
  waiting for a theme release cut. Existing `:vX.Y.Z` tags set
  by `release.yml` on theme cuts are untouched.

### Changed

- Bumps bragi base from v1.29.0 to v1.30.0 (PR #80, dispatched
  by bragi's `notify-themes` job on bragi v1.30.0 release).
  Carries bragi's bulk-delete admin affordance on Posts, Pages,
  and Attachments list pages. See bragi CHANGELOG 1.30.0 for the
  full base-image change set.

## [0.4.11] - 2026-06-08

### Fixed

- Dark-mode body links were rendering as light grey on light grey
  (`--accent-link` `#a8a8c8` on the page background `#c0c0c0`,
  ~1.3:1 contrast, well below WCAG AA's 4.5:1). Root cause was a
  deeper architectural inversion: the page bg/fg pair picked the
  wrong end of the GB palette in dark mode, rendering "dark mode"
  as a light-grey page with near-black text instead of the "light
  grey on near-black" intent recorded in CONTEXT.md "Why GB
  Pocket greyscale, not invert". Fixed by introducing semantic
  role tokens (`--page-bg`, `--page-fg`, etc.) that each mode
  sets independently of the palette ordering; dark mode now
  points `--page-bg` at the darkest palette step, so links sit
  at ~8.6:1 against the new bg.
- OoT-section light-mode links (`--accent-link` `#4a5fa5` on the
  OoT page bg `#c5cbe0`) were at ~3.7:1, below WCAG AA. Darkened
  to `#3d4f8a` (~4.8:1) preserving the royal-blue feel.

### Changed

- `theme.css` migrated from consuming `--gb-N` palette tokens
  directly to consuming semantic role tokens (`--page-bg`,
  `--page-fg`, `--chrome-bg`, `--chrome-fg`, `--panel-bg`,
  `--panel-border`, `--panel-label-bg`, `--panel-label-fg`,
  `--inset-bg`, `--muted-fg`, `--rule-soft`). 64 of 81 rule
  references migrated; 17 stay palette-literal (borders, pixel
  ornaments, and deliberate inverted callouts like
  `.section-pill`, `.brand-tile`, hover-flips, the push-start
  splash and item-acquired standalone overlays). Visible effect
  in dark mode: page flips from light-grey-with-dark-text to
  near-black-with-light-text, matching the CONTEXT.md intent.
  Light-mode pages are unchanged apart from the OoT link
  darken noted above.

## [0.4.10] - 2026-06-08

### Changed

- Dropped `triforce_piece` from the `template_helpers.py` decorative-
  only-sprite-name example list. A `tile_atlas` scan of the LA-1993
  ROM's `InventoryEquipmentItemsTiles` bank surfaced no triforce-shaped
  iconography on-cart (LA's mythology is the Wind Fish; the Triforce
  only appears on cartridge box art), so listing it as a plausible-
  fallback example was misleading. Pure docstring cleanup; no
  behaviour change for any operator.

## [0.4.9] - 2026-06-08

### Added

- New `link_sleeping` sprite at ROM offset `$38D00` (Npc1Tiles row 13
  position 0, the iconic LA-cold-open frame of Link asleep in bed).
  Eighth entry in `SPRITES_LA`. The pause-menu home now extracts this
  for the Link's Awakening section tile instead of falling back to
  the static `la_pearl` placeholder; the `cosplay.js`
  item-acquired-on-section-transition motif likewise upgrades from
  `la_pearl` to `link_sleeping`. Surfaced during the v0.4.8 sprite
  exploration as a bonus discovery (documented in MEMORY.md at the
  time, promoted to the manifest in v0.4.9). Placeholder PNG at
  `static/sprites/items/link_sleeping.png` ships for sites that
  haven't uploaded a ROM yet.

### Fixed

- ROM-extracted-sprite URLs now mix the installed theme version into
  the `?v=` cache-buster (`?v=<rom_sha[:12]>-<theme_version>` instead
  of `?v=<rom_sha[:12]>` only). The response's
  `Cache-Control: public, max-age=86400, immutable` instructs browsers
  not to revalidate within 24h, so prior to this fix a manifest change
  between theme versions (new sprite address, new geometry, new
  decoder flag) wouldn't auto-invalidate cached PNGs when the
  operator's ROM hadn't changed. Every theme bump (v0.4.6 → v0.4.7
  → v0.4.8) required an incognito window to verify. Now a theme
  upgrade produces a fresh URL automatically. Closes #68.

## [0.4.8] - 2026-06-08

### Fixed

- All seven sprites in `manifest_la.py` now render recognisably. v0.4.7
  shipped with the correct addresses for some sprites and wrong-but-
  close addresses for others; v0.4.8 closes the loop via direct
  visual verification against a real LA-1993 ROM dump.
- `tarin` re-addressed from Npc2Tiles row 42 (`$46A80`, which actually
  holds the sleep-Z icon) to Npc1Tiles row 14 position 0 (`$38E00`),
  the canonical forward-facing portrait. The agent's
  `IndoorEntitySpritesheetsTable group $2F slot 3` mapping turned out
  to be wrong for this character; the actual address surfaced from
  visual scanning against the operator's ROM.
- `ulrira` re-addressed and re-geometried: now a vertically-stacked
  pair of 2×2 OAM groups at `$44600` + `$44640`, producing a 16×32
  Grandpa Ulrira portrait. v0.4.7 read a single 2×2 group at
  `$44600` and showed almost-blank tiles because Ulrira is taller
  than 16px and lives across two adjacent OAM groups.
- `owl` re-addressed from `$3A200` (which held fragments) to `$3A280`,
  geometry changed from 2×2 to 1×2 + `mirror_right`, palette inverted.
  Now renders the wings-folded perched-owl pose used in dialogue.
- `owl_statue` re-addressed from `$39100` to `$3A2C0`, geometry
  changed from 2×4 to 2×2 + `mirror_right` + `palette_invert`. Now
  renders the canonical wings-spread Stone Beak statue silhouette.
- `marin` palette-inverted to match LA's OBP1 sprite-rendering path.
- `heart_container` geometry changed to 1×2 + `mirror_right` — same
  pattern as the rupee but mirror-stored, matching Nintendo's
  OAM-x-flip ROM-saving convention for the symmetric heart.

### Added

- `SpriteRef.mirror_right` (default `False`): manifest declares the
  LEFT half only; renderer composes the right half via horizontal
  flip. Final image is `tiles_w * 2 * 8` px wide. Matches LA's
  ROM-storage convention for symmetric items and characters.
- `SpriteRef.palette_invert` (default `False`): swap palette indices
  (0↔3, 1↔2) before any tile decode. Models LA's OBP1 sprite-
  rendering path; character portraits and stone statues need it.
- `SpriteRef.vstack_groups` (default `1`): when > 1, the renderer
  pulls that many consecutive 2×2 OAM groups from offsets
  `rom_addr + g * 64` and stacks them vertically. Used by Ulrira
  who occupies two stacked 16×16 groups in ROM.
- Decoder unit tests for the three new flags.
- `_claude/scripts/sprite_explore.py`: local sprite-iteration tool
  that reuses production `render_sprite` and supports edit-and-rerun
  cycles against the operator's ROM without cutting releases.
  (Gitignored under `_claude/`.)

## [0.4.7] - 2026-06-08

### Fixed

- Multi-column NPC sprites no longer render with their top-right and
  bottom-left 8x8 tiles swapped. LA stores 16x16 character portraits in
  8x16 OAM-mode column-major order (`[TL, BL, TR, BR]` in ROM); v0.4.6
  shipped without accounting for that and read them row-major. `SpriteRef`
  now carries an `oam_8x16: bool = False` flag; the four character
  portraits (Marin, Tarin, Owl, Grandpa Ulrira) plus the heart container
  and owl statue set it and render correctly. The decoder default stays
  row-major so existing decoder tests and any future single-tile or
  single-column extractions are unaffected.
- `heart_container` geometry corrected from 1x1 to 2x2 (16x16 boss-drop
  sprite, 4 tiles in 8x16 OAM column-major order at `$30AA0`); v0.4.6
  rendered only the top-left 8x8 quarter of the icon.
- `rupee_green` geometry corrected from 1x1 to 1x2 (8x16 drop sprite,
  2 tiles stacked vertically at `$30A60`); v0.4.6 rendered only the
  top half of the diamond. Single-column so the new `oam_8x16` flag is
  a no-op and not set.
- `owl_statue` geometry expanded from 1x4 to 2x4 (16x32, 8 tiles in
  8x16 OAM column-major order at `$39100`); v0.4.6 rendered only the
  left 8-pixel-wide column of the statue.

## [0.4.6] - 2026-06-08

### Changed

- Real ROM offsets for all seven sprites in `manifest_la.py`, replacing
  the placeholder values that have shipped since v0.2.0. Offsets sourced
  from [zladx/LADX-Disassembly](https://github.com/zladx/LADX-Disassembly)
  with cross-verification against
  [jverkoey/windfish](https://github.com/jverkoey/windfish)'s original-LA
  disassembly (commit `7437552`); the spritesheet-group indexing scheme
  matches byte-for-byte between LA-1993 and LA-DX, so the DX-targeted
  semantic labels translate directly to the original-LA ROM. Until v0.4.6
  the seven sprite previews decoded to noise from any LA ROM upload —
  the pipeline was structurally sound but pointed at random byte
  positions. Closes the long-deferred Task 5b from the v0.2.0 plan.
- `owl_statue` geometry flipped from 2x2 to 1x4 tiles in `manifest_la.py`
  to match the in-game art. The Owl Statue renders as a 1-tile-wide,
  4-tile-tall column in 8x16 OAM mode rather than a square sprite; 1x4
  contiguous extraction (tiles `$50`-`$53` at ROM `$39100`) yields the
  top half of the statue silhouette, which is the closest contiguous
  approximation available.

## [0.4.5] - 2026-06-07

### Fixed

- Delivery `/zelda/rom/<game>/<palette>/<sprite>.png` route now reads
  the attachments root from `bragi.settings.settings.attachments_root`
  instead of `current_app.config["BRAGI_ATTACHMENTS_ROOT"]`. Same fix
  as the admin handler got in v0.4.1 — the delivery half of the
  codebase was missed during that cycle, so post-deploy the previews
  hit the right host but the handler 404'd on `_attachments_root()`.
  Closes #59.

## [0.4.4] - 2026-06-07

### Fixed

- Admin ROM upload page's sprite preview grid now emits absolute,
  cross-host URLs (`//{{ site.hostname }}/zelda/rom/la/dmg/<name>.png`)
  instead of relative paths. The ROM delivery blueprint is
  registered via `register_delivery_blueprint` and only exists on
  the delivery app at the site's public hostname; the admin host
  has no such route, so the relative URLs 404'd. Closes #56.

## [0.4.3] - 2026-06-07

### Fixed

- Sprite rendering now actually consults the ROM extraction
  pipeline. The pause-menu home tiles and the callout-textbox
  portrait both used to hardcode `/theme/zelda/static/sprites/...`
  placeholder paths regardless of whether a ROM was uploaded; the
  `rom_sprite_url` Jinja global was dead code. Templates now call
  the helper, which returns the live `/zelda/rom/la/<palette>/<name>.png?v=<sha>`
  extraction URL for manifest-known sprites when a ROM is uploaded
  and falls back to the static placeholder otherwise.
- `make_rom_sprite_helpers` default `static_prefix` corrected from
  `/static/sprites` to `/theme/zelda/static/sprites`. Bragi mounts
  the theme's static dir at the latter; the former 404'd.
- `rom_sprite_url` and `rom_sprite` no longer raise `KeyError` for
  decorative-only sprite names (e.g. `la_pearl`, `kokiri_emerald`,
  `triforce_piece`) that aren't in `SPRITES_LA`. Those names
  resolve to their static placeholder path instead. The ROM
  extraction pipeline cannot produce them regardless of upload
  state, so the helper now matches that reality.
- `_get_current_site` in the `register_template_globals` hookimpl
  guards on `flask.has_app_context()` before reading `g.site`,
  falling back to the null-site helpers when called outside a
  request (e.g. when the callout-textbox macro is rendered from a
  unit test).

## [0.4.2] - 2026-06-07

### Fixed

- ROM upload and delete handlers no longer call a `site.save()`
  method that bragi's SQLAlchemy `Site` model doesn't have.
  Replaced with a `_persist_site_extra_setting(site, key, value)`
  helper that opens a fresh `bragi.core.db.SessionLocal`,
  re-attaches the (detached) site via `session.get(Site, site.id)`,
  mutates the `MutableDict.as_mutable(JSON)`-wrapped
  `extra_settings`, and commits. Same root-cause family as #48
  (Flask config key bragi never populates) and #43 (tests don't
  use the real admin app fixture). Closes #51.

## [0.4.1] - 2026-06-07

### Fixed

- ROM upload and delete handlers in `admin/routes.py` now read the
  attachments root from `bragi.settings.settings.attachments_root`
  instead of `current_app.config["BRAGI_ATTACHMENTS_ROOT"]`. The
  Flask config key was never populated by bragi, so the prior code
  500'd with `KeyError: 'BRAGI_ATTACHMENTS_ROOT'` on every upload
  and delete attempt. Surfaced on first v0.4.0 deploy. The
  canonical bragi pattern (used by `bragi.contrib.attachments`) is
  to import from `bragi.settings`. Closes #48.

## [0.4.0] - 2026-06-07

### Added

- `claims_root_route` hookimpl on the theme plugin. Returns True
  for zelda-themed sites so bragi's welcome-fallback detector (in
  bragi.contrib.admin_notices, available since bragi 1.29.0) does
  not fire a false-positive "Visitors are seeing the default
  welcome page" notice on sites where the theme's pause-menu
  inventory page owns `/`.
- Bumped dev dep on `bragi-cms` to `^1.29` to pick up the new
  hookspec.

## [0.3.1] - 2026-06-07

### Fixed

- ROM upload page (`/admin/sites/<slug>/zelda/rom/upload`) now extends
  bragi's `admin/base.html` so it renders inside the admin chrome instead
  of as a standalone page. Surfaced on first v0.3.0 deploy: the page
  visually looked like leaving the admin area. Closes #38.
- The upload, replace, and delete forms on the ROM management page
  now include the `_csrf_token` hidden field required by bragi's
  global CSRF middleware. Without it the operator could not upload a
  ROM (`CSRF token missing or invalid.`). Closes #39.
- Test fixture for the admin route tests now provides a minimal
  `admin/base.html` and a stub `csrf_token()` Jinja global so the
  templates render under the stub Flask app. (The real bragi admin app
  provides both natively; the stub didn't, which is why the two issues
  above slipped through CI.)

## [0.3.0] - 2026-06-07

### Added

- `admin_notices` hookimpl on the theme plugin: surfaces a
  `zelda.rom_required` action-required notice on the per-site
  admin dashboard, sticky rail, and global admin index when a
  zelda-themed site has no ROM uploaded. Disappears immediately
  after upload (the ROM upload/delete handlers call
  `bragi.api.invalidate_admin_notices(site)`).
- Bumped dev dep on `bragi-cms` to `^1.28` to pick up the new
  hookspec.

### Removed

- Delivery-side ROM upload nudge banner (`_rom_banner.html` + `.rom-banner*` CSS).
  It was gated on a `current_user_is_editor` Jinja variable that bragi does not
  expose to delivery templates: bragi's admin and delivery apps run on separate
  hostnames with separately-scoped session cookies (per bragi `_claude/CONTEXT.md`
  "Admin on its own host"), so the delivery render has no auth context and the
  banner could never render. The intended admin-side nudge will land via a new
  bragi hookspec; see brainstorming notes in `_claude/specs/`.

## [0.2.1] - 2026-06-07

### Fixed

- ROM extraction cache key now includes the file's `mtime_ns`, so an
  atomic ROM swap at the same path (`store_rom`'s `os.replace`) is
  visible to every worker process on the next request -- not just the
  worker that handled the admin POST. Closes #25.
- Admin ROM upload now enforces a 4 MiB + 64 KiB envelope cap via
  `request.content_length` before any multipart parsing, so a
  misbehaving editor cannot OOM the admin worker with an oversize
  body. Returns 413. Closes #26.
- New contrib test exercising the real bragi admin and delivery apps
  to catch signature drift in `bragi.core.permissions` and the
  `register_admin_blueprint` / `register_delivery_blueprint` hookspec
  surface that the stub-based tests in `tests/integration/` would
  miss. Closes #27.

## [0.2.0] - 2026-06-07

### Added

- Runtime ROM-driven sprite extraction. Site operators can upload their
  Link's Awakening (1993, Game Boy) ROM via the admin UI; the theme
  decodes 2bpp GB tile data from it live on every page render.
- Admin upload page at `/admin/sites/<slug>/zelda/rom/upload` with
  upload, replace, delete, and a live sprite-preview grid.
- Public-site banner shown to logged-in editors prompting ROM upload
  while none is configured.
- `rom_sprite` and `rom_sprite_url` Jinja template globals for
  rendering ROM-extracted sprites with `<picture>`-based light/dark
  palette switching.
- New `register_admin_blueprint` and `register_delivery_blueprint`
  hookimpls on the theme plugin.
- Pillow (`pillow ^12.2`) as a runtime dependency.

### Changed

- `register_template_globals` now also exposes `rom_sprite` and
  `rom_sprite_url` alongside the existing `section_helper` and
  `page_ancestors`.
- The `/zelda/rom/...` delivery Blueprint is now registered via
  `register_delivery_blueprint` (delivery-only) rather than from
  `on_app_init` (which also fires on the admin app).
- Existing placeholder PNGs under `static/sprites/` reorganized to
  match manifest sprite names; the placeholder invariant test now
  enforces parity.

## [0.1.6] - 2026-06-06

### Changed

- Pause-menu inventory grid (`pause_menu.html` + `theme.css`): drop the
  2px border on `.pause-menu__sprite`. It matched the tile frame's own
  2px border in colour and width, reading as a double-walled nested
  frame around an empty sprite area. The sprite's lighter `gb-3` fill
  against the tile's `gb-2` background carries enough contrast on its
  own.
- `.pause-menu__label` font-size bumped from `0.55rem` to `0.625rem`
  (10px exact at the default 16px root). Press Start 2P renders crisply
  at integer pixel sizes; `0.55rem` (~8.8px) subpixel-blurred against
  the tile background.
- `pause_menu.html` title decoration swapped from `- PAUSE -` to
  `<< PAUSE >>`. ASCII hyphens read as a dev placeholder; chevrons echo
  selection arrows from SNES-era menus and stay inside Press Start 2P's
  basic-Latin subset.

Sprite finalisation (replacing the placeholder `LA PEA` / `KOKIRI` /
`OWL ST` PNGs with real pixel-art) is unchanged in this release; it
remains the bigger deferred surface tracked in
`_claude/MEMORY.md` 2026-06-05.

## [0.1.5] - 2026-06-06

### Changed

- Bragi base image bumped from v1.27.3 to v1.27.6 in
  `docker/admin.Dockerfile` and `docker/delivery.Dockerfile`. Brings
  the Ghost-importer `__GHOST_URL__` placeholder substitution fix
  (bragi#376), which restores internal body links on Ghost-imported
  posts and pages on the zelda site. Also picks up bragi's PyPI
  propagation gating fix in `release.yml` (probe with `pip download`
  instead of curl against the JSON endpoint), which only affects
  bragi's own release pipeline but moves the theme onto a base with a
  more reliable release cycle.

### Added

- `.github/workflows/bragi-released.yml`: receiver listening for
  `repository_dispatch` of type `bragi-released`, fired by bragi's
  `release.yml` `notify-themes` matrix job. On dispatch, the workflow
  reads the current `ARG BRAGI_VERSION=` from
  `docker/admin.Dockerfile`, short-circuits if the new version equals
  the current pin, otherwise `sed`s both Dockerfiles to the new
  version and opens a PR via `peter-evans/create-pull-request@v7` on
  branch `bump-bragi-v<new>`. Major-version crossings gain the
  `breaking-base-bump` label. Detection latency drops from ~24h
  (Dependabot's daily poll) to seconds. Dependabot stays in place as
  the backstop in case the dispatch silently fails.

## [0.1.4] - 2026-06-05

### Added

- `.github/dependabot.yml` watching the `docker/` Dockerfiles for
  `ghcr.io/sgaduuw/bragi-admin` / `bragi-delivery` tag updates. When a
  new bragi release publishes container images to GHCR, Dependabot
  opens a PR bumping `ARG BRAGI_VERSION` in both Dockerfiles. Operator
  reviews + merges + cuts a theme PATCH; the new base then bakes into
  the next theme image. Major-version bumps are ignored (template-
  contract changes need deliberate operator review). Lighter-touch
  alternative to wiring `repository_dispatch` from bragi → theme; the
  bragi → theme dependency stays visible as a reviewable PR rather
  than firing as a background workflow.

### Changed

- Breadcrumb partial (`_breadcrumbs.html`) no longer prepends the site
  title as the first crumb. The top bar already shows the brand
  linking to `/`; repeating it in the breadcrumb produced visual
  doubling (especially when the site title overlaps a section name —
  e.g. site "Link's Awakening & Ocarina of Time" → section "Link's
  Awakening" read as a stutter). Breadcrumbs now start at the section
  root. Single-item trails (current page IS the section root) are
  suppressed entirely; the page H1 already conveys "you are here".

### Fixed

- Body link contrast: `--accent-link` darkened from `#1a6b1a` (rupee-green,
  ~3.2:1 against `#9bbc0f` GB-3 body — failed WCAG AA 4.5:1) to
  `#08400a` (~5.8:1, passes AA). Same rupee-green family, just deeper.
  Surfaced during the first zelda.eelcowesemann.nl cutover; body link
  runs were barely distinguishable from surrounding text.
- `resolve_home` rewritten as a pluggy hookwrapper so the pause-menu
  inventory grid always wins at `/` when `site.theme == "zelda"`,
  regardless of whether the operator (or an importer) set
  `site.home_page_id`. Surfaced during the first
  zelda.eelcowesemann.nl cutover from Ghost: the Ghost importer set
  `home_page_id` to an imported `Home` page, and bragi's
  `bragi.contrib.page` plugin's own `@hookimpl(tryfirst=True)`
  `resolve_home` was serving it at `/` with the Zelda chrome but
  without the inventory grid. Two `tryfirst=True` impls compete on
  plugin-discovery order (non-deterministic), so `tryfirst` on our
  side wasn't enough; a hookwrapper that `force_result`s the
  pause-menu response sidesteps the ordering question entirely.
  Regression test added to the integration suite.

## [0.1.3] - 2026-06-05

### Added

- Pre-built container images `ghcr.io/sgaduuw/bragi-admin-zelda` and
  `ghcr.io/sgaduuw/bragi-delivery-zelda`, published on every GitHub
  Release via the new `publish-docker` job in `release.yml`. Each
  image is the corresponding bragi base image (pinned to v1.27.3
  in v0.1.3) with the theme PyPI wheel preinstalled. Operators can
  now `FROM ghcr.io/sgaduuw/bragi-admin-zelda:vX.Y.Z` directly
  instead of writing a downstream Dockerfile to layer the theme on
  top of the bragi base.

## [0.1.2] - 2026-06-05

### Changed

- Dev dep: `bragi @ git+https://...@v1.26.0` replaced with `bragi-cms ^1.27`
  from PyPI. The theme's runtime contract is unchanged (still imports from
  `bragi`); only the install path for the dev/CI venv moves. Faster CI
  install (PyPI CDN vs git clone), no GitHub-side rate-limit risk.

## [0.1.1] - 2026-06-05

First PyPI-published version. No runtime behaviour change from v0.1.0.

### Changed

- Distribution: PyPI publication via Trusted Publishers (OIDC) is now
  the canonical install path. The GitHub Release workflow at
  `.github/workflows/release.yml` publishes sdist + wheel on every
  `release: published` event. v0.1.0 remains git-tag-only; v0.1.1
  is the first PyPI-published version. CONTEXT.md "Distribution"
  section added; CLAUDE.md "Distribution" section updated.
- Move `bragi` git dep from runtime to dev dependencies. PyPI rejects
  packages with direct-URL (git/VCS) dependencies in their published
  metadata; moving it to dev avoids the rejection while preserving the
  dep for local development and the test suite. At runtime the theme is
  always installed inside bragi's own environment where bragi is already
  present as the host app.

## [0.1.0] - 2026-06-05

Initial release. Ships the full LA-game-UI-cosplay theme designed in the
2026-06-04 brainstorming session. See README.md for the highlight list and
`_claude/specs/2026-06-04-bragi-theme-zelda-design.md` for the full design.

### Added

- GB-LCD 4-shade green light mode and GB Pocket greyscale dark mode, switching
  via `prefers-color-scheme`.
- Press Start 2P pixel headings, Inter body, JetBrains Mono code; all fonts
  subsetted to the theme's used glyph range and self-hosted as woff2.
- MAP-styled left sidebar tree (current-section siblings + expanded children).
- OoT section chrome flip: royal-blue + gold accent on `[data-section="oot"]`
  pages via `register_template_globals` hookimpl.
- Seven cosplay motifs: text-box callouts (Owl / Marin / Tarin / Ulrira
  portraits), rupee counter, PUSH START splash, item-acquired flourish,
  pause-menu inventory homepage, ZZZZZ 404, heart-container `<hr>`,
  inventory-row pinned posts.
- `prefers-reduced-motion` static fallbacks for all animated motifs.
- `print.css`: strip chrome for printed walkthroughs.
- `on_app_init` 404 errorhandler replicating bragi's redirect chain then
  serving the ZZZZZ template (workaround until bragi grows
  `register_error_handlers`).
- 23-test suite covering unit, contrib-contract, and integration layers.

### Notes

Real woff2 fonts ship in this release. Character portraits, item tiles, the
heart-container, and the 404 scene art are **placeholder PNGs** (Pillow-
generated text-on-coloured-square). v0.1.1 will swap in real original pixel-art
via per-file PNG replacement with no code changes required.
