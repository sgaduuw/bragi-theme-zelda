# syntax=docker/dockerfile:1.7
# bragi-admin-zelda: bragi-admin with bragi-theme-zelda preinstalled.
#
# The base image already drops to UID 1000 (bragi user); switch to root for
# the pip install since site-packages is root-owned, then switch back.
#
# BRAGI_VERSION pins the base image; bumped manually when a newer bragi
# release becomes available. THEME_VERSION is injected by release.yml from
# the GitHub Release tag.

ARG BRAGI_VERSION=1.60.0
FROM ghcr.io/sgaduuw/bragi-admin:v${BRAGI_VERSION}

ARG THEME_VERSION
USER root
RUN test -n "${THEME_VERSION}" \
    || (echo "THEME_VERSION build-arg is required" && exit 1)
# A new version doesn't show up everywhere on PyPI at once. Retry here
# for about 30 minutes: PyPI's index may be cached for 10, and a check
# elsewhere can pass while this build still gets an older one (v0.4.20).
RUN for i in $(seq 120); do \
        pip install --no-cache-dir "bragi-theme-zelda==${THEME_VERSION}" && exit 0; \
        echo "attempt ${i} of 120 failed"; \
        sleep 15; \
    done; \
    exit 1
USER bragi
