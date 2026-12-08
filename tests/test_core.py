import unittest

from url_normal_utils import NormalizedURL, UrlNormalError, normalize


class NormalizeTests(unittest.TestCase):
    def test_lowercases_scheme_and_host(self):
        self.assertEqual(normalize("HTTP://Example.COM/Path"), "http://example.com/Path")

    def test_drops_default_http_port(self):
        self.assertEqual(normalize("http://example.com:80/"), "http://example.com/")

    def test_drops_default_https_port(self):
        self.assertEqual(normalize("https://example.com:443/"), "https://example.com/")

    def test_keeps_non_default_port(self):
        self.assertEqual(normalize("http://example.com:8080/"), "http://example.com:8080/")

    def test_empty_path_becomes_slash(self):
        self.assertEqual(normalize("http://example.com"), "http://example.com/")

    def test_dot_segments_collapse(self):
        self.assertEqual(
            normalize("http://example.com/a/./b/../c"),
            "http://example.com/a/c",
        )

    def test_duplicate_slashes_collapse(self):
        self.assertEqual(
            normalize("http://example.com/a//b"),
            "http://example.com/a/b",
        )

    def test_trailing_slash_is_preserved(self):
        self.assertEqual(
            normalize("http://example.com/a/b/"),
            "http://example.com/a/b/",
        )

    def test_percent_encoding_is_canonicalised(self):
        self.assertEqual(
            normalize("http://example.com/%7Euser"),
            "http://example.com/~user",
        )

    def test_reserved_characters_are_re_encoded(self):
        # A space is not allowed in a URL path; it must become %20.
        self.assertEqual(
            normalize("http://example.com/a b"),
            "http://example.com/a%20b",
        )

    def test_query_is_left_alone(self):
        self.assertEqual(
            normalize("http://example.com/?b=2&a=1"),
            "http://example.com/?b=2&a=1",
        )

    def test_non_empty_fragment_is_preserved(self):
        self.assertEqual(
            normalize("http://example.com/#section"),
            "http://example.com/#section",
        )

    def test_empty_fragment_is_dropped(self):
        self.assertEqual(
            normalize("http://example.com/#"),
            "http://example.com/",
        )

    def test_missing_scheme_raises(self):
        with self.assertRaises(UrlNormalError):
            normalize("example.com/path")

    def test_missing_host_raises(self):
        with self.assertRaises(UrlNormalError):
            normalize("http:///path")

    def test_malformed_port_raises(self):
        with self.assertRaises(UrlNormalError):
            normalize("http://example.com:notaport/")

    def test_non_string_raises(self):
        with self.assertRaises(UrlNormalError):
            normalize(123)  # type: ignore[arg-type]


class EqualityTests(unittest.TestCase):
    def test_equivalent_urls_compare_equal(self):
        a = NormalizedURL("HTTP://Example.com:80/a/../b")
        b = NormalizedURL("http://example.com/b")
        self.assertEqual(a, b)
        self.assertEqual(hash(a), hash(b))

    def test_different_urls_compare_unequal(self):
        a = NormalizedURL("http://example.com/a")
        b = NormalizedURL("http://example.com/b")
        self.assertNotEqual(a, b)

    def test_equality_with_other_type_is_false(self):
        self.assertNotEqual(NormalizedURL("http://example.com/"), "http://example.com/")

    def test_repr_round_trips(self):
        url = NormalizedURL("http://example.com/a")
        self.assertEqual(repr(url), "NormalizedURL('http://example.com/a')")


if __name__ == "__main__":
    unittest.main()
