"""Small deterministic checks beyond the fixed catalogue, run on CPython 3.14."""

from concurrent.futures import ThreadPoolExecutor
import difflib
from itertools import product
import random
import sys

import rattlex_difflib as candidate


def compare(a, b, predicate):
    left = candidate.SequenceMatcher(predicate, a, b)
    right = difflib.SequenceMatcher(predicate, a, b)
    for name in (
        "find_longest_match",
        "get_matching_blocks",
        "get_opcodes",
        "ratio",
        "quick_ratio",
        "real_quick_ratio",
    ):
        actual, expected = getattr(left, name)(), getattr(right, name)()
        if actual != expected:
            raise AssertionError((name, a, b, predicate, actual, expected))


def close_matches(seed):
    rng = random.Random(seed)
    alphabet = "abbα\x00\ud800😀"

    def word():
        return "".join(rng.choices(alphabet, k=rng.randrange(12)))

    for i in range(256):
        query = word()
        pool = [word() for _ in range(rng.randrange(30))] + [query, query + "α", query]
        rng.shuffle(pool)
        args = (
            query,
            pool,
            rng.choice([1, 3, 100]),
            rng.choice([0, 0.6, 1.0, rng.random()]),
        )
        actual = candidate.get_close_matches(*args)
        expected = difflib.get_close_matches(*args)
        if actual != expected or any(x is not y for x, y in zip(actual, expected)):
            raise AssertionError((seed, i, args, actual, expected))


def main():
    if sys.version_info[:2] != (3, 14):
        raise SystemExit("This extra cross-check requires CPython 3.14.")
    if candidate.SequenceMatcher[str].__origin__ != candidate.SequenceMatcher:
        raise AssertionError("missing generic alias")
    words = ["".join(t) for n in range(7) for t in product("ab", repeat=n)]
    for a, b, junk in product(words, words, (None, "a".__eq__)):
        compare(a, b, junk)
    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(close_matches, range(8)))
    print(
        len(words) ** 2 * 2,
        "matcher comparisons and 2048 threaded ranking checks passed",
    )


if __name__ == "__main__":
    main()
