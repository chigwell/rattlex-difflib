"""Numbered SequenceMatcher and interface probes from catalogue.md."""

import gc
import importlib
import inspect
import itertools
import json
import math
import pickle
import re
import weakref
from collections import Counter

from observations import ProbeError


def api(d, n, t, row):
    if n <= 24:
        name = row.split(chr(96))[1]
        fn = getattr(d, name)
        if n % 2 == 0:
            t.call("unknown", fn, unexpected_key=True)
            t.call("extra", fn, *range(16))
            return
        values = {
            "SequenceMatcher": [None, "old", "new", False],
            "Match": [2, 3, 4],
            "Differ": [None, None],
            "HtmlDiff": [4, 30, None, None],
            "get_close_matches": ["a", ["a", "b"], 2, 0.5],
            "ndiff": [["a"], ["b"], None, None],
            "restore": [["+ a"], 2],
            "unified_diff": [["a"], ["b"], "a", "b", "c", "d", 2, "!"],
            "context_diff": [["a"], ["b"], "a", "b", "c", "d", 2, "!"],
            "diff_bytes": [
                d.unified_diff,
                [b"a"],
                [b"b"],
                b"a",
                b"b",
                b"c",
                b"d",
                2,
                b"!",
            ],
            "IS_LINE_JUNK": ["#", None],
            "IS_CHARACTER_JUNK": [" ", " \t"],
        }
        params = inspect.signature(fn).parameters
        for p in params.values():
            default = p.default
            if default is inspect.Parameter.empty:
                default = ("required",)
            elif default is getattr(d, "IS_CHARACTER_JUNK", object()):
                default = ("IS_CHARACTER_JUNK",)
            t.add("parameter", (p.name, p.kind.name, default))
        t.call("keywords", fn, **dict(zip(params, values[name], strict=True)))
    elif n == 25:
        names = {}
        exec("from " + d.__name__ + " import *", names)
        t.add("exports", (d.__all__, sorted(k for k in names if not k.startswith("_"))))
    elif n in (26, 27, 28):
        value = d.Match(2, 3, 4)
        if n == 26:
            a, b, size = value
            t.add(
                "tuple",
                (
                    value == (2, 3, 4),
                    value[-1],
                    (a, b, size),
                    hash(value),
                    repr(value),
                    value.a,
                    value.b,
                    value.size,
                ),
            )
        elif n == 27:
            t.call("mutation", setattr, value, "size", 9)
            t.add("after", value)
        else:
            for p in range(pickle.HIGHEST_PROTOCOL + 1):
                restored = pickle.loads(pickle.dumps(value, protocol=p))
                t.add("pickle", (restored, type(restored) is d.Match, restored._fields))
    elif n == 29:
        m = d.SequenceMatcher()
        t.add("defaults", (m.a, m.b, m.ratio()))
    elif n == 30:
        t.call("positional", d.SequenceMatcher, "not a predicate", "a", "b")
    elif n == 31:

        class Custom(d.SequenceMatcher):
            def get_matching_blocks(self):
                t.add("override", True)
                return [d.Match(0, 0, 1), d.Match(3, 3, 0)]

        m = Custom(None, "aaa", "aaa")
        t.call("ratio", m.ratio)
        t.call("opcodes", m.get_opcodes)
    elif n == 32:

        class Custom(d.Differ):
            def compare(self, a, b):
                yield "custom"

        t.call("compare", Custom().compare, [], [])
    elif n == 33:
        t.call("positional", d.HtmlDiff().make_file, [], [], "", "", False, 5, "ascii")
    elif n == 34:
        alias = importlib.import_module(d.__name__)
        other = importlib.import_module(d.__name__)
        t.add("same", alias.SequenceMatcher is other.SequenceMatcher)


def exhaustive(d, t):
    """Independent oracle: try longest slices first in each pair of windows."""
    windows = {}
    for size in range(6):
        for word in itertools.product("ab", repeat=size):
            windows["".join(word)] = list(
                itertools.combinations_with_replacement(range(size + 1), 2)
            )
    checked = 0
    for a, b in itertools.product(windows, repeat=2):
        m = d.SequenceMatcher(None, a, b)
        for (al, ah), (bl, bh) in itertools.product(windows[a], windows[b]):
            expected = (al, bl, 0)
            for size in range(min(ah - al, bh - bl), 0, -1):
                for i in range(al, ah - size + 1):
                    j = b.find(a[i : i + size], bl, bh)
                    if j >= 0:
                        expected = i, j, size
                        break
                if expected[2]:
                    break
            match = m.find_longest_match(al, ah, bl, bh)
            if type(match) is not d.Match or match != expected:
                t.add("counterexample", (a, b, al, ah, bl, bh, match, expected))
                return
            checked += 1
    t.add("windows", checked)


def match(d, n, t, row):
    if n == 16:
        exhaustive(d, t)
        return
    if n <= 15:
        a, b, bounds = [
            ("", "", {}),
            ("ab", "cd", dict(alo=1, ahi=2, blo=1, bhi=2)),
            ("xxab", "yabz", {}),
            ("abXYcd", "cdZZab", {}),
            ("ab", "abXab", {}),
            ("ab", "abXab", dict(blo=1)),
            ("abcde", "abcde", dict(alo=2, bhi=4)),
            ("aaaa", "aaa", dict(alo=1)),
            ("ab", "cab", dict(ahi=0, blo=2)),
            ("abc", "abc", dict(blo=2, bhi=2)),
            ("acab", "abacab", {}),
            ("abXcd", "abcd", {}),
            ("tom", "tom", dict(ahi=None, bhi=None)),
            ("abcdefgh", "xxabcdefgh", dict(alo=3, ahi=5, blo=4, bhi=6)),
            ("YX", "Z" + "X" * 200, dict(blo=0, bhi=2)),
        ][n - 1]
    else:
        a = b = "abc"
        bounds = [
            dict(alo=-1),
            dict(blo=-1),
            dict(ahi=4),
            dict(bhi=4),
            dict(alo=2, ahi=1),
            dict(blo=2, bhi=1),
            dict(alo=1.0),
            dict(blo=None),
            dict(ahi=1.2),
            dict(blo=10**80),
        ][n - 17]
    m = d.SequenceMatcher(None, a, b)
    if n == 13:
        t.call("omitted", m.find_longest_match)
    if n == 14:
        t.call("prime", m.get_opcodes)
    t.call("bounded", m.find_longest_match, **bounds)


def junk(d, n, t, row):
    if n <= 28:
        size, k = (
            map(int, re.search(r"length (\d+), k=(\d+)", row).groups())
            if n <= 26
            else (200, 4)
        )
        b = ["X"] * k + list(range(size - k))
        m = d.SequenceMatcher(
            (lambda x: x == "X") if n == 28 else None, [], b, autojunk=n != 27
        )
        t.index(m)
    elif n <= 31:
        seen = []

        def predicate(x):
            seen.append(x)
            return ([x] if n == 31 else True) if x in "za" else False

        m = d.SequenceMatcher(predicate, "zzabc", "baaabcab")
        t.add("calls", seen)
        t.index(m)
    elif n <= 36:
        a, b = [
            ("    ", "    "),
            ("x   ", "y   "),
            ("  a  ", "  a  "),
            ("x a ", "y a "),
            ("  a  ", "  a  "),
        ][n - 32]
        t.matcher(d, a, b, lambda x: x == " ", bounds=(1, 5, 0, 4) if n == 36 else ())
    elif n <= 41:
        x = "X" * 200
        a, b = [
            (x, x),
            ("Y" + x, x),
            (x + "Y", x),
            (x + "!" + x, x + "!" + x),
            ("! " + x, "! " + x),
        ][n - 37]
        t.matcher(d, a, b, (lambda c: c == " ") if n == 41 else None)
        if n == 38:
            t.matcher(d, a, b, auto=False)
    elif n == 42:
        a, b = "Y" + "X" * 198, "X" * 200
        m = t.matcher(d, a, b)
        t.index(m)
        m.set_seqs(b, a)
        t.index(m)
        t.snapshot(m)
    elif n == 43:
        m = d.SequenceMatcher(lambda x: x == " ", "ab", "ab XbaX" + "X" * 200)
        t.index(m)


class Item:
    def __init__(self, key, fault=None):
        self.key, self.fault = key, fault

    def __lt__(self, other):
        raise ProbeError("lt")

    def __hash__(self):
        if self.fault == "hash":
            raise ProbeError("hash", 77)
        return 1

    def __eq__(self, other):
        if self.fault == "eq":
            raise ProbeError("eq", 77)
        if self.fault == "bool":
            return self
        return self.key == other.key

    def __bool__(self):
        raise ProbeError("bool", 77)


class Indexed:
    def __init__(self, fault=None):
        self.fault = fault

    def __getitem__(self, i):
        if isinstance(i, slice):
            raise ProbeError("slice")
        if self.fault == "getitem" and i == 2:
            raise ProbeError("getitem", i)
        return "abcd"[i]

    def __len__(self):
        if self.fault == "len":
            raise ProbeError("len", 77)
        return 4


def seq(d, n, t, row):
    nan = float("nan")
    pairs = [
        ((1, 2), [1, 2]),
        (b"abc", [97, 98, 99]),
        (bytearray(b"abc"), b"abc"),
        (memoryview(b"\xff\x02"), memoryview(b"\xff\x02").cast("b")),
        (range(5, 0, -1), tuple(reversed((1, 2, 3, 4, 5)))),
        ("abc", b"abc"),
        ([(1, (2, 3)), (1, (2, 4))], [(1, (2, 4))]),
        ([frozenset("ab")], [frozenset("ba")]),
        ([True, 1, 1.0], [1.0, True, 1]),
        ([0.0, -0.0], [-0.0, 0.0]),
        ([nan], [nan]),
        ([nan], [float("nan")]),
        ([2**170 + 1], [2**170, 2**170 + 1]),
        ([None, "a"], ["a", None]),
        ([Item(1)], [Item(1)]),
        ([Item(1)], [Item(2)]),
        ([Item(1), Item(2)], [Item(2), Item(1)]),
        (Indexed(), "abcd"),
        ([1], [[]]),
        ([[]], [1]),
        (iter("ab"), "ab"),
        ("ab", iter("ab")),
        (None, "abc"),
        ("abc", None),
        (Indexed("len"), "abcd"),
        (Indexed("getitem"), "abcd"),
        ([], [Item(1, "hash")]),
        ([], [Item(1, "eq"), Item(2)]),
        ([], [Item(1, "bool"), Item(2)]),
        ("abc", "baa"),
        ("abc", "baa"),
    ]

    def predicate(value):
        if n == 30:
            raise ProbeError("junk", value)
        t.add("nested", d.SequenceMatcher(None, value, "x" + value).ratio())
        return False

    t.matcher(d, *pairs[n - 1], predicate if n >= 30 else None)


def ops(d, n, t, row):
    if n <= 20:
        a, b = {
            1: ("left", "xyz"),
            2: ("same", "same"),
            5: ("Xab", "Yab"),
            6: ("ab", "aXb"),
            7: ("aXb", "ab"),
            10: ("", ""),
            12: ("ab", "aab"),
            13: ("abc", "ac"),
            14: ("ab", "axx"),
            17: (["old", "moved", "last"], ["moved", "old", "last"]),
            18: ("tide", "diet"),
            20: ("aaaaXbbbb", "aaaaYbbbb"),
        }.get(n, ("zaXbcde", "aYZbcd!e"))
        m = t.matcher(d, a, b)
        if n in (15, 16):
            forward = "".join(
                a[i:j] if tag == "equal" else b[k:end]
                for tag, i, j, k, end in m.get_opcodes()
            )
            backward = "".join(
                b[k:end] if tag == "equal" else a[i:j]
                for tag, i, j, k, end in m.get_opcodes()
            )
            t.add("roundtrip", (forward == b, backward == a))
        if n == 19:
            t.add(
                "identity",
                (
                    m.get_opcodes() is m.get_opcodes(),
                    m.get_matching_blocks() is m.get_matching_blocks(),
                ),
            )
        if n == 20:
            t.call("groups", m.get_grouped_opcodes, 1)
            t.call("after", m.get_opcodes)
        return
    gap, contexts = 30, [3]
    if n <= 33:
        gap, context = map(
            int, re.search(r"by (\d+) unique equal lines, n=(\d+)", row).groups()
        )
        contexts = [context]
    elif n == 34:
        contexts = [0, 3]
    else:
        contexts = [{35: 1000, 36: -1, 37: 1.5}[n]]
    a = list(range(gap + 42))
    b = a.copy()
    if n != 34:
        b[20], b[21 + gap] = -1, -2
    for context in contexts:
        t.call("groups", d.SequenceMatcher(None, a, b).get_grouped_opcodes, context)


def state(d, n, t, row):
    a, b = list("abca"), list("bcab")
    calls = []

    def predicate(x):
        calls.append(x)
        return False

    m = d.SequenceMatcher(predicate if n in (25, 26) else None, a, b)
    if n <= 24:
        group, mode = divmod(n - 1, 6)
        for method in [
            ("quick_ratio",),
            ("get_matching_blocks",),
            ("get_opcodes",),
            ("ratio", "quick_ratio"),
        ][group]:
            t.call("prime", getattr(m, method))
        if mode == 0:
            a = []
            m.set_seq1(a)
        if mode == 1:
            b = []
            m.set_seq2(b)
        if mode == 2:
            a, b = b, a
            m.set_seqs(a, b)
        if mode == 3:
            b = ["x"] * 300
            m.set_seq2(b)
        if mode == 4:
            a = a.copy()
            m.set_seq1(a)
        if mode == 5:
            b = b.copy()
            m.set_seq2(b)
        t.snapshot(m)
        t.index(m)
        t.add("replaced", (m.a is a, m.b is b))
        fresh = d.SequenceMatcher(None, a, b)
        t.add(
            "matches fresh",
            m.get_matching_blocks() == fresh.get_matching_blocks()
            and m.b2j == fresh.b2j,
        )
    elif n == 25:
        m.set_seq2(b)
        t.add("calls", calls)
    elif n == 26:
        results = []
        for i in range(1000):
            m.set_seq1(["abc"[i % 3], str(i)])
            results.append(m.ratio())
        t.add("queries", (calls, results))
    elif n <= 29:
        t.snapshot(m)
        if n != 28:
            a[0] = "c"
            m.set_seq1(a)
        if n != 27:
            b[1] = "x"
            m.set_seq2(b)
        if n == 29:
            m.set_seqs(a.copy(), b.copy())
        t.snapshot(m)
        t.index(m)
    elif n == 30:
        left = d.SequenceMatcher(lambda x: x == "b", a, b)
        right = d.SequenceMatcher(lambda x: x != "b", a, b)
        for current in (left, right, left, right):
            t.index(current)
            t.snapshot(current)
    elif n == 31:
        x, y = Item(1), Item(1)
        refs = weakref.ref(x), weakref.ref(y)
        m.set_seqs([x], [y])
        t.snapshot(m)
        m.set_seqs(a, b)
        del x, y
        gc.collect()
        t.add("collected", [ref() is None for ref in refs])
    elif n == 32:
        m.isjunk = lambda x: x == "b"
        m.set_seq2(b.copy())
        t.index(m)
    elif n == 33:
        m.set_seqs("XabcdefY", "ZabcdefQ")
        it = m.get_grouped_opcodes(1)
        t.add("first", next(it))
        m.set_seqs("old", "new")
        t.call("resume", lambda: it)


def score(d, n, t, row):
    if n <= 12:
        pair = ("abracadabra", "abrazzdabra")
        for a, b in {
            1: [("", "")],
            2: [("", "a"), ("a", "")],
            3: [("abc", "xyz")],
            4: [("ab", "ba")],
            5: [("aaa", "ab")],
            6: [("tide", "diet"), ("diet", "tide")],
            8: [(" yyy", " " + "y" * 250)],
            10: [(list("abca"), list("zaxc"))],
            11: [pair, pair[::-1]],
            12: [("a", "ab"), ("ab", "abxyz"), ("abcde", "abcdefgh")],
        }.get(n, [pair]):
            m = t.matcher(d, a, b, (lambda x: x == " ") if n == 8 else None)
            total = len(a) + len(b)
            if total:
                exact = 2 * sum(x.size for x in m.get_matching_blocks()) / total
                upper = 2 * sum((Counter(a) & Counter(b)).values()) / total
                fast = 2 * min(len(a), len(b)) / total
                t.add(
                    "formulas",
                    (
                        exact == m.ratio(),
                        upper == m.quick_ratio(),
                        fast == m.real_quick_ratio(),
                        0 <= m.ratio() <= m.quick_ratio() <= m.real_quick_ratio() <= 1,
                    ),
                )
        return
    close = d.get_close_matches
    if n <= 24:
        if n == 19:
            pool = [["a", "a"], ["b", "a"]]
            result = t.call("oneshot", close, ["a", "a"], iter(pool), cutoff=0.0)
            t.add("identity", [a is b for a, b in zip(pool, result, strict=True)])
        elif n == 22:
            for k in (1, 2):
                t.call("tied", close, "a", [["a", "b"], ("a", "c")], n=k)
        else:
            args = {
                13: ("appel", ["apple", "peach", "puppy", "ape"]),
                14: ("x", []),
                15: ("", ["", "a"], 3, 1),
                16: ("a", ["b", "c", "d"], 2, 0),
                17: ("a", ["ab", "ac"]),
                18: ("ab", ["ab", "ab", "ab"], 2),
                20: ("diet", ["tide"], 3, 0.4),
                21: ("a", "baabc"),
                23: ("x", ["x"] * 5),
                24: ("a", ["x", "a", "aa"], 100),
            }
            t.call("close", close, *args[n])
    elif n <= 40:
        consumed = []

        def candidates():
            for item in ("abc", "abc"):
                consumed.append(item)
                yield item
                if n == 40:
                    raise ProbeError("iterator")

        options = {}
        if n <= 30:
            options["n"] = [0, -1, False, True, 1.5, None][n - 25]
        elif n <= 36:
            options["cutoff"] = [-0.01, 1.01, math.nan, math.inf, None, "0.5"][n - 31]
        elif n == 37:
            options = dict(n=0, cutoff=-1)
        t.call(
            "validate",
            close,
            [[]] if n == 39 else "abc",
            None if n == 38 else candidates(),
            **options,
        )
        t.add("consumed", consumed)
    else:
        cutoff = [math.nextafter(0.5, 0), 0.5, math.nextafter(0.5, 1)][n - 41]
        t.call("ulp", close, "ac", ["ab"], cutoff=cutoff)


def gold(d, n, t, row):
    t.matcher(d, *json.loads(row.split(chr(96))[1]))
