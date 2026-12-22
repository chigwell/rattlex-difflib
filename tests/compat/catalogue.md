# difflib compatibility test catalogue

**633 scenario IDs · 17 suites · target CPython v3.14.0 · Python-facing Rattlex implementation**

[Reference implementation](https://github.com/python/cpython/blob/v3.14.0/Lib/difflib.py) · [Test suite](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py) · [Documentation](https://github.com/python/cpython/blob/v3.14.0/Doc/library/difflib.rst) · [HTML fixture](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib_expect.html)

## Acceptance rules

- P0 covers core compatibility. P1 covers extended parity, robustness and integration. P2 covers performance characterization. Priorities indicate execution order. All public APIs remain in scope.
- Use the tagged CPython interpreter as oracle with identical fresh inputs. For every unspecified outcome compare exact value, Python type, iteration order, exception class and failure phase. Track message text separately for version drift. For generators retain emitted fragments before failure.
- Treat undocumented inputs, private implementation choices, cache identity and subclass dispatch as characterization cases. Record intentional differences separately. Never require reproducing a crash, unbounded allocation or hang.
- Use fresh matchers unless a scenario specifies reuse. A is the old sequence and B the new sequence. Treat bare sample tokens as literal strings. Preserve whitespace, line endings and argument direction. Do not assume shortest edits or symmetric similarity.
- The GOLD and FRAG tables are local CPython 3.12.16 samples. The tagged reference takes precedence. This catalogue contains specifications only. No candidate implementation has been tested.

## Suite index

| Suite | Priority | IDs | Focus |
|---|---|---:|---|
| [API](#api) | P0 | 34 | Python interface and call contracts |
| [MATCH](#match) | P0 | 26 | Bounded longest contiguous match |
| [JUNK](#junk) | P0 | 43 | Junk filtering and popularity thresholds |
| [SEQ](#seq) | P1 | 31 | Sequence protocol, equality and hashing |
| [OPS](#ops) | P0 | 37 | Block decomposition and edit scripts |
| [STATE](#state) | P0 | 33 | Cache invalidation and object lifetime |
| [SCORE](#score) | P0 | 43 | Similarity and ranking |
| [DELTA](#delta) | P0 | 40 | Differ.compare, ndiff and intraline alignment |
| [REST](#rest) | P0 | 44 | Restoration and junk predicates |
| [WIRE](#wire) | P0 | 46 | Unified and context diff protocols |
| [BYTE](#byte) | P0 | 26 | Lossless diff_bytes transport |
| [HTML](#html) | P1 | 56 | HtmlDiff rendering and navigation |
| [UNI](#uni) | P1 | 23 | Text representation and normalization |
| [FUZZ](#fuzz) | P1 | 27 | Properties, differential fuzzing and fault isolation |
| [PERF](#perf) | P2 | 38 | Scaling, latency and resource limits |
| [GOLD](#gold) | P0 | 40 | Exact matcher vectors |
| [FRAG](#frag) | P0 | 46 | Exact patch fragment vectors |

[Upstream test index](#upstream-test-index)

## API

**Python interface and call contracts** · P0

Compare against the tagged module. For generators record call, first advance, subsequent yields and terminal exception separately.

- [ ] **API-001** `SequenceMatcher` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-002** `SequenceMatcher` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-003** `Match` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-004** `Match` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-005** `Differ` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-006** `Differ` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-007** `HtmlDiff` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-008** `HtmlDiff` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-009** `get_close_matches` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-010** `get_close_matches` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-011** `ndiff` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-012** `ndiff` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-013** `restore` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-014** `restore` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-015** `unified_diff` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-016** `unified_diff` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-017** `context_diff` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-018** `context_diff` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-019** `diff_bytes` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-020** `diff_bytes` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-021** `IS_LINE_JUNK` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-022** `IS_LINE_JUNK` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-023** `IS_CHARACTER_JUNK` — compare parameter names, kinds, order and defaults with inspect.signature. Bind every optional argument by name.
- [ ] **API-024** `IS_CHARACTER_JUNK` — supply an unknown keyword and then excess positional arguments separately. Require TypeError at binding.
- [ ] **API-025** Compare wildcard imports against all 12 names in the reference export list.
- [ ] **API-026** Match(2,3,4) — verify tuple equality, indexing, unpacking, hash, repr and fields a, b, size.
- [ ] **API-027** Match — assign to size. Require AttributeError and unchanged tuple.
- [ ] **API-028** Match — pickle round-trip across supported protocols. Preserve type and field order.
- [ ] **API-029** SequenceMatcher — construct with no arguments. Expect two empty sequences and ratio 1.0.
- [ ] **API-030** Pass a sequence as the first positional argument with nonempty B. Check interpretation as isjunk and failure when invoked.
- [ ] **API-031** Subclass SequenceMatcher and override get_matching_blocks. Compare dispatch from ratio and get_opcodes.
- [ ] **API-032** Subclass Differ and override compare. Confirm normal Python method resolution.
- [ ] **API-033** Pass charset positionally to make_file. Require TypeError.
- [ ] **API-034** Import twice under separate aliases. Confirm class identity and no output to stdout or stderr.

## MATCH

**Bounded longest contiguous match** · P0

Triples are (A offset, B offset, size). Bounds are half-open. Use default junk settings unless specified.

- [ ] **MATCH-001** Empty A and B — expect (0,0,0).
- [ ] **MATCH-002** A=ab, B=cd, search [1,2) × [1,2) — expect (1,1,0).
- [ ] **MATCH-003** A=xxab, B=yabz — expect (2,1,2).
- [ ] **MATCH-004** A=abXYcd, B=cdZZab — prefer (0,4,2) despite earlier B occurrence of cd.
- [ ] **MATCH-005** A=ab, B=abXab — prefer (0,0,2).
- [ ] **MATCH-006** A=ab, B=abXab, blo=1 — select (0,3,2).
- [ ] **MATCH-007** A=abcde, B=abcde, alo=2, bhi=4 — clip to (2,2,2).
- [ ] **MATCH-008** A=aaaa, B=aaa, alo=1 — expect (1,0,3).
- [ ] **MATCH-009** A=ab, B=cab, ahi=0, blo=2 — expect (0,2,0).
- [ ] **MATCH-010** A=abc, B=abc, blo=bhi=2 — expect (0,2,0).
- [ ] **MATCH-011** A=acab, B=abacab — require the full match (0,2,4) despite a shared prefix.
- [ ] **MATCH-012** A=abXcd, B=abcd — longest contiguous size 2 even though four elements match across blocks.
- [ ] **MATCH-013** Explicit None upper bounds — identical to omitted bounds.
- [ ] **MATCH-014** Search a short window after computing full opcodes. Verify no cached full-range answer leaks into it.
- [ ] **MATCH-015** Restrict a popular symbol to a rare local occurrence. Retain global B classification.
- [ ] **MATCH-016** Exhaust all valid subranges of binary strings of lengths 0–5. Compare with independent enumeration ordered by descending length, ascending A, ascending B.
- [ ] **MATCH-017** negative alo on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-018** negative blo on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-019** ahi beyond A on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-020** bhi beyond B on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-021** reversed A bounds on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-022** reversed B bounds on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-023** float alo on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-024** None blo on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-025** non-integral ahi on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.
- [ ] **MATCH-026** huge integer blo on equal three-token inputs — capture reference value or exception. Require safe termination even outside documented bounds.

## JUNK

**Junk filtering and popularity thresholds** · P0

For threshold rows put k copies of X first in B and fill the remainder with distinct non-X tokens. Inspect bpopular, bjunk and b2j after construction.

- [ ] **JUNK-001** B length 99, k=1 — X indexed at positions 0 through 0, absent from bpopular.
- [ ] **JUNK-002** B length 99, k=2 — X indexed at positions 0 through 1, absent from bpopular.
- [ ] **JUNK-003** B length 100, k=2 — X indexed at positions 0 through 1, absent from bpopular.
- [ ] **JUNK-004** B length 100, k=3 — X indexed at positions 0 through 2, absent from bpopular.
- [ ] **JUNK-005** B length 199, k=2 — X indexed at positions 0 through 1, absent from bpopular.
- [ ] **JUNK-006** B length 199, k=3 — X indexed at positions 0 through 2, absent from bpopular.
- [ ] **JUNK-007** B length 200, k=3 — X indexed at positions 0 through 2, absent from bpopular.
- [ ] **JUNK-008** B length 200, k=4 — X in bpopular, absent from b2j.
- [ ] **JUNK-009** B length 201, k=3 — X indexed at positions 0 through 2, absent from bpopular.
- [ ] **JUNK-010** B length 201, k=4 — X in bpopular, absent from b2j.
- [ ] **JUNK-011** B length 299, k=3 — X indexed at positions 0 through 2, absent from bpopular.
- [ ] **JUNK-012** B length 299, k=4 — X in bpopular, absent from b2j.
- [ ] **JUNK-013** B length 300, k=4 — X indexed at positions 0 through 3, absent from bpopular.
- [ ] **JUNK-014** B length 300, k=5 — X in bpopular, absent from b2j.
- [ ] **JUNK-015** B length 301, k=4 — X indexed at positions 0 through 3, absent from bpopular.
- [ ] **JUNK-016** B length 301, k=5 — X in bpopular, absent from b2j.
- [ ] **JUNK-017** B length 399, k=4 — X indexed at positions 0 through 3, absent from bpopular.
- [ ] **JUNK-018** B length 399, k=5 — X in bpopular, absent from b2j.
- [ ] **JUNK-019** B length 400, k=5 — X indexed at positions 0 through 4, absent from bpopular.
- [ ] **JUNK-020** B length 400, k=6 — X in bpopular, absent from b2j.
- [ ] **JUNK-021** B length 999, k=10 — X indexed at positions 0 through 9, absent from bpopular.
- [ ] **JUNK-022** B length 999, k=11 — X in bpopular, absent from b2j.
- [ ] **JUNK-023** B length 1000, k=11 — X indexed at positions 0 through 10, absent from bpopular.
- [ ] **JUNK-024** B length 1000, k=12 — X in bpopular, absent from b2j.
- [ ] **JUNK-025** B length 10000, k=101 — X indexed at positions 0 through 100, absent from bpopular.
- [ ] **JUNK-026** B length 10000, k=102 — X in bpopular, absent from b2j.
- [ ] **JUNK-027** Disable autojunk at length 200 with four X tokens. Keep all four positions.
- [ ] **JUNK-028** Mark frequent X explicitly as junk. Require membership in bjunk only.
- [ ] **JUNK-029** Classify a token present only in A. Confirm isjunk never receives it.
- [ ] **JUNK-030** Count callback invocations on repeated B values. Expect one call per distinct key on index build.
- [ ] **JUNK-031** Use isjunk returning a truthy non-bool. Compare truth conversion and classification.
- [ ] **JUNK-032** A and B entirely spaces with space junk — retain aligned equal run.
- [ ] **JUNK-033** A="x   ", B="y   ", space junk — no anchor, expect size zero.
- [ ] **JUNK-034** A="  a  ", B="  a  ", space junk — extend both sides to size five.
- [ ] **JUNK-035** A="x a ", B="y a ", space junk — extend to (1,1,3).
- [ ] **JUNK-036** Clip junk extension with alo and bhi. Require both bounds respected.
- [ ] **JUNK-037** A=X repeated 200, B identical — full prefix matches despite an empty index.
- [ ] **JUNK-038** A=Y + 200 X, B=200 X — default ratio zero, disabled autojunk gives 400/401.
- [ ] **JUNK-039** A=200 X + Y, B=200 X — aligned prefix survives filtering.
- [ ] **JUNK-040** Surround one rare equal anchor with popular symbols. Extend through all adjacent equal non-junk tokens.
- [ ] **JUNK-041** Place a junk token between anchor and popular suffix. Compare the two extension phases exactly.
- [ ] **JUNK-042** Swap sequences of lengths 199 and 200. Recompute popularity from B only.
- [ ] **JUNK-043** Use nonconsecutive equal keys. Verify ascending position lists and disjoint index, popular and junk sets.

## SEQ

**Sequence protocol, equality and hashing** · P1

Compare longest match, blocks, opcodes and all scores with CPython. Preserve input objects and ordering.

- [ ] **SEQ-001** tuple versus list with equal elements — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-002** bytes versus list of integer octets — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-003** bytearray versus bytes — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-004** memoryview of unsigned bytes versus signed bytes above 127 — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-005** range with negative step versus reversed tuple — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-006** str versus bytes containing the same ASCII — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-007** nested hashable tuples with repeated prefixes — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-008** frozensets constructed in different orders — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-009** True, 1 and 1.0 mixed as equal keys — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-010** positive and negative zero — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-011** same NaN instance reused on both sides — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-012** distinct NaNs with identical bit patterns — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-013** integers wider than 128 bits — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-014** None interleaved with strings — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-015** equal custom objects with distinct identities — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-016** unequal objects with a constant hash — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-017** objects whose ordering raises but equality works — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-018** custom indexed sequence without slicing — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-019** unhashable list in B at construction — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-020** unhashable list in A at first lookup — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-021** iterator-only A — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-022** iterator-only B — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-023** None as explicit A — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-024** None as explicit B — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-025** raising __len__ — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-026** raising __getitem__ midway through comparison — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-027** raising __hash__ during B construction — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-028** raising __eq__ on a collision — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-029** comparison result with raising __bool__ — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-030** isjunk raising a user-defined exception — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.
- [ ] **SEQ-031** isjunk calling a separate matcher recursively — compare results or exception class and first failing operation. Check callback exceptions retain their original payload.

## OPS

**Block decomposition and edit scripts** · P0

- [ ] **OPS-001** No matches — return just Match(len(A),len(B),0).
- [ ] **OPS-002** Equal nonempty sequences — one full block and one sentinel.
- [ ] **OPS-003** Every real block has positive size and equal slices.
- [ ] **OPS-004** Block ends never exceed either next start.
- [ ] **OPS-005** Coalesce consecutive blocks touching in both coordinates.
- [ ] **OPS-006** Keep adjacent A matches separate when B has an insertion.
- [ ] **OPS-007** Keep adjacent B matches separate when A has a deletion.
- [ ] **OPS-008** Require exactly one zero-size block, always last.
- [ ] **OPS-009** Check every opcode starts at the preceding pair of ends, beginning at (0,0).
- [ ] **OPS-010** Verify final endpoints consume both inputs. Empty/empty yields no edits.
- [ ] **OPS-011** equal — identical nonempty slices.
- [ ] **OPS-012** insert — zero A width and positive B width.
- [ ] **OPS-013** delete — positive A width and zero B width.
- [ ] **OPS-014** replace — both widths positive, including unequal lengths.
- [ ] **OPS-015** Replay forward using A for equal spans and B for insert/replace. Require B exactly.
- [ ] **OPS-016** Replay backward by swapping coordinates and inverting insert/delete. Require A exactly.
- [ ] **OPS-017** Moved paragraph — compare ordered delete/insert or replacement choices. Forbid a new move tag.
- [ ] **OPS-018** A=tide, B=diet — preserve directional alignment even when a longer common subsequence exists.
- [ ] **OPS-019** Repeated method calls — compare list identity with CPython separately from content.
- [ ] **OPS-020** Consume grouped output and inspect cached opcodes again. Record any reference mutation of boundary equal spans.
- [ ] **OPS-021** Two replacements separated by 1 unique equal lines, n=0 — expect two groups. Check exact leading and trailing context limits.
- [ ] **OPS-022** Two replacements separated by 1 unique equal lines, n=1 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-023** Two replacements separated by 2 unique equal lines, n=1 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-024** Two replacements separated by 3 unique equal lines, n=1 — expect two groups. Check exact leading and trailing context limits.
- [ ] **OPS-025** Two replacements separated by 3 unique equal lines, n=2 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-026** Two replacements separated by 4 unique equal lines, n=2 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-027** Two replacements separated by 5 unique equal lines, n=2 — expect two groups. Check exact leading and trailing context limits.
- [ ] **OPS-028** Two replacements separated by 5 unique equal lines, n=3 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-029** Two replacements separated by 6 unique equal lines, n=3 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-030** Two replacements separated by 7 unique equal lines, n=3 — expect two groups. Check exact leading and trailing context limits.
- [ ] **OPS-031** Two replacements separated by 19 unique equal lines, n=10 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-032** Two replacements separated by 20 unique equal lines, n=10 — expect one group. Check exact leading and trailing context limits.
- [ ] **OPS-033** Two replacements separated by 21 unique equal lines, n=10 — expect two groups. Check exact leading and trailing context limits.
- [ ] **OPS-034** Identical inputs with n=0 and n=3 — no groups.
- [ ] **OPS-035** Context larger than input — retain complete surrounding equal spans.
- [ ] **OPS-036** Negative n — snapshot grouping and slice offsets as version-specific behavior.
- [ ] **OPS-037** Noninteger n on a long equal gap — compare failure timing or returned coordinates.

## STATE

**Cache invalidation and object lifetime** · P0

Start with A=abca and B=bcab. Prime the named result. After the change compare all methods and exposed index state with a fresh matcher unless identity reuse is explicitly under test.

- [ ] **STATE-001** Prime quick_ratio, then set_seq1 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-002** Prime quick_ratio, then set_seq2 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-003** Prime quick_ratio, then set_seqs with inputs swapped. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-004** Prime quick_ratio, then replace B with 300 identical symbols. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-005** Prime quick_ratio, then replace A with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-006** Prime quick_ratio, then replace B with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-007** Prime get_matching_blocks, then set_seq1 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-008** Prime get_matching_blocks, then set_seq2 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-009** Prime get_matching_blocks, then set_seqs with inputs swapped. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-010** Prime get_matching_blocks, then replace B with 300 identical symbols. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-011** Prime get_matching_blocks, then replace A with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-012** Prime get_matching_blocks, then replace B with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-013** Prime get_opcodes, then set_seq1 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-014** Prime get_opcodes, then set_seq2 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-015** Prime get_opcodes, then set_seqs with inputs swapped. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-016** Prime get_opcodes, then replace B with 300 identical symbols. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-017** Prime get_opcodes, then replace A with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-018** Prime get_opcodes, then replace B with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-019** Prime ratio followed by quick_ratio, then set_seq1 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-020** Prime ratio followed by quick_ratio, then set_seq2 to empty. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-021** Prime ratio followed by quick_ratio, then set_seqs with inputs swapped. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-022** Prime ratio followed by quick_ratio, then replace B with 300 identical symbols. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-023** Prime ratio followed by quick_ratio, then replace A with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-024** Prime ratio followed by quick_ratio, then replace B with an equal distinct object. Verify recomputed results and sentinel coordinates.
- [ ] **STATE-025** Reuse identical B object. Verify no new junk callbacks.
- [ ] **STATE-026** Change only A across 1,000 queries. Verify B classification runs once.
- [ ] **STATE-027** Mutate A in place and pass the same identity. Characterize stale caches against CPython.
- [ ] **STATE-028** Mutate B in place and pass the same identity. Characterize index reuse.
- [ ] **STATE-029** After in-place mutation supply distinct copies. Verify recovery against fresh state.
- [ ] **STATE-030** Alternate two independent matchers sharing B with opposite junk predicates. Prevent cache cross-talk.
- [ ] **STATE-031** Replace both inputs, drop external references and collect. Confirm obsolete tokens are reclaimable once result references are released.
- [ ] **STATE-032** Change the junk callback before installing a new B. Check reclassification.
- [ ] **STATE-033** Suspend grouped iteration, change inputs, then resume. Compare remaining groups to the reference trace.

## SCORE

**Similarity and ranking** · P0

- [ ] **SCORE-001** All three scores return float 1.0 for empty/empty.
- [ ] **SCORE-002** Exactly one empty input — all three scores zero.
- [ ] **SCORE-003** Disjoint equal-length inputs — exact and quick zero, real_quick one.
- [ ] **SCORE-004** A=ab, B=ba — exact 0.5, both upper bounds one.
- [ ] **SCORE-005** A=aaa, B=ab — multiset intersection one, quick 0.4 and real_quick 0.8.
- [ ] **SCORE-006** A=tide, B=diet — ratio 0.25. Reverse direction gives 0.5.
- [ ] **SCORE-007** Check ratio equals twice the sum of block sizes divided by total nonzero length.
- [ ] **SCORE-008** Check quick_ratio against independent multiset intersection including junk and popular tokens.
- [ ] **SCORE-009** Check real_quick_ratio against twice the shorter length divided by total nonzero length.
- [ ] **SCORE-010** Verify 0 ≤ ratio ≤ quick_ratio ≤ real_quick_ratio ≤ 1 on ordinary hashable tokens.
- [ ] **SCORE-011** Swap inputs and verify both bounds remain symmetric.
- [ ] **SCORE-012** Compare exact binary float results for recurring fractions 2/3, 4/7 and 10/13.
- [ ] **SCORE-013** get_close_matches for appel against apple, peach, puppy, ape — expect apple then ape.
- [ ] **SCORE-014** Empty candidate pool — empty list.
- [ ] **SCORE-015** Empty query and empty candidate at cutoff one — retain empty candidate.
- [ ] **SCORE-016** Cutoff zero — include disjoint candidates up to n.
- [ ] **SCORE-017** Equal scores for ab and ac against a — prefer ac before ab.
- [ ] **SCORE-018** Duplicate top candidates — retain duplicates up to n.
- [ ] **SCORE-019** Offer a one-shot candidate generator. Consume once and preserve original returned objects.
- [ ] **SCORE-020** Query diet, candidate tide, cutoff 0.4 — exclude by candidate-first orientation.
- [ ] **SCORE-021** Pass bare string as possibilities. Rank individual characters.
- [ ] **SCORE-022** Use tied unorderable candidates. Compare TypeError behavior for n=1 and n=2.
- [ ] **SCORE-023** Default n — limit five exact candidates to three.
- [ ] **SCORE-024** Request n larger than pool. Return only eligible entries.
- [ ] **SCORE-025** n=0 with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-026** n=-1 with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-027** n=False with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-028** n=True with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-029** n=1.5 with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-030** n=None with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-031** cutoff=-0.01 with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-032** cutoff=1.01 with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-033** cutoff=NaN with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-034** cutoff=+infinity with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-035** cutoff=None with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-036** cutoff as text with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-037** invalid n and cutoff together with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-038** possibilities=None with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-039** unhashable element in query with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-040** raising iterator after one valid candidate with two eligible candidates where applicable — compare validation order, exception class, message and consumption count.
- [ ] **SCORE-041** Candidate ab against ac, cutoff one ULP below 0.5 — retain the boundary score.
- [ ] **SCORE-042** Candidate ab against ac, cutoff exactly at 0.5 — retain the boundary score.
- [ ] **SCORE-043** Candidate ab against ac, cutoff one ULP above 0.5 — reject the boundary score.

## DELTA

**Differ.compare, ndiff and intraline alignment** · P0

Consume both APIs with equivalent predicates. Require identical ordered fragments including spaces, tabs, guide lines and terminators. Restore both originals from independent copies.

- [ ] **DELTA-001** identical lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-002** only added lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-003** only removed lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-004** unrelated equal-sized replacement blocks — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-005** unrelated shorter old block — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-006** unrelated shorter new block — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-007** one inserted character at column zero — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-008** one deleted character at end — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-009** single substitution in a long identifier — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-010** several separated substitutions — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-011** mixed insertion, deletion and replacement within one line — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-012** added tab between words — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-013** removed tab after indentation — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-014** shared tabs before a highlighted span — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-015** whitespace-only change at end — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-016** empty string versus a newline — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-017** missing final newline versus LF — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-018** CRLF versus LF — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-019** blank lines between close matches — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-020** duplicate lines around a unique anchor — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-021** matching line inside a replace region after popularity filtering — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-022** two equally similar candidate lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-023** high-scoring lines in reverse order — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-024** literal source prefixes "+ ", "- ", "? " and "  " — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-025** long lines differing only beyond column 65535 — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-026** a generator supplied as old lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-027** bytes supplied as line content — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-028** custom linejunk dropping comment lines — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-029** charjunk=None versus default space/tab filtering — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-030** charjunk rejecting all characters — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-031** callback exception midway through a replacement — compare prefix sequence, payload and guide offsets or the exact exception boundary.
- [ ] **DELTA-032** Two 100-character lines with 74 shared unique characters and disjoint tails, no LF — expect plain replacement under the tagged cutoff.
- [ ] **DELTA-033** Two 100-character lines with 75 shared unique characters and disjoint tails, no LF — expect intraline guides under the tagged cutoff.
- [ ] **DELTA-034** Two 100-character lines with 76 shared unique characters and disjoint tails, no LF — expect intraline guides under the tagged cutoff.
- [ ] **DELTA-035** Within one replace block place the only similar pair at old index minus new index -11. Use unrelated filler lines. Verify plain fallback at the tagged search window.
- [ ] **DELTA-036** Within one replace block place the only similar pair at old index minus new index -10. Use unrelated filler lines. Verify pair alignment at the tagged search window.
- [ ] **DELTA-037** Within one replace block place the only similar pair at old index minus new index -9. Use unrelated filler lines. Verify pair alignment at the tagged search window.
- [ ] **DELTA-038** Within one replace block place the only similar pair at old index minus new index 9. Use unrelated filler lines. Verify pair alignment at the tagged search window.
- [ ] **DELTA-039** Within one replace block place the only similar pair at old index minus new index 10. Use unrelated filler lines. Verify pair alignment at the tagged search window.
- [ ] **DELTA-040** Within one replace block place the only similar pair at old index minus new index 11. Use unrelated filler lines. Verify plain fallback at the tagged search window.

## REST

**Restoration and junk predicates** · P0

- [ ] **REST-001** empty delta — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-002** ordinary unchanged lines — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-003** guide-only lines — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-004** unrecognized prefixes — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-005** prefix without following space — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-006** two-character prefix with empty payload — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-007** embedded NUL — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-008** mixed line endings — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-009** literal diff markers in payload — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-010** reordered valid records — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-011** unified headers passed as delta — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-012** one-shot generator — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-013** bytes records — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-014** None record — compare both selectors independently. Preserve recognized payloads verbatim and check handling of malformed records.
- [ ] **REST-015** restore selector 0 — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-016** restore selector 3 — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-017** restore selector -1 — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-018** restore selector True — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-019** restore selector False — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-020** restore selector 1.0 — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-021** restore selector "1" — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-022** restore selector None — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-023** restore selector [] — compare acceptance, first-advance exception and message against the tag.
- [ ] **REST-024** IS_LINE_JUNK with empty text — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-025** IS_LINE_JUNK with spaces and tabs — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-026** IS_LINE_JUNK with one # surrounded by whitespace — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-027** IS_LINE_JUNK with ## — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-028** IS_LINE_JUNK with a comment with words — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-029** IS_LINE_JUNK with # followed by LF — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-030** IS_LINE_JUNK with Unicode whitespace around # — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-031** IS_LINE_JUNK with embedded NUL — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-032** IS_LINE_JUNK with multiple blank lines — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-033** IS_LINE_JUNK with bytes — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-034** IS_LINE_JUNK with None — compare boolean or exception. Check custom pat handling separately.
- [ ] **REST-035** IS_CHARACTER_JUNK with space — compare default membership and custom ws containing only LF.
- [ ] **REST-036** IS_CHARACTER_JUNK with tab — compare default membership and custom ws containing only LF.
- [ ] **REST-037** IS_CHARACTER_JUNK with LF — compare default membership and custom ws containing only LF.
- [ ] **REST-038** IS_CHARACTER_JUNK with CR — compare default membership and custom ws containing only LF.
- [ ] **REST-039** IS_CHARACTER_JUNK with nonbreaking space — compare default membership and custom ws containing only LF.
- [ ] **REST-040** IS_CHARACTER_JUNK with zero-width space — compare default membership and custom ws containing only LF.
- [ ] **REST-041** IS_CHARACTER_JUNK with empty string — compare default membership and custom ws containing only LF.
- [ ] **REST-042** IS_CHARACTER_JUNK with two characters — compare default membership and custom ws containing only LF.
- [ ] **REST-043** IS_CHARACTER_JUNK with bytes — compare default membership and custom ws containing only LF.
- [ ] **REST-044** IS_CHARACTER_JUNK with None — compare default membership and custom ws containing only LF.

## WIRE

**Unified and context diff protocols** · P0

Run each case through both formatters. Compare the exact list of fragments before joining. Record any output emitted before an error.

- [ ] **WIRE-001** empty inputs — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-002** identical nonempty files — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-003** insert into empty file — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-004** delete to empty file — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-005** prepend before first line — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-006** append after last line — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-007** delete first line — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-008** delete last line — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-009** one-to-many replacement — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-010** many-to-one replacement — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-011** two separate hunks — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-012** line numbers crossing 9 to 10 — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-013** line numbers crossing 999 to 1000 — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-014** zero context — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-015** default three-line context — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-016** oversized context — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-017** negative context — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-018** empty filenames and dates — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-019** only old date — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-020** only new date — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-021** both dates with timezone offsets — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-022** filenames containing spaces and tabs — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-023** filenames containing LF — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-024** Unicode paths and dates — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-025** empty lineterm — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-026** CRLF lineterm — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-027** multi-character lineterm — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-028** mixed terminated and unterminated lines — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-029** payload containing embedded LF — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-030** literal hunk header as payload — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-031** first line bytes — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-032** later line bytes after valid text — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-033** bytes filename — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-034** bytes date — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-035** bytes lineterm — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-036** None filename — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-037** nonintegral context — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-038** sequence without indexing — verify header emission, range syntax, body prefixes and terminators or reference exception.
- [ ] **WIRE-039** Unified insertion at start with n=0 — expect @@ -0,0 +1 @@ before the new line.
- [ ] **WIRE-040** Unified single deletion to empty with n=0 — expect @@ -1 +0,0 @@.
- [ ] **WIRE-041** Unified one-line replacement — suppress both unit counts.
- [ ] **WIRE-042** Context pure insertion — suppress old body while retaining old range header.
- [ ] **WIRE-043** Context pure deletion — suppress new body while retaining new range header.
- [ ] **WIRE-044** Context replacement — require ! on both changed sides and the fifteen-asterisk separator.
- [ ] **WIRE-045** Dates — emit exactly one separating tab only when the corresponding date is nonempty.
- [ ] **WIRE-046** Missing terminal LF — preserve payload and omit any synthetic no-newline marker.

## BYTE

**Lossless diff_bytes transport** · P0

Use unified_diff and context_diff as callbacks. Compare with an independent ASCII plus surrogateescape decode → text diff → encode pipeline. Require bytes for every yield.

- [ ] **BYTE-001** all 256 octets in one record — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-002** one record per octet — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-003** isolated continuation bytes — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-004** truncated multibyte UTF-8 — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-005** UTF-8 BOM — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-006** different encodings for the same visible text — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-007** UTF-16 with embedded zeros — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-008** binary NUL-only data — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-009** non-ASCII filenames — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-010** high bytes in dates — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-011** non-ASCII line terminator — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-012** empty terminator — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-013** empty sequences — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-014** one-shot inputs — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-015** bytearray records — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-016** memoryview records — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-017** str in A — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-018** str in B — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-019** str fromfile — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-020** str tofiledate — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-021** str lineterm — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-022** None record — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-023** callback returning bytes — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-024** callback yielding an unencodable surrogate — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-025** callback raising after a valid fragment — check byte preservation, callback arguments, partial yields and failure phase as applicable.
- [ ] **BYTE-026** callback inspecting all eight positional arguments — check byte preservation, callback arguments, partial yields and failure phase as applicable.

## HTML

**HtmlDiff rendering and navigation** · P1

Compare make_table and the table embedded in make_file. Snapshot raw markup in a fresh interpreter. In a shared process remap only generated ID prefixes consistently across IDs and links.

- [ ] **HTML-001** two empty files — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-002** nonempty identical files in context mode — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-003** identical files in full mode — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-004** insert-only file — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-005** delete-only file — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-006** unequal replace block heights — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-007** isolated intraline addition — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-008** isolated intraline removal — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-009** substitution inside a word — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-010** several changes on one line — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-011** consecutive changed lines — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-012** two distant change clusters — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-013** first and last rows changed — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-014** left description only — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-015** right description only — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-016** both descriptions absent — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-017** non-ASCII descriptions — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-018** trusted HTML in descriptions — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-019** literal <script> text in source — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-020** literal &amp; in source — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-021** quotes and apostrophes — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-022** runs of spaces — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-023** tab after three columns — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-024** tabs at exact tab stops — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-025** trailing spaces — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-026** CRLF and lone CR — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-027** embedded NUL and SOH marker collisions — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-028** combining characters at wrap boundary — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-029** wide CJK text — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-030** emoji sequence split by wrapping — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-031** uneven wrapped cell heights — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-032** line numbers above 9999 — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-033** custom linejunk — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-034** custom charjunk — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-035** empty input with a description — compare cell text, escaping, span classes, row alignment and navigation anchors with the reference.
- [ ] **HTML-036** tabsize=1 — compare tab expansion before and after a changed token at columns 0, 1 and 2.
- [ ] **HTML-037** tabsize=2 — compare tab expansion before and after a changed token at columns 1, 2 and 3.
- [ ] **HTML-038** tabsize=8 — compare tab expansion before and after a changed token at columns 7, 8 and 9.
- [ ] **HTML-039** tabsize=16 — compare tab expansion before and after a changed token at columns 15, 16 and 17.
- [ ] **HTML-040** wrapcolumn=1 — use lengths 0, 1 and 2. Check continuation markers, balanced spans and no lost characters.
- [ ] **HTML-041** wrapcolumn=2 — use lengths 1, 2 and 3. Check continuation markers, balanced spans and no lost characters.
- [ ] **HTML-042** wrapcolumn=7 — use lengths 6, 7 and 8. Check continuation markers, balanced spans and no lost characters.
- [ ] **HTML-043** wrapcolumn=80 — use lengths 79, 80 and 81. Check continuation markers, balanced spans and no lost characters.
- [ ] **HTML-044** numlines=0 — compare context clipping and full-mode next-link landing rows separately.
- [ ] **HTML-045** numlines=1 — compare context clipping and full-mode next-link landing rows separately.
- [ ] **HTML-046** numlines=3 — compare context clipping and full-mode next-link landing rows separately.
- [ ] **HTML-047** numlines=5 — compare context clipping and full-mode next-link landing rows separately.
- [ ] **HTML-048** make_file charset=utf-8 with é and emoji — check declared charset, character references or LookupError.
- [ ] **HTML-049** make_file charset=us-ascii with é and emoji — check declared charset, character references or LookupError.
- [ ] **HTML-050** make_file charset=iso-8859-1 with é and emoji — check declared charset, character references or LookupError.
- [ ] **HTML-051** make_file charset=unknown-codec with é and emoji — check declared charset, character references or LookupError.
- [ ] **HTML-052** Render two tables sequentially. Require distinct generated IDs and correct intra-table navigation.
- [ ] **HTML-053** Make a full file. Check legend, stylesheet, document structure and exactly one diff table excluding the legend.
- [ ] **HTML-054** Descriptions are trusted markup. Test escaping by the calling application separately from raw API parity.
- [ ] **HTML-055** Invalid negative wrap width — isolate under a timeout. Record failure without requiring a hang or crash.
- [ ] **HTML-056** Unpaired surrogates in source — compare make_table text and make_file encoding separately.

## UNI

**Text representation and normalization** · P1

For each pair compare character offsets, ratio, guide positions, restored strings and HTML output. Use raw code points without implicit normalization or grapheme segmentation.

- [ ] **UNI-001** NFC é versus decomposed e + U+0301 — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-002** reordered combining accents — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-003** Latin a versus Cyrillic а — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-004** Greek sigma versus final sigma — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-005** ß versus ss — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-006** Turkish dotted and dotless I — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-007** Arabic with directional marks — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-008** Hebrew with embedded digits — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-009** Japanese kana width variants — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-010** Hangul syllable versus Jamo — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-011** emoji with and without variation selector — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-012** emoji skin tone modifiers — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-013** ZWJ family sequence versus individual emoji — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-014** regional indicator flag pairs — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-015** U+FFFF versus U+10000 — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-016** U+10FFFF versus U+FFFD — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-017** lone high versus low surrogate — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-018** NUL inside a word — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-019** LF versus Unicode line separator — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-020** BOM at start versus interior — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-021** zero-width space versus regular space — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-022** tab versus eight spaces — compare raw inputs and a second pair with shared ASCII prefix and suffix.
- [ ] **UNI-023** mixed Latin-1 and supplementary planes — compare raw inputs and a second pair with shared ASCII prefix and suffix.

## FUZZ

**Properties, differential fuzzing and fault isolation** · P1

Save seed, Python build, input representation, options, failing call sequence and minimized counterexample. Re-run minimized failures against the tagged baseline before promotion.

- [ ] **FUZZ-001** Generate all binary strings through length 7. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-002** Generate ternary tokens with one designated junk symbol. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-003** Generate Zipf-distributed words around popularity cutoffs. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-004** Generate random permutations of unique tokens. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-005** Generate repeated motifs with single-token phase shifts. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-006** Generate random edits sampled from insert/delete/replace/move. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-007** Generate synthetic log records with repeated timestamps. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-008** Generate source lines with indentation-only changes. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-009** Generate arbitrary byte arrays split at random offsets. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-010** Generate Unicode including surrogate code points. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-011** Generate random valid comparison windows. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-012** Generate random sequences of matcher setters and getters. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-013** Generate random context widths between 0 and 25. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-014** Generate random top-k pools with score ties. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-015** Generate HTML spanning tabs, markup and wrapping. Compare every applicable public result, including exact ordering and exception phase. Shrink while preserving the distinguishing condition.
- [ ] **FUZZ-016** Apply a one-to-one token renaming preserving equality and junk membership. Verify block coordinates, scores and opcodes are invariant.
- [ ] **FUZZ-017** Change hash seed across subprocesses. Require stable results for ordinary string inputs.
- [ ] **FUZZ-018** Compare helper outputs before and after unrelated matcher calls. Detect leaked global state.
- [ ] **FUZZ-019** Stop each public generator after the first yield and close it. Check release of retained input references.
- [ ] **FUZZ-020** Advance exhausted generators repeatedly. Require stable StopIteration.
- [ ] **FUZZ-021** Inject callback exceptions after selected successful calls. Verify traceback payload and no process termination.
- [ ] **FUZZ-022** Run independent matchers in parallel. Compare each output to its serial reference.
- [ ] **FUZZ-023** Interrupt a long comparison in a subprocess. Check clean exit or catchable interruption under the supported runtime.
- [ ] **FUZZ-024** Use native debug allocators and sanitizers under randomized inputs. Require zero invalid reads, writes or double frees.
- [ ] **FUZZ-025** Inject allocation failures at binding boundaries. Require clean failure and successful subsequent independent calls.
- [ ] **FUZZ-026** Run identical fixtures on each supported Python ABI and architecture. Record unsupported combinations separately.
- [ ] **FUZZ-027** Round-trip Python objects with finalizers through failed calls. Check no duplicate finalization or retained references.

## PERF

**Scaling, latency and resource limits** · P2

Proposed protocol. Pin CPU and build flags. Compare release builds in separate processes on the same host. Use at least 5 warmups and 30 samples per size, 100 for p95. Report median, p95, CPU time, peak RSS above idle, allocations, bytes yielded and baseline/candidate median ratio. Verify output first. Double N across ≥4 sizes. Report log₂(T(2N)/T(N)) and RSS growth. Separate setup, first result, full consumption and cached calls. Cap each isolated run at 30 s and 1 GiB initially. Record censored samples. Investigate reproducible median regressions above 15% over three runs against the last accepted build. These are proposed review thresholds, not measured results.

- [ ] **PERF-001** Build B from N unique integers — measure index construction and per-key overhead, expected near-linear under ordinary hashing.
- [ ] **PERF-002** Build B from one repeated token — measure temporary index peak before popularity pruning.
- [ ] **PERF-003** Compare identical unique tokens — measure single full block and near-linear scan.
- [ ] **PERF-004** Compare disjoint unique alphabets — measure negative lookup cost and zero common blocks.
- [ ] **PERF-005** Compare constant tokens with autojunk off — measure dense candidate pairs and quadratic growth risk, start N=128.
- [ ] **PERF-006** Compare the same constant tokens with autojunk on — measure pruning benefit and prefix extension cost.
- [ ] **PERF-007** Compare alternating AB and BA with pruning disabled — measure dense matches and tie resolution.
- [ ] **PERF-008** Sweep N=198 through 202 — measure discontinuity when default pruning activates.
- [ ] **PERF-009** Fix A at 64 and double B — measure index cost versus bounded search cost.
- [ ] **PERF-010** Fix B at 64 and double A — measure scan cost with a reused index.
- [ ] **PERF-011** Reverse N unique tokens — measure tie-heavy single-token matches.
- [ ] **PERF-012** Interleave sparse edits every 100 lines — measure block count and repeated subrange traversal.
- [ ] **PERF-013** Use constant-hash distinct tokens — measure equality call count and collision degradation.
- [ ] **PERF-014** Use a counting isjunk predicate — measure callback count versus distinct B keys.
- [ ] **PERF-015** Call real_quick_ratio on prebuilt list inputs — measure constant-time length bound independent of content.
- [ ] **PERF-016** Call quick_ratio twice with new A — measure first B histogram build versus warm lookup.
- [ ] **PERF-017** Call ratio twice on identical data — measure block cache benefit.
- [ ] **PERF-018** Call ratio twice on fragmented data — measure warm cost versus number of cached blocks.
- [ ] **PERF-019** Repeat get_opcodes on unchanged state — measure cached retrieval versus copying into Python.
- [ ] **PERF-020** Classify N candidates with n=3 — measure ranking throughput and retained matches.
- [ ] **PERF-021** Vary n from 1 to candidate count — measure selection overhead and memory.
- [ ] **PERF-022** Vary cutoff from 0 to 1 — measure upper-bound rejection rate and exact comparisons.
- [ ] **PERF-023** Compare N near-duplicate lines in Differ — measure line pairing cost at fixed width.
- [ ] **PERF-024** Double line width at fixed line count — measure intraline cost independent of line count.
- [ ] **PERF-025** Repeat the historical recursion-limit fixture — measure stack depth and completion without RecursionError.
- [ ] **PERF-026** Scan whitespace plus a final non-junk character — measure IS_LINE_JUNK rejection time and growth.
- [ ] **PERF-027** Restore N streamed lines — measure throughput and bounded live memory when discarding yields.
- [ ] **PERF-028** Generate unified output for one edit in N lines — measure first-yield latency versus total computation.
- [ ] **PERF-029** Generate context output for N replacements — measure output-adjusted time and bytes per line.
- [ ] **PERF-030** Convert N arbitrary byte records — measure surrogateescape conversion overhead.
- [ ] **PERF-031** Render HTML with N isolated changes — measure navigation construction and time per output byte.
- [ ] **PERF-032** Render one long wrapped highlighted line — measure allocation growth and recursion depth.
- [ ] **PERF-033** Render HTML full versus context mode — measure peak RSS relative to returned markup.
- [ ] **PERF-034** Run 10,000 matcher create/drop cycles — measure retained live allocations after collection versus allocator high-water mark.
- [ ] **PERF-035** Alternate tiny and large B 1,000 times — measure obsolete index retention and RSS plateau.
- [ ] **PERF-036** Run 1, 2, 4 and 8 independent workers — measure aggregate throughput and tail latency per worker.
- [ ] **PERF-037** Compare one-character strings through Python bindings — measure fixed call overhead versus native core.
- [ ] **PERF-038** Import in fresh Python processes — measure cold startup latency and incremental RSS.

## GOLD

**Exact matcher vectors** · P0

Local CPython 3.12.16 snapshots. Reconfirm on v3.14.0 before freezing these as release gates. Default matcher, strings as code points. Each row gives longest match, all blocks including sentinel, opcodes [tag,a0,a1,b0,b1] with e=equal, r=replace, i=insert, d=delete, then [ratio, quick_ratio, real_quick_ratio].

- [ ] **GOLD-001** `["",""]` → longest `[0,0,0]`, blocks `[[0,0,0]]`, edits `[]`, scores `[1,1,1]`.
- [ ] **GOLD-002** `["a",""]` → longest `[0,0,0]`, blocks `[[1,0,0]]`, edits `[["d",0,1,0,0]]`, scores `[0,0,0]`.
- [ ] **GOLD-003** `["","a"]` → longest `[0,0,0]`, blocks `[[0,1,0]]`, edits `[["i",0,0,0,1]]`, scores `[0,0,0]`.
- [ ] **GOLD-004** `["a","a"]` → longest `[0,0,1]`, blocks `[[0,0,1],[1,1,0]]`, edits `[["e",0,1,0,1]]`, scores `[1,1,1]`.
- [ ] **GOLD-005** `["a","b"]` → longest `[0,0,0]`, blocks `[[1,1,0]]`, edits `[["r",0,1,0,1]]`, scores `[0,0,1]`.
- [ ] **GOLD-006** `["abc","abc"]` → longest `[0,0,3]`, blocks `[[0,0,3],[3,3,0]]`, edits `[["e",0,3,0,3]]`, scores `[1,1,1]`.
- [ ] **GOLD-007** `["abc","xyz"]` → longest `[0,0,0]`, blocks `[[3,3,0]]`, edits `[["r",0,3,0,3]]`, scores `[0,0,1]`.
- [ ] **GOLD-008** `["ab","ba"]` → longest `[0,1,1]`, blocks `[[0,1,1],[2,2,0]]`, edits `[["i",0,0,0,1],["e",0,1,1,2],["d",1,2,2,2]]`, scores `[0.5,1,1]`.
- [ ] **GOLD-009** `["tide","diet"]` → longest `[0,3,1]`, blocks `[[0,3,1],[4,4,0]]`, edits `[["i",0,0,0,3],["e",0,1,3,4],["d",1,4,4,4]]`, scores `[0.25,1,1]`.
- [ ] **GOLD-010** `["diet","tide"]` → longest `[0,2,1]`, blocks `[[0,2,1],[2,3,1],[4,4,0]]`, edits `[["i",0,0,0,2],["e",0,1,2,3],["d",1,2,3,3],["e",2,3,3,4],["d",3,4,4,4]]`, scores `[0.5,1,1]`.
- [ ] **GOLD-011** `["abXYcd","cdZZab"]` → longest `[0,4,2]`, blocks `[[0,4,2],[6,6,0]]`, edits `[["i",0,0,0,4],["e",0,2,4,6],["d",2,6,6,6]]`, scores `[0.3333333333333333,0.6666666666666666,1]`.
- [ ] **GOLD-012** `["ab","abXab"]` → longest `[0,0,2]`, blocks `[[0,0,2],[2,5,0]]`, edits `[["e",0,2,0,2],["i",2,2,2,5]]`, scores `[0.5714285714285714,0.5714285714285714,0.5714285714285714]`.
- [ ] **GOLD-013** `["acab","abacab"]` → longest `[0,2,4]`, blocks `[[0,2,4],[4,6,0]]`, edits `[["i",0,0,0,2],["e",0,4,2,6]]`, scores `[0.8,0.8,0.8]`.
- [ ] **GOLD-014** `["abXcd","abcd"]` → longest `[0,0,2]`, blocks `[[0,0,2],[3,2,2],[5,4,0]]`, edits `[["e",0,2,0,2],["d",2,3,2,2],["e",3,5,2,4]]`, scores `[0.8888888888888888,0.8888888888888888,0.8888888888888888]`.
- [ ] **GOLD-015** `["abcd","abXcd"]` → longest `[0,0,2]`, blocks `[[0,0,2],[2,3,2],[4,5,0]]`, edits `[["e",0,2,0,2],["i",2,2,2,3],["e",2,4,3,5]]`, scores `[0.8888888888888888,0.8888888888888888,0.8888888888888888]`.
- [ ] **GOLD-016** `["aaa","ab"]` → longest `[0,0,1]`, blocks `[[0,0,1],[3,2,0]]`, edits `[["e",0,1,0,1],["r",1,3,1,2]]`, scores `[0.4,0.4,0.8]`.
- [ ] **GOLD-017** `["abba","baab"]` → longest `[0,2,2]`, blocks `[[0,2,2],[4,4,0]]`, edits `[["i",0,0,0,2],["e",0,2,2,4],["d",2,4,4,4]]`, scores `[0.5,1,1]`.
- [ ] **GOLD-018** `["banana","ananas"]` → longest `[1,0,5]`, blocks `[[1,0,5],[6,6,0]]`, edits `[["d",0,1,0,0],["e",1,6,0,5],["i",6,6,5,6]]`, scores `[0.8333333333333334,0.8333333333333334,1]`.
- [ ] **GOLD-019** `["kitten","sitting"]` → longest `[1,1,3]`, blocks `[[1,1,3],[5,5,1],[6,7,0]]`, edits `[["r",0,1,0,1],["e",1,4,1,4],["r",4,5,4,5],["e",5,6,5,6],["i",6,6,6,7]]`, scores `[0.6153846153846154,0.6153846153846154,0.9230769230769231]`.
- [ ] **GOLD-020** `["Saturday","Sunday"]` → longest `[5,3,3]`, blocks `[[0,0,1],[3,1,1],[5,3,3],[8,6,0]]`, edits `[["e",0,1,0,1],["d",1,3,1,1],["e",3,4,1,2],["r",4,5,2,3],["e",5,8,3,6]]`, scores `[0.7142857142857143,0.7142857142857143,0.8571428571428571]`.
- [ ] **GOLD-021** `["abc","Xabc"]` → longest `[0,1,3]`, blocks `[[0,1,3],[3,4,0]]`, edits `[["i",0,0,0,1],["e",0,3,1,4]]`, scores `[0.8571428571428571,0.8571428571428571,0.8571428571428571]`.
- [ ] **GOLD-022** `["abc","abcX"]` → longest `[0,0,3]`, blocks `[[0,0,3],[3,4,0]]`, edits `[["e",0,3,0,3],["i",3,3,3,4]]`, scores `[0.8571428571428571,0.8571428571428571,0.8571428571428571]`.
- [ ] **GOLD-023** `["abc","XabcY"]` → longest `[0,1,3]`, blocks `[[0,1,3],[3,5,0]]`, edits `[["i",0,0,0,1],["e",0,3,1,4],["i",3,3,4,5]]`, scores `[0.75,0.75,0.75]`.
- [ ] **GOLD-024** `["XabcY","abc"]` → longest `[1,0,3]`, blocks `[[1,0,3],[5,3,0]]`, edits `[["d",0,1,0,0],["e",1,4,0,3],["d",4,5,3,3]]`, scores `[0.75,0.75,0.75]`.
- [ ] **GOLD-025** `["abc","axc"]` → longest `[0,0,1]`, blocks `[[0,0,1],[2,2,1],[3,3,0]]`, edits `[["e",0,1,0,1],["r",1,2,1,2],["e",2,3,2,3]]`, scores `[0.6666666666666666,0.6666666666666666,1]`.
- [ ] **GOLD-026** `["abc","axyzc"]` → longest `[0,0,1]`, blocks `[[0,0,1],[2,4,1],[3,5,0]]`, edits `[["e",0,1,0,1],["r",1,2,1,4],["e",2,3,4,5]]`, scores `[0.5,0.5,0.75]`.
- [ ] **GOLD-027** `["axyzc","abc"]` → longest `[0,0,1]`, blocks `[[0,0,1],[4,2,1],[5,3,0]]`, edits `[["e",0,1,0,1],["r",1,4,1,2],["e",4,5,2,3]]`, scores `[0.5,0.5,0.75]`.
- [ ] **GOLD-028** `["abc","ABC"]` → longest `[0,0,0]`, blocks `[[3,3,0]]`, edits `[["r",0,3,0,3]]`, scores `[0,0,1]`.
- [ ] **GOLD-029** `["aaaa","aaa"]` → longest `[0,0,3]`, blocks `[[0,0,3],[4,3,0]]`, edits `[["e",0,3,0,3],["d",3,4,3,3]]`, scores `[0.8571428571428571,0.8571428571428571,0.8571428571428571]`.
- [ ] **GOLD-030** `["ababab","bababa"]` → longest `[0,1,5]`, blocks `[[0,1,5],[6,6,0]]`, edits `[["i",0,0,0,1],["e",0,5,1,6],["d",5,6,6,6]]`, scores `[0.8333333333333334,1,1]`.
- [ ] **GOLD-031** `["abcabc","cabcab"]` → longest `[0,1,5]`, blocks `[[0,1,5],[6,6,0]]`, edits `[["i",0,0,0,1],["e",0,5,1,6],["d",5,6,6,6]]`, scores `[0.8333333333333334,1,1]`.
- [ ] **GOLD-032** `["a b","ab"]` → longest `[0,0,1]`, blocks `[[0,0,1],[2,1,1],[3,2,0]]`, edits `[["e",0,1,0,1],["d",1,2,1,1],["e",2,3,1,2]]`, scores `[0.8,0.8,0.8]`.
- [ ] **GOLD-033** `["a b","a  b"]` → longest `[0,0,2]`, blocks `[[0,0,2],[2,3,1],[3,4,0]]`, edits `[["e",0,2,0,2],["i",2,2,2,3],["e",2,3,3,4]]`, scores `[0.8571428571428571,0.8571428571428571,0.8571428571428571]`.
- [ ] **GOLD-034** `["ab cd","cd ab"]` → longest `[0,3,2]`, blocks `[[0,3,2],[5,5,0]]`, edits `[["i",0,0,0,3],["e",0,2,3,5],["d",2,5,5,5]]`, scores `[0.4,1,1]`.
- [ ] **GOLD-035** `["é","é"]` → longest `[0,0,0]`, blocks `[[1,2,0]]`, edits `[["r",0,1,0,2]]`, scores `[0,0,0.6666666666666666]`.
- [ ] **GOLD-036** `["a😀b","a😃b"]` → longest `[0,0,1]`, blocks `[[0,0,1],[2,2,1],[3,3,0]]`, edits `[["e",0,1,0,1],["r",1,2,1,2],["e",2,3,2,3]]`, scores `[0.6666666666666666,0.6666666666666666,1]`.
- [ ] **GOLD-037** `["x\ty","x y"]` → longest `[0,0,1]`, blocks `[[0,0,1],[2,2,1],[3,3,0]]`, edits `[["e",0,1,0,1],["r",1,2,1,2],["e",2,3,2,3]]`, scores `[0.6666666666666666,0.6666666666666666,1]`.
- [ ] **GOLD-038** `["123456","124356"]` → longest `[0,0,2]`, blocks `[[0,0,2],[2,3,1],[4,4,2],[6,6,0]]`, edits `[["e",0,2,0,2],["i",2,2,2,3],["e",2,3,3,4],["d",3,4,4,4],["e",4,6,4,6]]`, scores `[0.8333333333333334,1,1]`.
- [ ] **GOLD-039** `["mississippi","missisippi"]` → longest `[0,0,6]`, blocks `[[0,0,6],[7,6,4],[11,10,0]]`, edits `[["e",0,6,0,6],["d",6,7,6,6],["e",7,11,6,10]]`, scores `[0.9523809523809523,0.9523809523809523,0.9523809523809523]`.
- [ ] **GOLD-040** `["private Thread","currentThread"]` → longest `[8,7,6]`, blocks `[[1,2,1],[5,6,1],[8,7,6],[14,13,0]]`, edits `[["r",0,1,0,2],["e",1,2,2,3],["r",2,5,3,6],["e",5,6,6,7],["d",6,8,7,7],["e",8,14,7,13]]`, scores `[0.5925925925925926,0.6666666666666666,0.9629629629629629]`.

## FRAG

**Exact patch fragment vectors** · P0

Local CPython 3.12.16 snapshots pending v3.14.0 confirmation. In old/new each letter denotes one line ending in LF. An empty side denotes zero lines. Filenames A and B, no dates, default terminator. Expected lists use JSON escaping.

- [ ] **FRAG-001** `unified_diff` on `/`, n=0 → `[]`.
- [ ] **FRAG-002** `context_diff` on `/`, n=0 → `[]`.
- [ ] **FRAG-003** `unified_diff` on `a/a`, n=0 → `[]`.
- [ ] **FRAG-004** `context_diff` on `a/a`, n=0 → `[]`.
- [ ] **FRAG-005** `unified_diff` on `/a`, n=0 → `["--- A\n","+++ B\n","@@ -0,0 +1 @@\n","+a\n"]`.
- [ ] **FRAG-006** `context_diff` on `/a`, n=0 → `["*** A\n","--- B\n","***************\n","*** 0 ****\n","--- 1 ----\n","+ a\n"]`.
- [ ] **FRAG-007** `unified_diff` on `a/`, n=0 → `["--- A\n","+++ B\n","@@ -1 +0,0 @@\n","-a\n"]`.
- [ ] **FRAG-008** `context_diff` on `a/`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","- a\n","--- 0 ----\n"]`.
- [ ] **FRAG-009** `unified_diff` on `a/b`, n=0 → `["--- A\n","+++ B\n","@@ -1 +1 @@\n","-a\n","+b\n"]`.
- [ ] **FRAG-010** `context_diff` on `a/b`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","! a\n","--- 1 ----\n","! b\n"]`.
- [ ] **FRAG-011** `unified_diff` on `a/ba`, n=0 → `["--- A\n","+++ B\n","@@ -0,0 +1 @@\n","+b\n"]`.
- [ ] **FRAG-012** `context_diff` on `a/ba`, n=0 → `["*** A\n","--- B\n","***************\n","*** 0 ****\n","--- 1 ----\n","+ b\n"]`.
- [ ] **FRAG-013** `unified_diff` on `a/ba`, n=1 → `["--- A\n","+++ B\n","@@ -1 +1,2 @@\n","+b\n"," a\n"]`.
- [ ] **FRAG-014** `context_diff` on `a/ba`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","--- 1,2 ----\n","+ b\n","  a\n"]`.
- [ ] **FRAG-015** `unified_diff` on `a/ab`, n=0 → `["--- A\n","+++ B\n","@@ -1,0 +2 @@\n","+b\n"]`.
- [ ] **FRAG-016** `context_diff` on `a/ab`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","--- 2 ----\n","+ b\n"]`.
- [ ] **FRAG-017** `unified_diff` on `a/ab`, n=1 → `["--- A\n","+++ B\n","@@ -1 +1,2 @@\n"," a\n","+b\n"]`.
- [ ] **FRAG-018** `context_diff` on `a/ab`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","--- 1,2 ----\n","  a\n","+ b\n"]`.
- [ ] **FRAG-019** `unified_diff` on `ab/a`, n=0 → `["--- A\n","+++ B\n","@@ -2 +1,0 @@\n","-b\n"]`.
- [ ] **FRAG-020** `context_diff` on `ab/a`, n=0 → `["*** A\n","--- B\n","***************\n","*** 2 ****\n","- b\n","--- 1 ----\n"]`.
- [ ] **FRAG-021** `unified_diff` on `ab/a`, n=1 → `["--- A\n","+++ B\n","@@ -1,2 +1 @@\n"," a\n","-b\n"]`.
- [ ] **FRAG-022** `context_diff` on `ab/a`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,2 ****\n","  a\n","- b\n","--- 1 ----\n"]`.
- [ ] **FRAG-023** `unified_diff` on `ab/b`, n=0 → `["--- A\n","+++ B\n","@@ -1 +0,0 @@\n","-a\n"]`.
- [ ] **FRAG-024** `context_diff` on `ab/b`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","- a\n","--- 0 ----\n"]`.
- [ ] **FRAG-025** `unified_diff` on `ab/b`, n=1 → `["--- A\n","+++ B\n","@@ -1,2 +1 @@\n","-a\n"," b\n"]`.
- [ ] **FRAG-026** `context_diff` on `ab/b`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,2 ****\n","- a\n","  b\n","--- 1 ----\n"]`.
- [ ] **FRAG-027** `unified_diff` on `abc/axc`, n=0 → `["--- A\n","+++ B\n","@@ -2 +2 @@\n","-b\n","+x\n"]`.
- [ ] **FRAG-028** `context_diff` on `abc/axc`, n=0 → `["*** A\n","--- B\n","***************\n","*** 2 ****\n","! b\n","--- 2 ----\n","! x\n"]`.
- [ ] **FRAG-029** `unified_diff` on `abc/axc`, n=1 → `["--- A\n","+++ B\n","@@ -1,3 +1,3 @@\n"," a\n","-b\n","+x\n"," c\n"]`.
- [ ] **FRAG-030** `context_diff` on `abc/axc`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,3 ****\n","  a\n","! b\n","  c\n","--- 1,3 ----\n","  a\n","! x\n","  c\n"]`.
- [ ] **FRAG-031** `unified_diff` on `abc/axyzc`, n=0 → `["--- A\n","+++ B\n","@@ -2 +2,3 @@\n","-b\n","+x\n","+y\n","+z\n"]`.
- [ ] **FRAG-032** `context_diff` on `abc/axyzc`, n=0 → `["*** A\n","--- B\n","***************\n","*** 2 ****\n","! b\n","--- 2,4 ----\n","! x\n","! y\n","! z\n"]`.
- [ ] **FRAG-033** `unified_diff` on `abc/axyzc`, n=1 → `["--- A\n","+++ B\n","@@ -1,3 +1,5 @@\n"," a\n","-b\n","+x\n","+y\n","+z\n"," c\n"]`.
- [ ] **FRAG-034** `context_diff` on `abc/axyzc`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,3 ****\n","  a\n","! b\n","  c\n","--- 1,5 ----\n","  a\n","! x\n","! y\n","! z\n","  c\n"]`.
- [ ] **FRAG-035** `unified_diff` on `axyzc/abc`, n=0 → `["--- A\n","+++ B\n","@@ -2,3 +2 @@\n","-x\n","-y\n","-z\n","+b\n"]`.
- [ ] **FRAG-036** `context_diff` on `axyzc/abc`, n=0 → `["*** A\n","--- B\n","***************\n","*** 2,4 ****\n","! x\n","! y\n","! z\n","--- 2 ----\n","! b\n"]`.
- [ ] **FRAG-037** `unified_diff` on `axyzc/abc`, n=1 → `["--- A\n","+++ B\n","@@ -1,5 +1,3 @@\n"," a\n","-x\n","-y\n","-z\n","+b\n"," c\n"]`.
- [ ] **FRAG-038** `context_diff` on `axyzc/abc`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,5 ****\n","  a\n","! x\n","! y\n","! z\n","  c\n","--- 1,3 ----\n","  a\n","! b\n","  c\n"]`.
- [ ] **FRAG-039** `unified_diff` on `abcd/xbcy`, n=0 → `["--- A\n","+++ B\n","@@ -1 +1 @@\n","-a\n","+x\n","@@ -4 +4 @@\n","-d\n","+y\n"]`.
- [ ] **FRAG-040** `context_diff` on `abcd/xbcy`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","! a\n","--- 1 ----\n","! x\n","***************\n","*** 4 ****\n","! d\n","--- 4 ----\n","! y\n"]`.
- [ ] **FRAG-041** `unified_diff` on `abcd/xbcy`, n=1 → `["--- A\n","+++ B\n","@@ -1,4 +1,4 @@\n","-a\n","+x\n"," b\n"," c\n","-d\n","+y\n"]`.
- [ ] **FRAG-042** `context_diff` on `abcd/xbcy`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,4 ****\n","! a\n","  b\n","  c\n","! d\n","--- 1,4 ----\n","! x\n","  b\n","  c\n","! y\n"]`.
- [ ] **FRAG-043** `unified_diff` on `abcdefg/xbcdxfy`, n=0 → `["--- A\n","+++ B\n","@@ -1 +1 @@\n","-a\n","+x\n","@@ -5 +5 @@\n","-e\n","+x\n","@@ -7 +7 @@\n","-g\n","+y\n"]`.
- [ ] **FRAG-044** `context_diff` on `abcdefg/xbcdxfy`, n=0 → `["*** A\n","--- B\n","***************\n","*** 1 ****\n","! a\n","--- 1 ----\n","! x\n","***************\n","*** 5 ****\n","! e\n","--- 5 ----\n","! x\n","***************\n","*** 7 ****\n","! g\n","--- 7 ----\n","! y\n"]`.
- [ ] **FRAG-045** `unified_diff` on `abcdefg/xbcdxfy`, n=1 → `["--- A\n","+++ B\n","@@ -1,2 +1,2 @@\n","-a\n","+x\n"," b\n","@@ -4,4 +4,4 @@\n"," d\n","-e\n","+x\n"," f\n","-g\n","+y\n"]`.
- [ ] **FRAG-046** `context_diff` on `abcdefg/xbcdxfy`, n=1 → `["*** A\n","--- B\n","***************\n","*** 1,2 ****\n","! a\n","  b\n","--- 1,2 ----\n","! x\n","  b\n","***************\n","*** 4,7 ****\n","  d\n","! e\n","  f\n","! g\n","--- 4,7 ----\n","  d\n","! x\n","  f\n","! y\n"]`.

## Upstream test index

38 existing test methods in the pinned source. These links are excluded from the scenario count. Also collect module doctests and the HTML fixture when running upstream tests.

- [TestWithAscii.test_one_insert](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L9)
- [TestWithAscii.test_one_delete](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L24)
- [TestWithAscii.test_opcode_caching](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L32)
- [TestWithAscii.test_bjunk](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L42)
- [TestAutojunk.test_one_insert_homogenous_sequence](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L58)
- [TestSFbugs.test_ratio_for_null_seqn](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L75)
- [TestSFbugs.test_comparing_empty_lists](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L82)
- [TestSFbugs.test_matching_blocks_cache](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L89)
- [TestSFbugs.test_added_tab_hint](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L98)
- [TestSFbugs.test_hint_indented_properly_with_tabs](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L106)
- [TestSFbugs.test_mdiff_catch_stop_iteration](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L112)
- [TestSFpatches.test_html_diff](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L200)
- [TestSFpatches.test_recursion_limit](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L257)
- [TestSFpatches.test_make_file_default_charset](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L264)
- [TestSFpatches.test_make_file_iso88591_charset](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L270)
- [TestSFpatches.test_make_file_usascii_charset_with_nonascii_input](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L277)
- [TestDiffer.test_close_matches_aligned](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L286)
- [TestDiffer.test_one_insert](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L306)
- [TestDiffer.test_one_delete](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L310)
- [TestOutputFormat.test_tab_delimiter](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L316)
- [TestOutputFormat.test_no_trailing_tab_on_empty_filedate](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L328)
- [TestOutputFormat.test_range_format_unified](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L336)
- [TestOutputFormat.test_range_format_context](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L353)
- [TestBytes.test_byte_content](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L388)
- [TestBytes.test_byte_filenames](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L416)
- [TestInputTypes.test_input_type_checks](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L476)
- [TestInputTypes.test_mixed_types_content](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L491)
- [TestInputTypes.test_mixed_types_filenames](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L511)
- [TestInputTypes.test_mixed_types_dates](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L523)
- [TestJunkAPIs.test_is_line_junk_true](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L541)
- [TestJunkAPIs.test_is_line_junk_false](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L545)
- [TestJunkAPIs.test_is_line_junk_REDOS](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L549)
- [TestJunkAPIs.test_is_character_junk_true](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L553)
- [TestJunkAPIs.test_is_character_junk_false](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L557)
- [TestFindLongest.test_default_args](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L566)
- [TestFindLongest.test_longest_match_with_popular_chars](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L594)
- [TestCloseMatches.test_invalid_inputs](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L610)
- [TestRestore.test_invalid_input](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py#L620)

