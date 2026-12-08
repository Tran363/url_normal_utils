"""Pure-stdlib URL normalisation.

The goal is equality: two URLs that a browser would resolve to the same
resource should compare equal after normalisation.  We deliberately do NOT
resolve redirects, strip tracking parameters, or touch the query string,
because those decisions change semantics rather than syntax.  The one
aggressive choice we make is dropping a *default* port, since ``http://a``
and ``http://a:80`` are unambiguously the same origin.
"""

from __future__ import annotations

import posixpath
from typing import Iterable, List, Optional
from urllib.parse import quote, unquote, urlsplit, urlunsplit

__all__ = ["normalize", "NormalizedURL", "UrlNormalError"]


class UrlNormalError(ValueError):
    """Raised when a URL cannot be parsed or normalised."""


# Ports that are implied by the scheme.  Only http/https have a registered
# default; everything else keeps whatever the user typed.
_DEFAULT_PORTS = {"http": "80", "https": "443"}

# Characters that are safe in a path segment without percent-encoding.
# ``quote`` defaults to safe='/' but we handle segments individually so we
# also keep the unreserved set intact.
_PATH_SAFE = "!$&'()*+,;=:@/~-"


def _normalise_scheme(scheme: str) -> str:
    if not scheme:
        raise UrlNormalError("URL is missing a scheme")
    return scheme.lower()


def _normalise_host(host: str) -> str:
    # DNS is case-insensitive; lowercasing is the only safe canonical form.
    # IPv6 literals keep their brackets but the hex digits are lowercased.
    if not host:
        raise UrlNormalError("URL is missing a host")
    return host.lower()


def _normalise_port(scheme: str, port: Optional[int]) -> Optional[int]:
    if port is None:
        return None
    if _DEFAULT_PORTS.get(scheme) == str(port):
        return None
    return port


def _normalise_path(path: str) -> str:
    """Collapse ``.``/``..`` segments and duplicate slashes.

    We treat the path as a POSIX path because URLs use ``/`` regardless of
    the host OS.  An empty path becomes ``/`` so that ``http://a`` and
    ``http://a/`` compare equal.  A trailing slash is preserved: it is
    semantically meaningful for many servers.
    """
    if not path:
        return "/"

    # Percent-decode then re-encode so that ``%7E`` and ``~`` collide.
    # ``unquote`` is safe here because we re-encode immediately; it does not
    # touch reserved characters that would change the path meaning.
    decoded = unquote(path)
    # posixpath.normpath collapses '..' and duplicate slashes but also strips
    # a trailing slash, so remember whether we had one.
    trailing = decoded.endswith("/") and decoded != "/"
    normalised = posixpath.normpath(decoded)
    if normalised == ".":
        normalised = "/"
    if not normalised.startswith("/"):
        normalised = "/" + normalised
    if trailing and not normalised.endswith("/"):
        normalised += "/"
    # Re-encode each segment.  ``quote`` with a safe set that excludes ``%``
    # means an already-escaped sequence stays escaped exactly once.
    segments = normalised.split("/")
    encoded = "/".join(quote(seg, safe=_PATH_SAFE) for seg in segments)
    return encoded


def _normalise_query(query: str) -> str:
    # We keep the query verbatim.  Reordering parameters would change the
    # resource for servers that care about order, so we refuse to guess.
    return query


def _normalise_fragment(fragment: str) -> str:
    # An empty fragment (``#``) is dropped; a non-empty one is preserved
    # because it may identify a sub-resource on the page.
    return fragment


class NormalizedURL:
    """A parsed URL whose components have been canonicalised.

    Instances compare by value, so ``NormalizedURL("http://a") ==
    NormalizedURL("http://a/")``.  Use :func:`normalize` when you just want
    the string form.
    """

    __slots__ = ("scheme", "host", "port", "path", "query", "fragment")

    def __init__(self, url: str) -> None:
        if not isinstance(url, str):
            raise UrlNormalError("URL must be a string")
        parts = urlsplit(url.strip())
        scheme = _normalise_scheme(parts.scheme)
        host = _normalise_host(parts.hostname or "")
        try:
            port = parts.port
        except ValueError as exc:  # malformed port such as ``:abc``
            raise UrlNormalError(str(exc)) from exc
        self.scheme = scheme
        self.host = host
        self.port = _normalise_port(scheme, port)
        self.path = _normalise_path(parts.path)
        self.query = _normalise_query(parts.query)
        self.fragment = _normalise_fragment(parts.fragment)

    def __str__(self) -> str:
        netloc = self.host
        if self.port is not None:
            netloc = "%s:%d" % (netloc, self.port)
        return urlunsplit(
            (self.scheme, netloc, self.path, self.query, self.fragment)
        )

    def __repr__(self) -> str:
        return "NormalizedURL(%r)" % (str(self),)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, NormalizedURL):
            return NotImplemented
        return str(self) == str(other)

    def __hash__(self) -> int:
        return hash(str(self))


def normalize(url: str) -> str:
    """Return the canonical string form of *url*.

    Raises :class:`UrlNormalError` if the URL lacks a scheme or host, or if
    the port is not numeric.
    """
    return str(NormalizedURL(url))
