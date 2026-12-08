"""URL normalisation helpers.

Public API::

    from url_normal_utils import normalize, NormalizedURL, UrlNormalError
"""

from .core import NormalizedURL, UrlNormalError, normalize

__all__ = ["normalize", "NormalizedURL", "UrlNormalError"]
