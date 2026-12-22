"""Additional checks for the packed index, public caches and lazy import."""

import difflib
import pickle
import random
import subprocess
import sys
import unittest

import rattlex_difflib as candidate


class MatcherPaths(unittest.TestCase):
    def compare(self, a, b, auto=True):
        left = candidate.SequenceMatcher(None, a, b, auto)
        right = difflib.SequenceMatcher(None, a, b, auto)
        self.assertEqual(list(left.b2j.items()), list(right.b2j.items()))
        self.assertIs(left.b2j, left.b2j)
        self.assertEqual(left.bpopular, right.bpopular)
        self.assertEqual(left.bjunk, right.bjunk)
        for method in (
            "quick_ratio",
            "real_quick_ratio",
            "get_matching_blocks",
            "get_opcodes",
            "ratio",
            "find_longest_match",
        ):
            self.assertEqual(getattr(left, method)(), getattr(right, method)(), method)

    def test_views(self):
        rng = random.Random(452)
        for n in (0, 1, 8, 128, 199, 200, 201, 255, 256, 512, 1024):
            for b in (
                list(range(n)),
                [1] * n,
                [rng.randrange(9) for _ in range(n)],
                tuple(rng.randrange(max(1, 2 * n)) for _ in range(n)),
            ):
                self.compare(b[:33], b)
                self.compare([1, 0, 8, 258, -1, 6], b, False)

    def test_prefix_windows(self):
        for short in ([1] * 260, [1] * 43 + [7, 6] + [1] * 200, list(range(55))):
            long = short + [1, 7] * 300
            for a, b in ((long, short), (short, long)):
                a, b = [9] + a, [1, 2] + b
                for junk in (None, lambda t: t == 1):
                    left = candidate.SequenceMatcher(junk, a, b)
                    right = difflib.SequenceMatcher(junk, a, b)
                    for bounds in ((1, len(a), 2, len(b)), (1, 30, 2, 30), (0, 8, 1, 9)):
                        self.assertEqual(
                            left.find_longest_match(*bounds),
                            right.find_longest_match(*bounds),
                        )

    def test_mixed_types(self):
        for a in (
            [True, False, 2.0],
            [0, 2**100],
            (1, -1),
            [2**32 - 1],
            [1, "1"],
            "012",
            b"\x00\x01",
        ):
            self.compare(a, [0, 1, 2, 3])
            self.compare([0, 1, 2, 3], a)
        matcher = candidate.SequenceMatcher(None, ["x"], [0, 1])
        for a in (["x"], [False], (1, 0), [1.0], [True], [9]):
            matcher.set_seq1(a)
            self.assertEqual(
                matcher.ratio(), difflib.SequenceMatcher(None, a, [0, 1]).ratio()
            )

    def test_modified_cached_blocks(self):
        m = candidate.SequenceMatcher(None, "x" * 1024, "x" * 1024)
        self.assertEqual(m.ratio(), 1)
        blocks = m.get_matching_blocks()
        blocks[0] = candidate.Match(0, 0, 3)
        self.assertEqual(m.ratio(), 3 / 1024)
        blocks[:] = [candidate.Match(i, i, 1) for i in range(512)]
        self.assertEqual(m.ratio(), 0.5)
        blocks.clear()
        self.assertEqual(m.ratio(), 0)
        m.set_seq2("y")
        self.assertIsNot(blocks, m.get_matching_blocks())

    def test_aliases_and_pickle(self):
        self.assertTrue(set(candidate.__all__).issubset(dir(candidate)))
        for cls in (candidate.Match, candidate.SequenceMatcher, candidate.HtmlDiff):
            self.assertIs(pickle.loads(pickle.dumps(cls)), cls)
        obj = candidate.SequenceMatcher(None, [0, 1, 1], [1, 0])
        restored = pickle.loads(pickle.dumps(obj))
        self.assertEqual(restored.get_matching_blocks(), obj.get_matching_blocks())

    def test_independent_first_access(self):
        source = """
import sys, rattlex_difflib as d
assert 'rattlex_difflib._formats' not in sys.modules
assert d.SequenceMatcher(None, 'abc', 'ab').ratio() == .8
assert 'rattlex_difflib._formats' not in sys.modules
assert d.IS_LINE_JUNK(' # ')
assert d.SequenceMatcher is d.SequenceMatcher
"""
        subprocess.run([sys.executable, "-B", "-c", source], check=True)


if __name__ == "__main__":
    unittest.main()
