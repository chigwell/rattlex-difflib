"""Check built-in formatters directly, including the byte path without a callback."""

import difflib
from itertools import product
import random
import sys
import unittest

import rattlex_difflib as candidate


@unittest.skipUnless(sys.version_info[:2] == (3, 14), "requires CPython 3.14")
class FastFormats(unittest.TestCase):
    def test_builtin_bytes(self):
        rng = random.Random(314)
        payloads = [b"", b"\x00\n", b"\xff\x80\xed", bytes(range(256))]
        payloads += [rng.randbytes(rng.randint(1, 30)) for _ in range(32)]
        for name in ("unified_diff", "context_diff"):
            for i in range(96):
                a = rng.choices(payloads, k=rng.randrange(35))
                b = a.copy()
                b[rng.randrange(len(b) + 1) : rng.randrange(len(b) + 1)] = rng.choices(
                    payloads, k=rng.randrange(6)
                )
                if i % 2:
                    a = tuple(a)
                if i % 3:
                    b = tuple(b)
                args = (
                    a,
                    b,
                    b"\x00a\xff",
                    b"\x80b",
                    b"",
                    b"date",
                    i % 5,
                    rng.choice(payloads),
                )
                actual = list(candidate.diff_bytes(getattr(candidate, name), *args))
                expected = list(difflib.diff_bytes(getattr(difflib, name), *args))
                self.assertEqual(actual, expected)
                self.assertTrue(all(type(item) is bytes for item in actual))

    def test_bytes_snapshot(self):
        a = [b"A\n", b"B\n"]
        b = [b"B\n", b"C\n"]
        expected = list(difflib.diff_bytes(difflib.unified_diff, a, b))
        result = candidate.diff_bytes(candidate.unified_diff, a, b)
        self.assertEqual(next(result), expected[0])
        a.clear()
        b.clear()
        self.assertEqual(list(result), expected[1:])

    def test_line_junk(self):
        for code in (*range(256), 0x1680, 0x2008, 0x200B, 0xD800, 0x10FFFF):
            ch = chr(code)
            for s in (ch, ch + "# ", " #" + ch, " " * 128 + ch, ch + ch):
                self.assertEqual(candidate.IS_LINE_JUNK(s), difflib.IS_LINE_JUNK(s))

    def test_stream(self):
        consumed = []

        def source():
            for item in ("- a", "? hint", "+ b", "  α\x00", "- \U0001f600", None):
                consumed.append(item)
                yield item

        result = candidate.restore(source(), 1)
        self.assertEqual([], consumed)
        self.assertEqual(next(result), "a")
        self.assertEqual(consumed, ["- a"])
        self.assertEqual(next(result), "α\x00")
        self.assertEqual(len(consumed), 4)
        self.assertEqual(next(result), "\U0001f600")
        self.assertRaises(TypeError, next, result)

    def test_html_transfer(self):
        # A wide tab forces a retry in normalization. Narrow columns force
        # a separate retry in the HTML transfer without repeating callbacks.
        a = ["\t<α>\n", "same\n", "x\t&\n", "\x00\x01\n"]
        b = ["\t>\n", "same\n", "\U0001f600\t&\n", "\x00\x01\n"]
        for n, (width, context) in enumerate(product((None, 1, 4, 32), (False, True))):
            results = []
            for module in (candidate, difflib):
                cls = module.HtmlDiff
                previous = cls._default_prefix
                try:
                    cls._default_prefix = n
                    html = cls(tabsize=64, wrapcolumn=width)
                    results.append(html.make_table(a, b, "a", "b", context=context))
                finally:
                    cls._default_prefix = previous
            self.assertEqual(*results)


if __name__ == "__main__":
    unittest.main()
