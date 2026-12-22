"""Canonical observations. Keep the call phase and each generator event distinct."""

import json
import struct
from collections.abc import Iterator


class ProbeError(Exception):
    """A user exception. Parameters are part of the observable contract."""


def freeze(value):
    # Avoid JSON coercions (True == 1 == 1.0, tuple -> list, non-text keys).
    cls = type(value)
    name = cls.__name__
    if cls is str:
        try:
            value.encode("utf8")
        except UnicodeEncodeError:
            # Prevent adjacent lone surrogates merging in JSON decoding.
            return [name, list(map(ord, value))]
    if cls in (str, int, bool, type(None)):
        return [name, value]
    if isinstance(value, float):
        return [name, struct.pack("!d", value).hex()]
    if isinstance(value, (bytes, bytearray, memoryview)):
        return [name, bytes(value).hex()]
    if isinstance(value, dict):
        return [name, [[freeze(k), freeze(v)] for k, v in value.items()]]
    if isinstance(value, (list, tuple)):
        return [name, [freeze(item) for item in value]]
    if isinstance(value, (set, frozenset)):
        return [name, sorted(map(freeze, value), key=json.dumps)]
    raise TypeError(f"unsupported test output {name}")


class Trace:
    def __init__(self):
        self.events = []
        self.messages = []
        self.inputs = []

    def add(self, label, value):
        self.events.append([label, freeze(value)])

    def error(self, phase, error):
        cls = type(error)
        payload = freeze(error.args) if isinstance(error, ProbeError) else None
        self.events.append([phase, "raises", cls.__module__, cls.__qualname__, payload])
        self.messages.append([phase, str(error)])

    def call(self, label, fn, *args, **kwargs):
        """Capture one invocation including a deferred or partially yielding error."""
        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            self.error(label + ":call", exc)
            return None
        if isinstance(result, Iterator):
            self.add(label + ":return", type(result).__name__)
            fragments = []
            for number in range(1_000_000):
                try:
                    part = next(result)
                except StopIteration as end:
                    self.add(label + ":end", end.value)
                    return fragments
                except Exception as exc:
                    self.error(f"{label}:next[{number}]", exc)
                    return None
                self.add(f"{label}:yield", part)
                fragments.append(part)
            raise RuntimeError("unexpectedly long output")
        if type(result).__name__ in ("SequenceMatcher", "Differ", "HtmlDiff"):
            self.add(label + ":object", type(result).__name__)
        else:
            self.add(label, result)
        return result

    def matcher(self, d, a, b, junk=None, auto=True, *, bounds=()):
        m = self.call("construct", d.SequenceMatcher, junk, a, b, autojunk=auto)
        if m is not None:
            self.snapshot(m, bounds)
        return m

    def snapshot(self, m, bounds=()):
        self.call("longest", m.find_longest_match, *bounds)
        self.call("blocks", m.get_matching_blocks)
        self.call("opcodes", m.get_opcodes)
        self.call("ratio", m.ratio)
        self.call("quick", m.quick_ratio)
        self.call("real_quick", m.real_quick_ratio)

    def index(self, m):
        self.add("index", (m.bjunk, m.bpopular, m.b2j))
