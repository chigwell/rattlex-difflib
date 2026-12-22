"""CPython protocols for Rattlex delta, patch and HTML renderers."""

from operator import index
from threading import Lock

from ._matcher import SequenceMatcher, _codes, _pack, _run, _unpack
from ._native import bytes_only, format_lines, line_junk, restore_one


def _text(words):
    return "".join(map(chr, words))


def IS_LINE_JUNK(line, pat=None):
    if pat is not None:
        return pat(line) is not None
    if type(line) is not str:
        # Preserve the strip and containment protocols for non-text objects.
        return line.strip() in "#"
    return line_junk(line)


def IS_CHARACTER_JUNK(ch, ws=" \t"):
    if type(ch) is str and type(ws) is str:
        return bool(_run(13, ch, ws)[0])
    return ch in ws


def restore(delta, which):
    side = int(which)
    if side not in (1, 2):
        raise ValueError("unknown delta choice (must be 1 or 2): %r" % which)
    for line in delta:
        result = restore_one(line, side)
        if result is NotImplemented:
            # Custom sequence objects can observe both slice operations.
            prefix = line[:2]
            if isinstance(prefix, str) and _run(14, prefix, params=(side,))[0]:
                yield line[2:]
        elif result is not None:
            yield result


def _format_range_unified(start, stop):
    return _text(_run(15, params=(start, stop, 0)))


def _format_range_context(start, stop):
    return _text(_run(15, params=(start, stop, 1)))


def _check_types(a, b, *args):
    for seq in (a, b):
        if seq and not isinstance(seq[0], str):
            raise TypeError(
                "lines to compare must be str, not %s (%r)"
                % (type(seq[0]).__name__, seq[0])
            )
    for seq in (a, b):
        if isinstance(seq, str):
            raise TypeError(
                "input must be a sequence of strings, not %s" % type(seq).__name__
            )
    for value in args:
        if not isinstance(value, str):
            raise TypeError("all arguments must be str, not: %r" % (value,))


def _patch(a, b, headers, n, context, binary=False):
    if binary:
        packed_headers = []
        for value in headers:
            packed_headers.append(len(value))
            packed_headers.extend(value)
    else:
        _check_types(a, b, *headers)
        packed_headers = _pack(headers)
    ops = SequenceMatcher(None, a, b).get_opcodes()
    fractional = isinstance(n, float)
    width = int(n * 1_000_000) if fractional else index(n)
    width = max(-(1 << 63), min((1 << 63) - 1, width))
    stream = _run(
        22,
        _codes(ops),
        packed_headers,
        params=(width & 0xFFFFFFFF, (width >> 32) & 0xFFFFFFFF, context, fractional),
    )
    # Native control records are literal strings. Body records request a
    # Python slice when the generator reaches it. A later malformed line
    # must not hide already yielded headers or earlier lines.
    pos = 0
    while pos < len(stream):
        size = stream[pos]
        pos += 1
        if size != 0xFFFFFFFF:
            literal = stream[pos : pos + size]
            yield bytes(literal) if binary else _text(literal)
            pos += size
            continue
        side, mark, space, lo, hi, invalid = stream[pos : pos + 6]
        pos += 6
        if invalid:
            raise TypeError(
                "slice indices must be integers or None or have an __index__ method"
            )
        if width < 0:
            if lo >= 1 << 31:
                lo -= 1 << 32
            if hi >= 1 << 31:
                hi -= 1 << 32
        prefix = bytes((mark,)) + b" " * space if binary else chr(mark) + " " * space
        for item in (a, b)[side][lo:hi]:
            yield prefix + item


def unified_diff(
    a, b, fromfile="", tofile="", fromfiledate="", tofiledate="", n=3, lineterm="\n"
):
    yield from _patch(
        a, b, (fromfile, tofile, fromfiledate, tofiledate, lineterm), n, False
    )


def context_diff(
    a, b, fromfile="", tofile="", fromfiledate="", tofiledate="", n=3, lineterm="\n"
):
    yield from _patch(
        a, b, (fromfile, tofile, fromfiledate, tofiledate, lineterm), n, True
    )


def _decode(value):
    if type(value) is bytes:
        return _text(_run(23, value))
    try:
        return value.decode("ascii", "surrogateescape")
    except AttributeError as exc:
        raise TypeError(
            "all arguments must be bytes, not %s (%r)" % (type(value).__name__, value)
        ) from exc


def diff_bytes(
    dfunc,
    a,
    b,
    fromfile=b"",
    tofile=b"",
    fromfiledate=b"",
    tofiledate=b"",
    n=3,
    lineterm=b"\n",
):
    # ASCII/surrogateescape is injective and the built-in patch renderers
    # emit ASCII control records. Compare exact byte strings directly and
    # copy their original payloads, bypassing a codec round trip per line.
    if (
        (dfunc is unified_diff or dfunc is context_diff)
        and type(a) in (list, tuple)
        and type(b) in (list, tuple)
    ):
        left, right = tuple(a), tuple(b)
        headers = fromfile, tofile, fromfiledate, tofiledate, lineterm
        if bytes_only(left) and bytes_only(right) and bytes_only(headers):
            yield from _patch(
                left, right, headers, n, dfunc is context_diff, binary=True
            )
            return
    lines = dfunc(
        list(map(_decode, a)),
        list(map(_decode, b)),
        _decode(fromfile),
        _decode(tofile),
        _decode(fromfiledate),
        _decode(tofiledate),
        n,
        _decode(lineterm),
    )
    for value in lines:
        if type(value) is str:
            encoded = _run(24, value)
            if encoded or not value:
                yield bytes(encoded)
                continue
        # User objects own their encode protocol. Let CPython construct the
        # exact codec error if the native encoder rejected a character.
        yield value.encode("ascii", "surrogateescape")


class Differ:
    """Compare line sequences using the native line and character matchers."""

    def __init__(self, linejunk=None, charjunk=None):
        self.linejunk = linejunk
        self.charjunk = charjunk

    def _qformat(self, aline, bline, atags, btags):
        yield from _unpack(_run(20, aline, bline, atags, btags))

    def _fancy_replace(self, a, alo, ahi, b, blo, bhi):
        old = [a[i] for i in range(alo, ahi)]
        new = [b[j] for j in range(blo, bhi)]
        if self.charjunk is IS_CHARACTER_JUNK and new and type(new[0]) is str:
            yield from _unpack(
                _run(16, [1, 0, len(old), 0, len(new)], _pack(old), _pack(new), " \t")
            )
            return
        left, right = _pack(map(str, old)), _pack(map(str, new))
        state = (0, 0, 0)
        previous = None
        ignored = []
        # Each call resumes the native window search for one target line.
        # Evaluating callbacks here preserves Python exceptions and reentry.
        while state[2] <= len(new):
            if state[2] < len(new):
                target = new[state[2]]
                if self.charjunk is not None and target is not previous:
                    ignored = [
                        ord(ch) for ch in dict.fromkeys(target) if self.charjunk(ch)
                    ]
                    previous = target
            words = _run(21, left, right, ignored, params=state)
            state = words[:3]
            yield from _unpack(words[3:])

    def compare(self, a, b):
        ops = SequenceMatcher(self.linejunk, a, b).get_opcodes()
        if self.charjunk is None or self.charjunk is IS_CHARACTER_JUNK:
            left, right = tuple(a), tuple(b)
            if all(type(x) is str for x in left) and all(type(x) is str for x in right):
                ignored = () if self.charjunk is None else " \t"
                yield from _run(16, _codes(ops), left, right, ignored)
                return
        for tag, alo, ahi, blo, bhi in ops:
            if tag == "replace":
                yield from self._fancy_replace(a, alo, ahi, b, blo, bhi)
            else:
                old = [str(a[k]) for k in range(alo, ahi)]
                new = [str(b[k]) for k in range(blo, bhi)]
                code = _codes([(tag, 0, len(old), 0, len(new))])
                yield from _unpack(_run(16, code, _pack(old), _pack(new)))


def ndiff(a, b, linejunk=None, charjunk=IS_CHARACTER_JUNK):
    return Differ(linejunk, charjunk).compare(a, b)


def _mdiff(fromlines, tolines, context=None, linejunk=None, charjunk=IS_CHARACTER_JUNK):
    delta = _pack(ndiff(fromlines, tolines, linejunk, charjunk))
    words = _run(18, delta, params=(context is not None, context or 0))
    pos = 0
    while pos < len(words):
        _, flag, left, right = words[pos : pos + 4]
        pos += 4
        middle = pos + words[pos] + 1
        stop = middle + words[middle] + 1
        if flag == 2:
            yield None, None, None
        else:
            yield (
                (left or "", _text(words[pos + 1 : middle])),
                (right or "", _text(words[middle + 1 : stop])),
                bool(flag),
            )
        pos = stop


_prefix_lock = Lock()


class HtmlDiff:
    """Render side-by-side differences. Descriptions are trusted HTML."""

    _default_prefix = 0

    def __init__(
        self, tabsize=8, wrapcolumn=None, linejunk=None, charjunk=IS_CHARACTER_JUNK
    ):
        self._tabsize = tabsize
        self._wrapcolumn = wrapcolumn
        self._linejunk = linejunk
        self._charjunk = charjunk

    def _tab_newline_replace(self, fromlines, tolines):
        def normalize(lines):
            if type(lines) in (list, tuple):
                lines = tuple(lines)
                if all(type(x) is str for x in lines):
                    return format_lines(
                        lines, None, (max(0, index(self._tabsize)), 0, 0, 0, 0)
                    )
            return _unpack(
                _run(17, _pack(lines), params=(max(0, index(self._tabsize)),))
            )

        return normalize(fromlines), normalize(tolines)

    def _render(self, fromlines, tolines, fromdesc, todesc, context, numlines, charset):
        with _prefix_lock:
            prefix = HtmlDiff._default_prefix
            HtmlDiff._default_prefix += 1
        self._prefix = [f"from{prefix}_", f"to{prefix}_"]
        a, b = self._tab_newline_replace(fromlines, tolines)
        delta = tuple(ndiff(a, b, self._linejunk, self._charjunk))
        width = index(self._wrapcolumn or 0)
        if width < 0:
            raise RecursionError("invalid negative wrapcolumn")
        headers = _pack([fromdesc, todesc, charset or ""])
        return format_lines(
            delta,
            headers,
            (prefix, width, bool(context), index(numlines), charset is not None),
        )

    def make_table(
        self, fromlines, tolines, fromdesc="", todesc="", context=False, numlines=5
    ):
        return self._render(
            fromlines, tolines, fromdesc, todesc, context, numlines, None
        )

    def make_file(
        self,
        fromlines,
        tolines,
        fromdesc="",
        todesc="",
        context=False,
        numlines=5,
        *,
        charset="utf-8",
    ):
        markup = self._render(
            fromlines, tolines, fromdesc, todesc, context, numlines, charset
        )
        return markup.encode(charset, "xmlcharrefreplace").decode(charset)
