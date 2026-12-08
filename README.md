# url_normal_utils

Normalise URLs so equivalent ones compare equal.

```python
from url_normal_utils import normalize, NormalizedURL

normalize("HTTP://Example.COM:80/a/./b/../c")
# 'http://example.com/a/c'

NormalizedURL("http://example.com") == NormalizedURL("http://example.com/")
# True
```

## Why this exists

Two URLs that a browser resolves to the same resource almost never look
identical as strings: the scheme and host may be capitalised, the default
port may be spelled out, dot segments may be left in the path, and
percent-encoding may appear in either case.  Comparing those strings with
``==`` gives the wrong answer.

This library canonicalises the parts where there is exactly one correct
answer (scheme, host, default port, path dot-segments, percent-encoding)
and leaves the parts where the choice is semantic alone.  In particular the
query string is kept verbatim: reordering parameters changes the resource
for many servers, and stripping tracking parameters changes it for others.
That is the trade-off — we normalise syntax, not meaning.

## The awkward edge

A trailing slash is preserved.  ``http://example.com/a`` and
``http://example.com/a/`` are different URLs and stay different here, even
though some servers treat them as the same resource.  Deciding which is
canonical requires knowing the server, which a URL string cannot tell you.

An empty fragment (a bare trailing ``#``) is dropped, because it names no
sub-resource.  A non-empty fragment is kept.

## API

- ``normalize(url: str) -> str`` — canonical string form.
- ``NormalizedURL(url: str)`` — parsed, canonicalised URL that compares by
  value and is hashable.
- ``UrlNormalError`` — raised for a missing scheme, a missing host, a
  non-numeric port, or a non-string input.
