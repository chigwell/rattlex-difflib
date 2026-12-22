"""Public Python interface of rattlex-difflib."""

from collections.abc import Callable, Generator, Hashable, Iterable, Sequence
from typing import Any, Generic, Literal, NamedTuple, TypeAlias, TypeVar

__all__ = [
    "get_close_matches",
    "ndiff",
    "restore",
    "SequenceMatcher",
    "Differ",
    "IS_CHARACTER_JUNK",
    "IS_LINE_JUNK",
    "context_diff",
    "unified_diff",
    "diff_bytes",
    "HtmlDiff",
    "Match",
]

_Token = TypeVar("_Token", bound=Hashable, default=Any)
_Candidate = TypeVar("_Candidate", bound=Sequence[Hashable])
_Opcode: TypeAlias = tuple[
    Literal["equal", "replace", "delete", "insert"], int, int, int, int
]
_Junk: TypeAlias = Callable[[str], object] | None
_Formatter: TypeAlias = Callable[
    [list[str], list[str], str, str, str, str, int, str], Iterable[str]
]

class Match(NamedTuple):
    a: int
    b: int
    size: int

class SequenceMatcher(Generic[_Token]):
    a: Sequence[_Token]
    b: Sequence[_Token]
    autojunk: bool
    isjunk: Callable[[_Token], object] | None

    def __init__(
        self,
        isjunk: Callable[[_Token], object] | None = None,
        a: Sequence[_Token] = ...,
        b: Sequence[_Token] = ...,
        autojunk: bool = True,
    ) -> None: ...
    @property
    def bjunk(self) -> set[_Token]: ...
    @property
    def bpopular(self) -> set[_Token]: ...
    @property
    def b2j(self) -> dict[_Token, list[int]]: ...
    def set_seq1(self, a: Sequence[_Token]) -> None: ...
    def set_seq2(self, b: Sequence[_Token]) -> None: ...
    def set_seqs(self, a: Sequence[_Token], b: Sequence[_Token]) -> None: ...
    def find_longest_match(
        self, alo: int = 0, ahi: int | None = None, blo: int = 0, bhi: int | None = None
    ) -> Match: ...
    def get_matching_blocks(self) -> list[Match]: ...
    def get_opcodes(self) -> list[_Opcode]: ...
    def get_grouped_opcodes(
        self, n: int = 3
    ) -> Generator[list[_Opcode], None, None]: ...
    def ratio(self) -> float: ...
    def quick_ratio(self) -> float: ...
    def real_quick_ratio(self) -> float: ...

def get_close_matches(
    word: Sequence[Hashable],
    possibilities: Iterable[_Candidate],
    n: int = 3,
    cutoff: float = 0.6,
) -> list[_Candidate]: ...
def IS_LINE_JUNK(line: str, pat: Callable[[str], object] | None = None) -> bool: ...
def IS_CHARACTER_JUNK(ch: str, ws: str = " \t") -> bool: ...

class Differ:
    linejunk: _Junk
    charjunk: _Junk

    def __init__(self, linejunk: _Junk = None, charjunk: _Junk = None) -> None: ...
    def compare(
        self, a: Sequence[str], b: Sequence[str]
    ) -> Generator[str, None, None]: ...

def ndiff(
    a: Sequence[str],
    b: Sequence[str],
    linejunk: _Junk = None,
    charjunk: _Junk = IS_CHARACTER_JUNK,
) -> Generator[str, None, None]: ...
def restore(
    delta: Iterable[str], which: int | Literal["1", "2"]
) -> Generator[str, None, None]: ...
def unified_diff(
    a: Sequence[str],
    b: Sequence[str],
    fromfile: str = "",
    tofile: str = "",
    fromfiledate: str = "",
    tofiledate: str = "",
    n: int = 3,
    lineterm: str = "\n",
) -> Generator[str, None, None]: ...
def context_diff(
    a: Sequence[str],
    b: Sequence[str],
    fromfile: str = "",
    tofile: str = "",
    fromfiledate: str = "",
    tofiledate: str = "",
    n: int = 3,
    lineterm: str = "\n",
) -> Generator[str, None, None]: ...
def diff_bytes(
    dfunc: _Formatter,
    a: Iterable[bytes],
    b: Iterable[bytes],
    fromfile: bytes = b"",
    tofile: bytes = b"",
    fromfiledate: bytes = b"",
    tofiledate: bytes = b"",
    n: int = 3,
    lineterm: bytes = b"\n",
) -> Generator[bytes, None, None]: ...

class HtmlDiff:
    def __init__(
        self,
        tabsize: int = 8,
        wrapcolumn: int | None = None,
        linejunk: _Junk = None,
        charjunk: _Junk = IS_CHARACTER_JUNK,
    ) -> None: ...
    def make_table(
        self,
        fromlines: Sequence[str],
        tolines: Sequence[str],
        fromdesc: str = "",
        todesc: str = "",
        context: bool = False,
        numlines: int = 5,
    ) -> str: ...
    def make_file(
        self,
        fromlines: Sequence[str],
        tolines: Sequence[str],
        fromdesc: str = "",
        todesc: str = "",
        context: bool = False,
        numlines: int = 5,
        *,
        charset: str = "utf-8",
    ) -> str: ...
