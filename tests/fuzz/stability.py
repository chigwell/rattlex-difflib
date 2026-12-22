"""Deterministic randomized and lifecycle scenarios, run inside compat workers."""

import gc
import os
import random
import signal
import weakref
from concurrent.futures import ThreadPoolExecutor

from observations import ProbeError, freeze


def random_pair(rng, alphabet="01", limit=50):
    return tuple(
        "".join(rng.choices(alphabet, k=rng.randrange(limit))) for _ in range(2)
    )


def mutations(rng):
    a = list(rng.choices("abcdef", k=25))
    b = a.copy()
    for _ in range(18):
        i = rng.randrange(len(b))
        j = rng.randrange(len(b) + 1)
        edit = rng.randrange(4)
        if edit == 0:
            b.insert(j, "X")
        elif edit == 1:
            b.pop(i)
        elif edit == 2:
            b[i] = "Y"
        else:
            b.insert(j, b.pop(i))
    return a, b


def line_comparison(d, t, a, b):
    t.inputs.append(freeze((a, b)))
    t.matcher(d, a, b)
    t.call("ndiff", d.ndiff, a, b)
    t.call("unified", d.unified_diff, a, b)
    t.call("context", d.context_diff, a, b)


def generators(d):
    # Retain a weak handle to the sequence, and drop all non-generator owners.
    class Lines(list):
        pass

    for fn in (d.ndiff, d.unified_diff, d.context_diff):
        lines = Lines(["a\n", "b\n"])
        ref = weakref.ref(lines)
        it = fn(lines, ["x\n"])
        del lines
        yield fn.__name__, it, ref
    lines = Lines([b"old"])
    ref = weakref.ref(lines)
    it = d.diff_bytes(d.unified_diff, lines, [b"new"])
    del lines
    yield "bytes", it, ref
    lines = Lines(["- line"])
    ref = weakref.ref(lines)
    it = d.restore(lines, 1)
    del lines
    yield "restore", it, ref
    lines = Lines(["one"])
    ref = weakref.ref(lines)
    it = d.Differ().compare(lines, ["two"])
    del lines
    yield "compare", it, ref
    lines = Lines(["a"])
    ref = weakref.ref(lines)
    it = d.SequenceMatcher(None, lines, ["b"]).get_grouped_opcodes()
    del lines
    yield "groups", it, ref


def check_interrupt(d, t):
    # Deliver a real signal at a deterministic point in the computation.
    class Interrupt(list):
        def __getitem__(self, key):
            if key == 20:
                signal.raise_signal(signal.SIGINT)
            return super().__getitem__(key)

    m = d.SequenceMatcher(None, Interrupt("ab" * 2000), "ba" * 2000, autojunk=False)
    try:
        m.ratio()
    except KeyboardInterrupt:
        t.add("interrupted", True)
    else:
        raise AssertionError("SIGINT not delivered during calculation")
    t.call("recovered", d.SequenceMatcher(None, "abc", "abc").ratio)


def allocation_failure(d, t):
    # Raise at Python-to-native boundaries without exhausting system memory.
    class Failure:
        def __hash__(self):
            raise MemoryError("injected while hashing")

    def callback(value):
        raise MemoryError("injected while invoking predicate")

    class BadInput(list):
        def __getitem__(self, i):
            raise MemoryError("injected while reading sequence")

    t.call("index", d.SequenceMatcher, None, ["x"], [Failure()])
    t.call("callback", d.SequenceMatcher, callback, "abc", "xyz")
    t.call("access", d.SequenceMatcher(None, BadInput("ab"), "b").ratio)
    t.matcher(d, "abc", "abc")


def fuzz(d, n, t, row, seed):
    rng = random.Random(seed)
    if n <= 15 or n == 24:
        for step in range(24):
            if n in (1, 2, 3, 4, 5, 6, 10, 11, 24):
                a, b = random_pair(rng)
                bounds = ()
                junk = None
                if n == 2:
                    a, b = random_pair(rng, "012")

                    def junk(value):
                        return value == "2"

                if n == 3:
                    words = [str(i) for i in range(500)]
                    weights = [1 / (i + 1) for i in range(len(words))]
                    a, b = (
                        rng.choices(words, weights=weights, k=197 + (step % 7))
                        for _ in range(2)
                    )
                if n == 4:
                    a = list(range(50))
                    b = rng.sample(a, len(a))
                if n == 5:
                    a = "abcd" * rng.randrange(2, 60)
                    b = a[1:] + a[0]
                if n == 6:
                    a, b = mutations(rng)
                if n == 10:
                    alphabet = "abé\0\u0302\ud800\udc01🐍\U0010ffff"
                    a, b = random_pair(rng, alphabet)
                if n == 11:
                    bounds = (
                        *sorted(rng.choices(range(len(a) + 1), k=2)),
                        *sorted(rng.choices(range(len(b) + 1), k=2)),
                    )
                if n == 24:
                    a, b = random_pair(rng, "abc \t\na", 512)
                t.inputs.append(freeze((a, b, bounds)))
                m = t.matcher(d, a, b, junk, bounds=bounds)
                t.call("groups", m.get_grouped_opcodes)
                if isinstance(a, str):
                    t.call("close", d.get_close_matches, b, [a, b, b[::-1]])
            elif n in (7, 8, 13):
                if n == 7:
                    a = [
                        f"18:45:0{i % 2} PATCH /{i % 3} {rng.randrange(3)}\n"
                        for i in range(48)
                    ]
                    b = a[3:] + ["18:45:00 GET /\n"]
                elif n == 8:
                    a = [f"let value{i} = {i}\n" for i in range(10)]
                    b = [" " * rng.randrange(8) + line for line in a]
                else:
                    a, b = mutations(rng)
                    context = rng.randrange(26)
                    t.inputs.append(freeze(context))
                    t.call(
                        "groups",
                        d.SequenceMatcher(None, a, b).get_grouped_opcodes,
                        context,
                    )
                    t.call("custom", d.unified_diff, a, b, n=context)
                line_comparison(d, t, a, b)
            elif n == 9:

                def chunks():
                    data = rng.randbytes(80)
                    edges = [0, *sorted(rng.sample(range(1, len(data)), 6)), len(data)]
                    return [data[i:j] for i, j in zip(edges, edges[1:])]

                a, b = chunks(), chunks()
                t.inputs.append(freeze((a, b)))
                for fn in (d.unified_diff, d.context_diff):
                    t.call("binary", d.diff_bytes, fn, a, b)
            elif n == 12:
                m = d.SequenceMatcher()
                for _ in range(16):
                    a, b = random_pair(rng)
                    action = rng.randrange(3)
                    t.inputs.append(freeze((action, a, b)))
                    if action == 0:
                        m.set_seq1(a)
                    elif action == 1:
                        m.set_seq2(b)
                    else:
                        m.set_seqs(a, b)
                    t.snapshot(m)
            elif n == 14:
                possibilities = rng.choices(
                    ["abc", "aba", "abc", "abb", "aaa", "baa"], k=10
                )
                count = rng.randrange(1, 11)
                t.inputs.append(freeze((possibilities, count)))
                t.call(
                    "ranking",
                    d.get_close_matches,
                    "abc",
                    possibilities,
                    n=count,
                    cutoff=0.0,
                )
            elif n == 15:
                a, b = random_pair(rng, "t\t<>& abc", 80)
                width = rng.randrange(1, 11)
                t.inputs.append(freeze((a, b, width)))
                t.call("table", d.HtmlDiff(wrapcolumn=width).make_table, [a], [b])
        if n == 24 and os.environ.get("PYTHONMALLOC") not in {
            "debug",
            "malloc_debug",
            "pymalloc_debug",
            "mimalloc_debug",
        }:
            raise NotImplementedError("needs a debug allocator")
    elif n == 16:
        a, b = random_pair(rng, "abcd")
        for letters in ("abcd", "wxyz"):
            change = str.maketrans("abcd", letters)
            t.matcher(
                d, a.translate(change), b.translate(change), lambda c: c == letters[0]
            )
    elif n == 17:
        t.matcher(d, "apple orange pear".split(), "pear orange mango".split())
    elif n == 18:
        t.matcher(d, "code", "source")
        t.matcher(d, "abba", "ab" * 150)
        t.matcher(d, "code", "source")
    elif n in (19, 20):
        for name, it, ref in generators(d):
            if n == 19:
                t.call(name + " first", next, it)
                t.call(name + " close", it.close)
                gc.collect()
                t.add(name + " released", ref() is None)
            else:
                t.call(name, lambda: it)
                for _ in range(3):
                    t.call(name + " exhausted", next, it)
    elif n == 21:
        calls = []

        def predicate(value):
            calls.append(value)
            if len(calls) == 4:
                raise ProbeError("at index", len(calls), value)
            return False

        t.call("callback", d.SequenceMatcher, predicate, "xyz", "abcdef")
        t.add("calls", calls)
    elif n == 22:
        pairs = [random_pair(rng, "abcd", 80) for _ in range(64)]

        def compare(pair):
            m = d.SequenceMatcher(None, *pair)
            return m.get_matching_blocks(), m.get_opcodes(), m.ratio()

        expected = list(map(compare, pairs))
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(compare, pairs))
        t.add("parallel", (expected == results, results))
    elif n == 23:
        check_interrupt(d, t)
    elif n == 25:
        allocation_failure(d, t)
    elif n == 26:
        for a, b in [
            ("", ""),
            ("éa", "\0é"),
            ("🐍x", "🐍"),
            ("Y" + "X" * 200, "X" * 200),
        ]:
            t.matcher(d, a, b)
    elif n == 27:
        dropped = []

        class Token:
            def __del__(self):
                dropped.append(True)

            def __hash__(self):
                raise ProbeError("bad hash")

        item = Token()
        ref = weakref.ref(item)
        t.call("failure", d.SequenceMatcher, None, [], [item])
        del item
        gc.collect()
        t.add("cleanup", (len(dropped), ref() is None))
