"""Generators, rendering, restoration and Unicode compatibility probes."""

import html as markup
import re

from observations import ProbeError


def delta(d, n, t, row):
    cases = [
        (["same\n"], ["same\n"]),
        ([], ["new\n"]),
        (["old\n"], []),
        (["A", "B"], ["X", "Y"]),
        (["A"], ["X", "Y"]),
        (["A", "B"], ["Y"]),
        ("identifier\n", "_identifier\n"),
        ("identifier_", "identifier"),
        ("customer_record_name", "customer_record_game"),
        ("abcde-fghij-klmno", "axcde-fghij-klmno!".replace("j", "q")),
        ("abcdefghijklmno", "aXbcdefhijYlmno"),
        ("hello world", "hello\t world"),
        ("    \tindent", "    indent"),
        ("\t\tidentifier1", "\t\tidentifier2"),
        ("value   \n", "value \n"),
        ("", "\n"),
        ("line", "line\n"),
        ("something\r\n", "something\n"),
        (["first1\n", "\n", "last1\n"], ["first2\n", "\n", "last2\n"]),
        (["a", "a", "only", "a"], ["a", "only", "a", "a"]),
        (["old"] + ["same"] * 200 + ["end"], ["new"] + ["same"] * 200 + ["fin"]),
        (["variable1", "variable2"], ["variable3"]),
        (["firstvalue1", "secondvalue1"], ["secondvalue2", "firstvalue2"]),
        (
            ["+ plus", "- minus", "? hint", "  equal"],
            ["- plus", "+ minus", "  hint", "? equal"],
        ),
        ("a" * 65536 + "b", "a" * 65536 + "c"),
        (["old"], ["new"]),
        ([b"hello"], [b"world"]),
        (["# one", "value", "# two"], ["# two", "value", "# one"]),
        ("a\tb cd   xyz", "a\tb ce   xyz"),
        ("testvalue1", "testvalue2"),
        (["prefix", "abcdefghi"], ["prefix", "abcdefgXy"]),
    ]
    if n <= 31:
        a, b = cases[n - 1]
        if isinstance(a, str):
            a, b = [a], [b]
    elif n <= 34:
        shared = "".join(chr(0x400 + i) for i in range(n + 42))
        a, b = (
            [shared + "x" * (100 - len(shared))],
            [shared + "y" * (100 - len(shared))],
        )
    else:
        offset = (-11, -10, -9, 9, 10, 11)[n - 35]
        a, b = ["a"] * 25, ["B"] * 25
        a[12 + offset], b[12] = "parameter1", "parameter2"
    for fn in ("compare", "ndiff"):
        calls = []

        def fail(char):
            calls.append(char)
            if len(calls) == 3:
                raise ProbeError("replacement", char)
            return False

        linejunk = (lambda line: line.startswith("#")) if n == 28 else None
        default = d.IS_CHARACTER_JUNK
        for charjunk in {
            29: (None, default),
            30: (lambda char: True,),
            31: (fail,),
        }.get(n, (default,)):
            old = iter(a) if n == 26 else a.copy()
            if fn == "compare":
                result = t.call(fn, d.Differ(linejunk, charjunk).compare, old, b.copy())
            else:
                result = t.call(fn, d.ndiff, old, b.copy(), linejunk, charjunk)
            if result is not None:
                for which, expected in enumerate((a, b), 1):
                    actual = t.call("restore", d.restore, iter(result), which)
                    t.add("restored", actual == expected)
        if n == 31:
            t.add("callback", calls)


def rest(d, n, t, row):
    records = [
        [],
        ["  line\n"],
        ["?   ^\n"],
        ["x ignored", "!!"],
        ["-X", "+Y", "+"],
        ["- ", "+ ", "  "],
        ["+ a\0b"],
        ["  a\n", "+ b\r\n", "- c\r", "  d"],
        ["  + x", "- - y", "+ ? x"],
        ["+ after", "  middle", "- before"],
        ["--- A\n", "+++ B\n", "@@ -2 +2 @@\n"],
        ["- old", "+ new"],
        [b"+ x"],
        ["  x", None],
    ]
    if n <= 14:
        for which in (1, 2):
            value = records[n - 1]
            t.call(
                "restore", d.restore, iter(value) if n == 12 else value.copy(), which
            )
    elif n <= 23:
        which = [0, 3, -1, True, False, 1.0, "1", None, []][n - 15]
        t.call("restore", d.restore, ["- old", "+ new", "  same"], which)
    elif n <= 34:
        value = [
            "",
            " \t ",
            " \t#  ",
            "##",
            "# text",
            "#\n",
            "\u2003#\u2003",
            "a\0",
            "\n\n",
            b"#",
            None,
        ][n - 24]
        t.call("line", d.IS_LINE_JUNK, value)
        t.call("custom", d.IS_LINE_JUNK, value, pat=lambda s: False)
        t.call("custom-none", d.IS_LINE_JUNK, value, pat=lambda s: None)
    else:
        value = [" ", "\t", "\n", "\r", "\xa0", "\u200b", "", "xx", b" ", None][n - 35]
        t.call("character", d.IS_CHARACTER_JUNK, value)
        t.call("custom", d.IS_CHARACTER_JUNK, value, ws="\n")


def wire(d, n, t, row):
    def lines(items):
        return [str(i) + "\n" for i in items]

    old, new = lines("a"), lines("b")
    pairs = {
        1: ([], []),
        2: (old, old),
        3: ([], new),
        4: (old, []),
        5: (old, lines("ba")),
        6: (old, lines("ab")),
        7: (lines("ba"), old),
        8: (lines("ab"), old),
        9: (old, lines("bc")),
        10: (lines("bc"), old),
        28: (["old\n", "end"], ["new", "last\n"]),
        29: (["embedded\nlf"], ["lf\n"]),
        30: (["@@ -2 +3 @@\n"], ["@@ -3 +4 @@\n"]),
        31: ([b"bad"], new),
        32: (["shared", "ok", b"bad"], ["shared", "new"]),
        39: (old, lines("ba")),
        40: (old, []),
        42: (old, lines("ab")),
        43: (lines("ab"), old),
        46: (["old"], ["new"]),
    }
    a, b = pairs.get(n, (old, new))
    if n in (11, 12, 13, 14, 15, 16, 17, 37):
        count = {12: 15, 13: 1005}.get(n, 24)
        a = lines(range(count))
        b = a.copy()
        if n in (12, 13):
            b[count - 7 : count - 5] = ["X\n", "Y\n"]
        else:
            b[4] = b[-4] = "replaced\n"
    options = dict(fromfile="A", tofile="B")
    options.update(
        {
            14: dict(n=0),
            16: dict(n=100),
            17: dict(n=-1),
            18: dict(fromfile="", tofile=""),
            19: dict(fromfiledate="yesterday"),
            20: dict(tofiledate="today"),
            21: dict(
                fromfiledate="2024-01-01 09:12 +0300",
                tofiledate="2024-01-02 14:07 -0700",
            ),
            22: dict(fromfile="old file\t1", tofile="new file\t2"),
            23: dict(fromfile="old\nname", tofile="new\nname"),
            24: dict(
                fromfile="вчера.txt",
                tofile="明日.txt",
                fromfiledate="日",
                tofiledate="月",
            ),
            25: dict(lineterm=""),
            26: dict(lineterm="\r\n"),
            27: dict(lineterm="<<>>"),
            33: dict(fromfile=b"bytes"),
            34: dict(tofiledate=b"bytes"),
            35: dict(lineterm=b""),
            36: dict(tofile=None),
            37: dict(n=1.5),
            39: dict(n=0),
            40: dict(n=0),
            45: dict(fromfiledate="date", tofiledate=""),
        }.get(n, {})
    )
    for name in ("unified_diff", "context_diff"):
        left, right = (iter(a), iter(b)) if n == 38 else (a.copy(), b.copy())
        t.call(name, getattr(d, name), left, right, **options)


def frag(d, n, t, row):
    fn, case, _ = row.split(chr(96))[1::2]
    a, b = case.split("/")

    def lines(s):
        return [x + "\n" for x in s]

    t.call(
        fn,
        getattr(d, fn),
        lines(a),
        lines(b),
        "A",
        "B",
        n=int(re.search(r"n=(\d+)", row)[1]),
    )


def byte(d, n, t, row):
    a, b = [b"old\n"], [b"new\n"]
    if n == 1:
        a = [bytes(range(256))]
    elif n == 2:
        a = [bytes([k]) for k in range(256)]
    elif n <= 8:
        a = [
            [b"\x80"],
            [b"\xf0\x90"],
            [b"\xef\xbb\xbfdata"],
            [b"\xe9"],
            ["hi".encode("utf-16-le")],
            [b"\0\0"],
        ][n - 3]
        if n == 6:
            b = ["é".encode()]
    elif n == 13:
        a, b = [], []
    elif 15 <= n <= 18:
        a = [[bytearray(b"old")], [memoryview(b"old")], ["old"], a][n - 15]
        if n == 18:
            b = ["new"]
    elif n == 22:
        a = [None]
    old, new, olddate, newdate, context, term = (
        b"A",
        b"B",
        b"date",
        b"newdate",
        1,
        b"\n",
    )
    if n == 9:
        old, new = b"\xe9", b"\xd0"
    if n == 10:
        olddate, newdate = b"\xee", b"\xff"
    if n in (11, 12, 21):
        term = {11: b"\xfe", 12: b"", 21: "\n"}[n]
    if n == 19:
        old = "old"
    if n == 20:
        newdate = "date"
    if n == 26:
        old, new, term = b"\x99", b"\xee", b"\xfe"
    for fn in (d.unified_diff, d.context_diff):

        def callback(*values):
            t.add("arguments", values)
            if n == 23:
                yield b"unexpected"
            elif n == 24:
                yield "\ud801"
            elif n == 25:
                yield "first\n"
                raise ProbeError("bytes", 25)
            else:
                yield from fn(*values)

        params = old, new, olddate, newdate, context, term
        left, right = (iter(a), iter(b)) if n == 14 else (a.copy(), b.copy())
        result = t.call("byte transport", d.diff_bytes, callback, left, right, *params)
        if n <= 14 or n == 26:

            def decode(x):
                return x.decode("ascii", "surrogateescape")

            data = (
                list(map(decode, a)),
                list(map(decode, b)),
                *map(decode, params[:4]),
                context,
                decode(term),
            )
            expected = [s.encode("ascii", "surrogateescape") for s in fn(*data)]
            t.add(
                "independent",
                result == expected and all(type(x) is bytes for x in result),
            )


def html(d, n, t, row):
    old, new = ["old\n"], ["new\n"]
    args = {}
    render = {}
    charset = "utf-8"
    if n <= 6:
        old, new = [
            ([], []),
            (old, old),
            (old, old),
            ([], new),
            (old, []),
            (["a", "b"], ["x"]),
        ][n - 1]
        render["context"] = n == 2
    elif n <= 10:
        before, after = [
            ("longtoken", "longXtoken"),
            ("longXtoken", "longtoken"),
            ("longtoken", "longtaken"),
            ("the quick brown fox", "the quAck brown fax"),
        ][n - 7]
        old, new = [before], [after]
    elif n in (11, 12, 13) or 44 <= n <= 47:
        old = [f"line {i}\n" for i in range(35)]
        new = old.copy()
        for i in {11: [1, 2], 13: [0, 34]}.get(n, [5, 26]):
            new[i] = "changed\n"
        if 44 <= n <= 47:
            render["numlines"] = [0, 1, 3, 5][n - 44]
    elif n <= 18:
        left, right = [
            ("A", ""),
            ("", "B"),
            ("", ""),
            ("日本語", "текст"),
            ("<b>old</b>", "<i>new</i>"),
        ][n - 14]
        render.update(fromdesc=left, todesc=right)
    elif n <= 31:
        old = [
            "<script>a()</script>",
            "&amp;",
            "\"quote'",
            "a   b",
            "123\tx",
            "12345678\told",
            "tail  ",
            "data\r\n",
            "a\0+b\1",
            "abc\u0301e",
            "漢字漢字",
            "a👩‍💻b",
            "1234567890123456",
        ][n - 19 : n - 18]
        if n == 26:
            new = ["data\r"]
        if n >= 28:
            args["wrapcolumn"] = 3
    elif n == 32:
        old = [str(i) + "\n" for i in range(10005)]
        new = old.copy()
        new[10000] = "different\n"
        render.update(context=True, numlines=1)
    elif n == 33:
        args["linejunk"] = lambda s: s.startswith("#")
        old, new = ["#hello", "other"], ["new", "#hello"]
    elif n == 34:
        args["charjunk"] = lambda c: c == "_"
        old, new = ["a_long_name"], ["a_long_name2"]
    elif n == 35:
        old, new = [], []
        render["fromdesc"] = "old"
    elif n <= 39:
        w = [1, 2, 8, 16][n - 36]
        args["tabsize"] = w
        old = ["a" * i + "\t1\tx\n" for i in (w - 1, w, w + 1)]
        new = [s.replace("1", "2") for s in old]
    elif n <= 43:
        w = [1, 2, 7, 80][n - 40]
        args["wrapcolumn"] = w
        old = ["a" * i for i in (w - 1, w, w + 1)]
        new = ["b" * i for i in (w - 1, w, w + 1)]
    elif 48 <= n <= 51:
        old, new = ["café"], ["😄"]
        charset = ["utf-8", "us-ascii", "iso-8859-1", "unknown-codec"][n - 48]
    elif n == 55:
        args["wrapcolumn"] = -1
    elif n == 56:
        old, new = ["x\ud800"], ["y\udfff"]
    renderer = d.HtmlDiff(**args)
    if n == 52:
        t.call("first table", renderer.make_table, old, new)
    if n == 54:
        raw = "<a href='x'>&</a>"
        t.call("application escaped", renderer.make_table, old, new, markup.escape(raw))
        render["fromdesc"] = raw
    for context in (True, False) if 44 <= n <= 47 else (render.get("context", False),):
        render["context"] = context
        t.call("table", renderer.make_table, old.copy(), new.copy(), **render)
        t.call(
            "file",
            renderer.make_file,
            old.copy(),
            new.copy(),
            charset=charset,
            **render,
        )


def uni(d, n, t, row):
    old, new = [
        ("é", "e\u0301"),
        ("a\u0301\u0323", "a\u0323\u0301"),
        ("a", "а"),
        ("σ", "ς"),
        ("ß", "ss"),
        ("İ", "ı"),
        ("العربية", "\u200fالعربية"),
        ("אב123", "אב321"),
        ("カ", "ｶ"),
        ("한", "\u1112\u1161\u11ab"),
        ("☀", "☀️"),
        ("👋🏻", "👋🏿"),
        ("👩‍👩‍👧", "👩👩👧"),
        ("🇮🇹", "🇮🇩"),
        ("\uffff", "\U00010000"),
        ("\U0010ffff", "\ufffd"),
        ("\ud800", "\udc00"),
        ("a\0b", "ab"),
        ("a\nb", "a\u2028b"),
        ("\ufeffab", "a\ufeffb"),
        ("a\u200bb", "a b"),
        ("\t", " " * 8),
        ("é🚀é", "🚀é🚀"),
    ][n - 1]
    for prefix, suffix in [("", ""), ("prefix", "suffix")]:
        a, b = prefix + old + suffix, prefix + new + suffix
        t.matcher(d, a, b)
        delta = t.call("ndiff", d.ndiff, [a], [b])
        if delta is not None:
            for which in (1, 2):
                t.call("restore", d.restore, delta, which)
        t.call("html", d.HtmlDiff().make_table, [a], [b])
