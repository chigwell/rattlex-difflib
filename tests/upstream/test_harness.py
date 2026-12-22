"""A bad implementation must be detected, even when the final score matches."""

import json
from pathlib import Path
import sys
import unittest
import difflib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "compat"))
from observations import ProbeError, Trace, freeze
from run import catalogue, compare, select


class HarnessTests(unittest.TestCase):
    def test_inventory(self):
        rows = catalogue()
        self.assertEqual(len(rows), 633)
        self.assertEqual(len(select(rows, None)), 595)
        self.assertEqual(len(select(rows, "MATCH,JUNK-038")), 27)
        with self.assertRaises(ValueError):
            select(rows, "MATCH-999")

    def test_wrong_tie_break_is_visible(self):
        good = Trace()
        bad = Trace()
        m = difflib.SequenceMatcher(None, "abXYcd", "cdZZab")
        good.call("bounded", m.find_longest_match)
        bad.call("bounded", lambda: difflib.Match(4, 0, 2))
        result = compare("MATCH-004", vars(good), vars(bad))
        self.assertEqual(result["status"], "fail")

    def test_types_and_surrogates(self):
        values = (True, 1, 1.0, 0.0, -0.0, [], (), "a", b"a", "\ud83d\ude04", "😄")
        decoded = json.loads(json.dumps([freeze(value) for value in values]))
        self.assertEqual(len(set(map(repr, decoded))), len(values))

    def test_generator_phase_and_payload(self):
        def partial():
            yield b"first"
            raise ProbeError("payload")

        def early():
            raise ProbeError("payload")

        def changed():
            yield b"first"
            raise ProbeError("changed")

        expected = Trace()
        expected.call("fn", partial)
        self.assertEqual(expected.events[1][0], "fn:yield")
        self.assertEqual(expected.events[2][0], "fn:next[1]")
        for altered in (early, changed):
            candidate = Trace()
            candidate.call("fn", altered)
            result = compare("BYTE-025", vars(expected), vars(candidate))
            self.assertEqual(result["status"], "fail")

    def test_fail_closed(self):
        for problem in ("timeout", "worker exited 139"):
            result = compare("MATCH-016", {"error": problem}, {"error": problem})
            self.assertEqual(result["status"], "error")


if __name__ == "__main__":
    unittest.main()
