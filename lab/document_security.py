"""Synthetic document-service example adapted from shai-ar/appsec-engineering-lab.

See docs/document-security.md for source, rights and trust boundaries.
"""
from lab.appsec import allowed_destination, matches_owner, render_text


def can_read(tenant, subject, record):
    """Evaluate ownership only, assuming upstream authentication and read scope."""
    return matches_owner(tenant, subject, record)


def render_title(title):
    return f"<h1>{render_text(title)}</h1>"


def allowed_origin(url):
    return allowed_destination(url, {"api.example.com"})
