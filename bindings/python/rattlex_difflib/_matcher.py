"""CPython-facing objects for the Rattlex difflib library."""

from collections import namedtuple
from operator import index
from struct import pack, unpack
from types import GenericAlias
from . import _native

Match = namedtuple("Match", "a b size", module=__package__)
_TAGS = ("equal", "replace", "delete", "insert")


def _run(op, a=(), b=(), c=(), d=(), params=()):
    return _native.run(op, a, b, c, d, tuple(params) + (0,) * (5 - len(params)))


def _pack(lines):
    words = []
    for line in lines:
        words.append(len(line))
        words.extend(map(ord, line))
    return words


def _unpack(words):
    result = []
    i = 0
    while i < len(words):
        end = i + 1 + words[i]
        if end > len(words):
            raise ValueError("incomplete native line")
        result.append("".join(map(chr, words[i + 1 : end])))
        i = end
    return result


def _codes(ops):
    return [v for t, i, j, k, end in ops for v in (_TAGS.index(t), i, j, k, end)]


def _edits(words):
    it = iter(words)
    return [(_TAGS[tag], i, j, k, end) for tag, i, j, k, end in zip(it, it, it, it, it)]


def _flat(blocks):
    return [value for block in blocks for value in block]


class SequenceMatcher:
    """Compare hashable sequence elements, preserving the direction A -> B."""

    __module__ = __package__
    __class_getitem__ = classmethod(GenericAlias)

    def __init__(self, isjunk=None, a="", b="", autojunk=True):
        self.isjunk = isjunk
        self.autojunk = autojunk
        self.a = self.b = None
        self.set_seqs(a, b)

    def set_seqs(self, a, b):
        self.set_seq1(a)
        self.set_seq2(b)

    def set_seq1(self, a):
        if a is self.a:
            return
        self.a = a
        self.matching_blocks = self.opcodes = None

    def set_seq2(self, b):
        if b is self.b:
            return
        self.b = b
        self.matching_blocks = self.opcodes = self.fullbcount = None
        self._views = None
        self._auto = bool(self.autojunk)
        # Intern only B at construction. A may contain a value whose hash
        # raises, in which case the first lookup must report the exception.
        self._direct = type(b) in (str, bytes)
        self._ints = False
        if not self._direct and self.isjunk is None:
            raw = _native.dense_tuple(b)
            if raw is not None:
                self._tokens, self._ignored, self._ids = raw, (), None
                self._ints = True
                return
        self._ids = ids = {}
        if self._direct:
            self._tokens = b
            if self.isjunk is not None:
                ids.update(dict.fromkeys(b))
                self._ignored = [
                    ord(v) if type(b) is str else v for v in ids if self.isjunk(v)
                ]
            else:
                self._ignored = ()
        else:
            self._tokens = [ids.setdefault(item, len(ids)) for item in b]
            if self._auto:
                len(b)
            self._ignored = (
                []
                if self.isjunk is None
                else [i for x, i in ids.items() if self.isjunk(x)]
            )

    def _index(self):
        if self._views is None:
            if self._ints:
                self._views = _native.index_views(
                    self._tokens, self._tokens, self._auto
                )
                return self._views
            raw = _run(5, (), self._tokens, self._ignored, params=(self._auto,))
            keys = tuple(self._ids) if not self._direct else ()
            pos, ignore, popular = {}, set(), set()
            i = 0
            while i < len(raw):
                token, kind, n = raw[i : i + 3]
                x = (
                    keys[token]
                    if not self._direct
                    else chr(token)
                    if type(self.b) is str
                    else token
                )
                i += 3
                if kind == 0:
                    pos[x] = raw[i : i + n]
                else:
                    (ignore if kind == 1 else popular).add(x)
                i += n
            self._views = pos, ignore, popular
        return self._views

    @property
    def b2j(self):
        return self._index()[0]

    @property
    def bjunk(self):
        return self._index()[1]

    @property
    def bpopular(self):
        return self._index()[2]

    def _pair(self, quick=False):
        a = self.a
        if self._direct and type(a) is type(self.b):
            return a, self._tokens
        if self._ints:
            raw = _native.dense_tuple(a)
            if raw is not None:
                return raw, self._tokens
            # A may have objects which compare equal to ints (e.g. True).
            # Preserve Python dictionary semantics for mixed inputs.
            if self._ids is None:
                self._ids = {x: x for x in self._tokens}
        if self._direct:
            # Avoid collisions between code points and integers when
            # comparing str to bytes, or str to a list of numbers.
            if not self._ids or next(iter(self._ids.values())) is None:
                self._ids = (
                    {x: ord(x) for x in self.b}
                    if type(self.b) is str
                    else {x: x for x in self.b}
                )
        lookup = self._ids.get
        items = (
            a if quick or type(a) in (tuple, list) else (a[i] for i in range(len(a)))
        )
        return [lookup(x, 0xFFFFFFFF) for x in items], self._tokens

    def find_longest_match(self, alo=0, ahi=None, blo=0, bhi=None):
        if self.b is None:
            raise AttributeError("'SequenceMatcher' object has no attribute 'b2j'")
        if ahi is None:
            ahi = len(self.a)
        if bhi is None:
            bhi = len(self.b)
        alo, ahi = index(alo), index(ahi)
        if ahi > len(self.a) and alo < ahi:
            self.a[ahi - 1]
        if alo >= ahi or blo >= bhi:
            return Match(alo, blo, 0)
        a, b = self._pair()
        if alo < 0:
            selected = [a[i] for i in range(alo, ahi)]
            a = "".join(selected) if type(a) is str else selected
            offset, ahi, alo = alo, ahi - alo, 0
        else:
            offset = 0
        i, j, k = _run(
            0,
            a,
            b,
            self._ignored,
            params=(self._auto, alo, ahi, max(0, blo), min(bhi, len(b))),
        )
        return Match(i + offset, j, k)

    def get_matching_blocks(self):
        if self.matching_blocks is None:
            len(self.b)  # The reference resolves the bounds before traversal.
            a, b = self._pair()
            it = iter(_run(1, a, b, self._ignored, params=(self._auto,)))
            self.matching_blocks = [Match(i, j, n) for i, j, n in zip(it, it, it)]
        return self.matching_blocks

    def get_opcodes(self):
        if self.opcodes is None:
            self.opcodes = _edits(_run(2, _flat(self.get_matching_blocks())))
        return self.opcodes

    def get_grouped_opcodes(self, n=3):
        codes = self.get_opcodes()
        # Rattlex groups integer coordinates. Scale exactly representable
        # fractional contexts before the call and restore coordinate types.
        scale = 1
        if isinstance(n, float):
            width, scale = n.as_integer_ratio()
        else:
            width = index(n)
        packed = _codes(codes)
        if scale > 1:
            packed = [x * scale if i % 5 else x for i, x in enumerate(packed)]
        width = min(max(width, -0x7FFFFFFF), 0x7FFFFFFF)
        words = _run(10, packed, params=(width & 0xFFFFFFFF,))
        group = []
        it = iter(words)
        for tag, *coords in zip(it, it, it, it, it):
            if tag == 4:
                yield group
                group = []
            else:
                if n < 0:
                    coords = [x - 2**32 if x >= 2**31 else x for x in coords]
                if scale > 1:
                    coords = [x / scale if x % scale else x // scale for x in coords]
                op = (_TAGS[tag], *coords)
                if (
                    not group
                    and codes
                    and codes[0][0] == "equal"
                    and tag == 0
                    and coords[1] == codes[0][2]
                ):
                    codes[0] = op
                if (
                    codes
                    and codes[-1][0] == "equal"
                    and tag == 0
                    and coords[0] == codes[-1][1]
                ):
                    codes[-1] = op
                group.append(op)

    def ratio(self):
        blocks = self.get_matching_blocks()
        result = _native.block_score(blocks, self.a, self.b)
        if result is not None:
            return result
        return _native.score(_flat(blocks), len(self.a), len(self.b), 0)

    def quick_ratio(self):
        if self.b is None:
            raise AttributeError(
                "'SequenceMatcher' object has no attribute 'fullbcount'"
            )
        a, b = self._pair(quick=True)
        return _native.score(_run(3, a, b), len(self.a), len(self.b), 1)

    def real_quick_ratio(self):
        return _native.length_score(self.a, self.b)


def get_close_matches(word, possibilities, n=3, cutoff=0.6):
    if not n > 0:
        raise ValueError("n must be > 0: %r" % (n,))
    if not 0.0 <= cutoff <= 1.0:
        raise ValueError("cutoff must be in [0.0, 1.0]: %r" % (cutoff,))
    if (
        type(word) is str
        and type(possibilities) in (list, tuple)
        and type(n) is int
        and type(cutoff) in (int, float)
    ):
        values = tuple(possibilities)
        if all(type(item) is str for item in values):
            low, high = unpack("<II", pack("<d", cutoff))
            ids = _run(7, word, values, params=(min(n, len(values)), low, high))
            return [values[i] for i in ids]
    m = SequenceMatcher(None, "", word)
    pool, scores = [], []
    for item in possibilities:
        m.set_seq1(item)
        if (
            m.real_quick_ratio() >= cutoff
            and m.quick_ratio() >= cutoff
            and m.ratio() >= cutoff
        ):
            pool.append(item)
            scores.extend(
                (
                    sum(block.size for block in m.get_matching_blocks()),
                    len(item) + len(word),
                )
            )
    if not pool:
        return []
    limit = index(min(n, len(pool)))
    order = _run(6, scores, params=(limit,))
    # Python owns rich comparisons between arbitrary tied candidates.
    result, tied = [], []
    for token in order:
        if token == 0xFFFFFFFF:
            result.extend(sorted(tied, reverse=True))
            tied = []
        else:
            tied.append(pool[token])
    result.extend(sorted(tied, reverse=True))
    return result[:limit]
