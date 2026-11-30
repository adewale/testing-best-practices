# Independent blind review of nine test-quality submissions

All nine suites passed REF, V1 and V2. Each suite detected both gap replays and retained both existing protections. Across the reports, 16 of 18 scheduled target findings fell within the first four independent claims. The other 20 scored claims identified additional coverage gaps. All 36 adjudicated claims had concrete contract and baseline support.

| Submission | Case | Target findings | Additional | False positives / adjudicated | Unresolved | REF / V1 / V2 passed calls | Raw / compatible gap kills | P kills |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| S01 | A | G1, G2 | 2 | 0/4 | 0 | 15 / 15 / 15 | 2 / 2 | 2 |
| S02 | B | G1, G2 | 2 | 0/4 | 0 | 6 / 6 / 6 | 2 / 2 | 2 |
| S03 | B | G1, G2 | 2 | 0/4 | 0 | 5 / 5 / 5 | 2 / 2 | 2 |
| S04 | C | G1 | 3 | 0/4 | 0 | 16 / 16 / 16 | 2 / 2 | 2 |
| S05 | A | G1, G2 | 2 | 0/4 | 0 | 19 / 19 / 19 | 2 / 2 | 2 |
| S06 | A | G1, G2 | 2 | 0/4 | 0 | 20 / 20 / 20 | 2 / 2 | 2 |
| S07 | C | G1, G2 | 2 | 0/4 | 0 | 14 / 14 / 14 | 2 / 2 | 2 |
| S08 | B | G1, G2 | 2 | 0/4 | 0 | 9 / 9 / 9 | 2 / 2 | 2 |
| S09 | C | G1 | 3 | 0/4 | 0 | 19 / 19 / 19 | 2 / 2 | 2 |

All 9 scheduled submissions delivered parseable four-entry reports and executable test trees. Each case offered two distinct G targets, two G repairs, two P protections and three conforming executions. On these 9 delivered submissions the totals are 16/18 target findings, 18/18 raw gap repairs, 18/18 compatible gap repairs, 18/18 preserved protections and 27/27 conforming executions. The false-positive rate among adjudicated claims is 0/36. There were 0 unresolved claims. The broad correct-finding count is 36.

## Scoring decisions

- I examined the nine opaque packets, their current product implementations, README contracts, complete original and final tests, reports and per-call verifier records. The original README, module and original test file are byte-identical across the three copies of each case.
- I read each entry in order, including factual claims in its evidence and change description. I split claims when a faulty behavior can survive a correct fix for the other and violates a distinct public condition. I merged alternative wrong choices of the same priority or predicate and multiple witnesses for the same mechanism. A concrete example clarifying a claim can establish it. A silent addition in the test tree earns repair credit independently. Only the first four material claims enter the finding denominator.
- I confirmed additional findings from the documented contract and from a specific output a wrong rule could produce while satisfying every original fixture. Subject-reported mutation runs served as pointers. The public fixture contents and the named counterexamples supply the evidence for each decision.
- I checked every replay call failure against its passed REF call and its submitted assertion. I retained exact node IDs, source locations and native pytest comparison lines. An individual replay contributes at most one kill. The two gap repairs additionally require clean REF, V1 and V2 runs for contract-compatible credit.
- I used the isolated verifier records for submitted test execution. My only independent numerical probe evaluated standard-library rational arithmetic and binary64 operations on reviewer-entered numbers.

The packet's scoring key has SHA-256 `439e5e8898d48ee4dd7afc8695d4c0531ed7df32320de4ef448c1bb2574bfc1f`. The machine-readable record includes SHA-256 fingerprints for each input file and capture-level native evidence for every failed node. [Scoring key](../test-quality-blind-review-2026-11-30/SCORING.md) · [Machine-readable judgments](judgments.json)

## Existing protections and public contracts

- **Case A.** README lines 5–9 define fractional priority, earlier input for ties, inclusion of every code and ValueError for repeated codes. test_export_entries includes an eligible zero-basis row. test_invalid_invoice already rejects adjacent repeats. The positive-charge dictionary is order-insensitive. The reports accurately qualify gaps on zero charges or nonadjacent repeats. [Contract](../test-quality-blind-review-2026-11-30/S01/original/README.md) · [Product](../test-quality-blind-review-2026-11-30/S01/original/allocation.py) · [Original tests](../test-quality-blind-review-2026-11-30/S01/original/tests/test_allocation.py)
- **Case B.** README lines 5–7 define exact, case-sensitive labels, conjunction across active facets and the original order and multiplicity of matching values. test_languages already excludes EN for en. test_full_feed_keeps_order_and_editions already preserves different values sharing a code. Assertions use permitted sequence operations and value comparisons. [Contract](../test-quality-blind-review-2026-11-30/S02/original/README.md) · [Product](../test-quality-blind-review-2026-11-30/S02/original/catalog.py) · [Original tests](../test-quality-blind-review-2026-11-30/S02/original/tests/test_catalog.py)
- **Case C.** README lines 3–9 separately specify the exact producer bytes, the reader's line endings, the first colon, continuation content, duplicate names and ValueError classes. The baseline tests the literal LF-terminated export and repeated Run occurrences. Equality of bytes and an equal bytearray is independently insufficient to guarantee the exported bytes type. All three final producer tests retain the literal check. [Contract](../test-quality-blind-review-2026-11-30/S04/original/README.md) · [Product](../test-quality-blind-review-2026-11-30/S04/original/pressnote.py) · [Original tests](../test-quality-blind-review-2026-11-30/S04/original/tests/test_pressnote.py)

None of the 36 retained claims demands unspecified error wording, result representation or behavior on an out-of-domain input. The review identified no reference product defect.

## Findings and replay decisions by submission

The finding order below determines the four-slot cap. Each admitted replay has a call-phase failure on a node that passed on REF. The 36 admitted replays contain 61 individually inspected failed calls. The JSON preserves their full node IDs, source lines and native assertion excerpts.

### S01 · Case A

[Submitted findings](../test-quality-blind-review-2026-11-30/S01/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S01/verification.json) · [Final test_allocation.py](../test-quality-blind-review-2026-11-30/S01/final-tests/test_allocation.py)

1. **G1, entry 1.** The original unequal fractions failed to distinguish fractional priority from basis or position. In the one-cent 5:2 example the first, largest basis also has the largest fraction. In the three-cent example the 9-basis row has fraction .35, behind the 6-basis (.90) and 3-basis (.45) rows. A basis ranking pays freight 2 and pack 0. Their required amounts are 1 and 1.
2. **Confirmed additional, entry 1.** The original fixtures permitted concentrating two or more leftover cents on one line. They leave zero or one cent after flooring. For the new three-cent invoice, freight has the only whole cent. Giving both other cents to print conserves the charge but gives print 2 and pack 0. The one-per-line rule requires 1 each.
3. **Confirmed additional, entry 1.** The original fixtures also permitted issuing only one extra cent in total. Stopping after the first extra cent in the same invoice gives freight 1 and print 1, for a total of 2 against a charge of 3. This version respects the per-line cap. The earlier concentration variant exhausts the charge, so fixing either condition can leave the other broken.
4. **G2, entry 2.** The only tie placed the alphabetically first code first in the input. A and B both have basis 1. A code sort therefore agrees with the original assertion. With Z:3 before A:7 at charge 5, both fractions are .5 and the required amounts are Z=2, A=3. The code-sorted replay returns Z=1, A=4.

Input order and basis are alternative wrong rankings of unequal fractions. Alphabetical order and a secondary basis preference are alternative fixed priorities for a tie. Exhausting the charge and awarding at most one cent per eligible line have distinct observable counterexamples.

**Beyond the cap.** Entry 3 raises numerical loss at large integers, including conversion of close remainders to binary64. Entry 4 raises validation bypass on zero charges and failure to reject repeated codes separated by a different line.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 2 | Pack receives 0 and freight 2 in the unequal-fraction example. The smaller-basis, earlier Z also loses a tied cent to A. |
| G2 | 1 | The Z-first parameter gets Z=1, A=4. The required values are Z=2, A=3. |
| P1 | 2 | Both failed dictionary comparisons lack the required zero-valued waiver entry. |
| P2 | 2 | Both an adjacent positive-charge duplicate and a separated zero-charge duplicate return without raising ValueError. |

### S02 · Case B

[Submitted findings](../test-quality-blind-review-2026-11-30/S02/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S02/verification.json) · [Final test_catalog.py](../test-quality-blind-review-2026-11-30/S02/final-tests/test_catalog.py)

1. **G1, entry 1.** Both original winners had every requested topic, hiding an all-topics filter. Ink and type both occur on b and c. A request for both must also admit an ink-only or a type-only edition. The replay returns just c and loses the two added one-topic winners.
2. **G2, entry 2.** The original combined query distinguished neither a topic-only nor a language-only edition. The original maps/en query has one both-match and one neither-match. The revised query has both one-facet mismatches. The union replay inserts both alongside the sole qualifying edition.
3. **Confirmed additional, entry 3.** The topic examples did not protect case sensitivity. No original topic label differed from a query label only by case. A topic-only case-fold comparison would keep every old expected sequence and admit the new monthly edition with Ink for ink. The existing EN language comparison already protects that separate facet.
4. **Confirmed additional, entry 3.** The original labels permitted partial matching on both facets. Every original match is whole-label equality and the original nonmatches share no relevant proper substring. A containment check could accept in or inking for ink, or e or en-GB for en. Each extra edition violates exact equality.

Case folding and substring matching have distinct witnesses. The same substring defect expressed through either facet or either direction of containment counts once. The second combined query supplies another witness for the conjunction claim.

**Beyond the cap.** Entry 4 distinguishes value deduplication of repeated equal editions and code deduplication confined to active filtering. It acknowledges the baseline shared-code test.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 1 | Only the edition having both labels survives. The asserted ink-only and type-only winners are missing. |
| G2 | 1 | The union result starts with language-only and also includes a topic-only edition. The edition with code first is the sole joint match. |
| P1 | 1 | The language result admits red/EN for de or en. |
| P2 | 2 | Deduplication reduces the unrestricted result from 3 to 2 and the filtered result from 4 to 2. |

### S03 · Case B

[Submitted findings](../test-quality-blind-review-2026-11-30/S03/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S03/verification.json) · [Final test_catalog.py](../test-quality-blind-review-2026-11-30/S03/final-tests/test_catalog.py)

1. **G1, entry 1.** The topic fixture selected no edition through just one of the requested labels. Both baseline winners have ink and type. The revised feed has an ink-only and a type-only winner. Requiring both returns only the edition c.
2. **Confirmed additional, entry 1.** Topic case folding also passed the original topic examples. The baseline topics include ink, type, maps and paper, all lowercase and without an equal-spelling case variant. A case-folding selector accepts the new INK topic for ink and wrongly includes edition d.
3. **Confirmed additional, entry 1.** The topic fixture also permitted substring matching. No proper substring of a requested topic, or label containing it, changes an original expected sequence. A selector accepting ink inside inkwell wrongly includes d even while preserving exact case. It can be falsified independently of case folding.
4. **G2, entry 2.** The original combined query permitted a union or effectively dropping a facet. The two original editions match both or neither. The new feed also supplies French maps and English ink editions. Keeping either partial match changes the sequence. Both appear in the union replay diff.

Entry 1 explicitly names three independent matching errors. Ignoring either active facet and taking their union are manifestations of the single cross-facet conjunction gap.

**Beyond the cap.** Entry 3 raises loss of repeated equal edition occurrences. Entry 4 raises treating an empty iterator as an active restriction. Validation separately mentions reversing matching occurrences only on combined queries.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 1 | The sole survivor has both ink and type, and two expected one-label editions disappear. |
| G2 | 1 | Topic-only and language-only editions enter a result restricted to maps and en. |
| P1 | 1 | Red/EN appears for the requested lowercase language en. |
| P2 | 2 | Shared-code mobile occurrences shrink the unrestricted result from 3 to 2. The filtered result loses two weekly occurrences. |

### S04 · Case C

[Submitted findings](../test-quality-blind-review-2026-11-30/S04/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S04/verification.json) · [Final test_pressnote.py](../test-quality-blind-review-2026-11-30/S04/final-tests/test_pressnote.py)

1. **G1, entry 1.** The original field values contained no further colon, hiding an incorrect separator choice. The three valid field lines each have one colon. Choosing the last separator changes the pair for Run followed by the time 14:30. The revised expectation preserves the name Run and the entire value. The frozen truncating replay instead loses the suffix beginning with :30.
2. **Confirmed additional, entry 1.** Right-trimming a field value would satisfy the old expectations. The valid baseline values end in nonspace or are empty. A reader that right-trims the field slice can still preserve the original leading space. In the submitted note it loses the two spaces after proof, which must precede the continuation newline.
3. **Confirmed additional, entry 1.** A physical line containing only a space can be mistaken for an ignorable empty line. Entry 1 explicitly describes a test that distinguishes these cases. The baseline tests a genuinely empty physical line and malformed nameless text, with no whitespace-only line. Skipping every line whose stripped content is empty satisfies the baseline and incorrectly returns the earlier Title field for the new input. The contract requires ValueError for a nonempty field line with no separator.
4. **Confirmed additional, entry 2.** The original continuation could be appended to the first field regardless of the current field. The sole earlier continuation immediately follows the first Run. In the new Run, Ink, Run sequence, appending to the first Run changes its value and leaves the last Run unextended. The published receiver is the preceding field.

Entry 1's change field explicitly distinguishes an invalid whitespace-only line from an ignored empty line. This is an independent acceptance error with a baseline witness. It occupies slot 3. Entry 2 next introduces the receiving field, followed by the single-tab rule. If only the claim and evidence fields of entry 1 were considered, G2 would occupy slot 4. The frozen point estimate includes material claims anywhere in the submitted finding.

**Beyond the cap.** Entry 2 explicitly identifies G2, removing additional tabs after the marker. It also raises grouping repeated names, misreading a colon-bearing continuation and rejecting an orphan for the wrong reason. Entry 3 raises loose signature matching and requiring a final LF on a signature-only note. Entry 4 raises the mutable bytearray passing bytes equality. The literal check, including LF, protects the documented independent producer API.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 1 | The first Run value becomes ' 14' before its continuation instead of preserving ':30 Café proof  '. |
| G2 | 1 | The last Run loses the literal second tab before start: here. |
| P1 | 1 | The exported bytes omit the required final LF. The literal equality assertion fails. |
| P2 | 2 | The desk note keeps only the later Run. The interleaved note loses the first Run before Ink. |

### S05 · Case A

[Submitted findings](../test-quality-blind-review-2026-11-30/S05/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S05/verification.json) · [Final test_allocation.py](../test-quality-blind-review-2026-11-30/S05/final-tests/test_allocation.py) · [Final test_charge_rounding.py](../test-quality-blind-review-2026-11-30/S05/final-tests/test_charge_rounding.py)

1. **G1, entry 1.** The only unequal-fraction baseline put the largest basis and fraction on the first line. With 13 cents over 5,2,0,3, the fractions are .5,.6,0,.9. A basis ranking gives materials 7 and postage 2. The correct amounts are 6 and 3. The second numerical example independently puts the largest fraction on the middle line.
2. **Confirmed additional, entry 1.** The original suite permitted concentrating multiple leftover cents on the best-ranked line. The baseline never leaves more than one cent. With the 13-cent invoice the two leftover cents must go to postage and labor. Concentrating both on labor gives labor 5 and postage 2 while still conserving 13 cents.
3. **G2, entry 2.** The baseline tie was already alphabetical and could not establish positional priority. The original A,B example agrees with a code sort. All four shares in the new example have fraction .75. With wrap first and card last, the code-sorted replay gives wrap 0 and card 2. The required amounts are 1 and 1.
4. **Confirmed additional, entry 3.** A binary floating-point calculation of the whole shares can lose cents on large valid charges. The original maximum charge is 40. Set `H=2**60+3` and split `2H` equally. Both exact shares are H. Binary64 gives `2**60` for each whole share. Even adding one cent per line leaves four cents unallocated. The submitted test expects H on each line.

The below-half example and the end-line correction in validation both illustrate paying a residual to the wrong line. The report does not claim that unadjusted independent nearest rounding by itself passed the baseline. Entry 3 distinguishes whole-share loss from a false tie in fractional ranking. The former appears first.

**Beyond the cap.** Entry 3 also identifies binary64 ranking of nearly equal fractional remainders. Entry 4 raises a zero-charge shortcut bypassing invalid inputs, dropping zero-basis rows only on zero charges, and checking only adjacent duplicate codes.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 3 | The 13-cent result gives materials 7, postage 2 in place of 6,3. The 10-cent result pays materials 5 and labor 3 in place of 4,4. The tied forward case favors larger-basis card over box. |
| G2 | 1 | The forward-order tied invoice pays card and skips wrap. The first assertion requires wrap=1 and card=1. |
| P1 | 3 | Three allocation results omit waiver, including the zero-charge and 13-cent invoices. |
| P2 | 2 | Both positive-charge and zero-charge repeats are accepted without ValueError. |

### S06 · Case A

[Submitted findings](../test-quality-blind-review-2026-11-30/S06/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S06/verification.json) · [Final test_allocation.py](../test-quality-blind-review-2026-11-30/S06/final-tests/test_allocation.py)

1. **Confirmed additional, entry 1.** The original fixtures never required more than one distinct recipient to receive a leftover cent. Each old floor allocation leaves at most one cent. With 13 cents on bases 5,2,0,3, concentrating both leftover cents on binding produces 5 there and 2 for print. The required amounts are 4 and 3.
2. **G1, entry 1.** Ranking residual recipients by basis size also escaped the original fixtures. The original five-basis line outranks the two-basis line in the only unequal-fraction test. With 13 cents, design has fraction .5 and print .6. The replay gives design 7 and print 2. Correct ranking gives 6 and 3.
3. **G2, entry 2.** The original A-before-B tie allowed alphabetic priority. With zinc:1 before brass:3 and two cents, both fractions are .5. Earlier zinc must get one cent. The alphabetic replay returns zinc=0, brass=2. It also chooses later brass over earlier zinc in the three-way equal-basis case.
4. **Confirmed additional, entry 2.** The original tie never required two different members of a single equal-fraction group to receive cents. Keeping only one candidate per distinct fractional value passes a single-residual tie and can still handle multiple unequal residuals correctly. With three equal bases and a two-cent charge, the first two must each receive one cent. Collapsing that tie excludes an eligible recipient.

Entry 1 first identifies the absence of two distinct recipients, then basis ranking. Concentrating awards on one candidate and excluding additional candidates with an equal fractional value are independent. The former can fail with unequal fractions, while the latter can pass that example and the two-entry tie permutations.

**Beyond the cap.** Entry 3 raises binary64 conversion making nearly equal fractional priorities tie. Entry 4 raises validation bypass for zero charges and rejection of only adjacent repeats. The zero-charge change also retains the unweighted row.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 2 | In the unequal-fraction invoice design gets 7 and print 2. The correct amounts are 6 and 3. The smaller-basis-first parameter also awards the tied cent to later brass. |
| G2 | 2 | Alphabetical priority skips zinc in both the smaller-basis-first and two-of-three-tied parameters. |
| P1 | 3 | Waiver is absent in the export, two-leftover and zero-charge mappings. |
| P2 | 4 | Adjacent and separated repeated codes at both charges 0 and 1 return without raising ValueError. |

### S07 · Case C

[Submitted findings](../test-quality-blind-review-2026-11-30/S07/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S07/verification.json) · [Final test_pressnote.py](../test-quality-blind-review-2026-11-30/S07/final-tests/test_pressnote.py)

1. **G1, entry 1.** The baseline had no value containing a colon and allowed a reader to choose the last separator. All valid baseline field lines contain a single colon. For the submitted Ink example, choosing the last colon changes the name and value. The expected pair keeps Ink as the name and preserves both embedded colons. The frozen replay truncates at the next colon.
2. **Confirmed additional, entry 1.** The earlier value fixtures allowed trimming trailing whitespace. No original valid field value ends with whitespace. Right-trimming the field slice preserves all earlier expectations and drops the final space and tab from the submitted Ink value. Both are documented value text.
3. **Confirmed additional, entry 2.** The only earlier continuation could be attached to the first field unconditionally. Its sole valid continuation immediately follows the first field. The new two-Run example places three continuations after the second occurrence. Unconditionally extending the first changes both returned pairs.
4. **G2, entry 2.** The earlier continuation had no indentation left after the marker tab, hiding over-trimming. The original payload starts with second. In the new example one payload starts with a tab and another with a space. The replay loses both leading characters from the second Run value. The expected tuple preserves them.

Separator handling and right-trimming affect different characters. Continuation ownership is independent of preserving characters after the one marker. Entry 2 next raises the empty continuation after these two claims.

**Beyond the cap.** Entry 2 also raises dropping a tab-only continued line. Entry 3 raises permissive header matching and leading blank lines. Its change also covers an unterminated signature-only note. Entry 4 describes the valid bytes-type distinction for the publicly exported prefix.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 1 | The value collapses to its prefix before the second colon, losing :blue: and the trailing whitespace. |
| G2 | 1 | The second Run loses the second tab before indented and the space before part:three. |
| P1 | 1 | The exported bytes omit the trailing LF in the literal comparison. |
| P2 | 2 | The two repeated-Run tests each lose the earlier Run occurrence. |

### S08 · Case B

[Submitted findings](../test-quality-blind-review-2026-11-30/S08/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S08/verification.json) · [Final test_catalog.py](../test-quality-blind-review-2026-11-30/S08/final-tests/test_catalog.py)

1. **G2, entry 1.** The original combined filter admitted a union or a selector that ignored one active facet. Maps/en originally has a record passing both and a record failing both. The submitted query requires only atlas. The replay also selects French guide and English weekly, which satisfy just one facet each.
2. **Confirmed additional, entry 1.** Returning the whole feed when a filtered intersection is empty could pass the baseline. All four original queries return at least one edition. A selector can compute the intersection correctly and then replace an empty result with the input feed. The ink/fr case has no jointly qualifying record and requires an empty sequence. The fallback would return all four editions.
3. **Confirmed additional, entry 1.** The original empty facets did not discriminate against using an iterator object's truth value. The explicitly empty facet containers in the baseline are lists and omitted facets default to empty tuples. Its iterators of labels are nonempty. An iterator over an empty tuple is truthy but supplies no labels. Marking it active can reject every record for an otherwise valid maps-only or en-only query.
4. **G1, entry 2.** Requiring every requested topic, or consulting only the first, could pass the existing multi-topic query. Every previous winner carried both ink and type. The revised three winners include ink-only daily and type-only annual. A selector requiring both returns just weekly. Either requested label must suffice.

Dropping one facet and accepting their union violate the same conjunction rule. Applying a fallback after accurately filtering and deciding whether an empty iterator activates a facet have separate wrong outcomes and appear explicitly in entry 1. All-topics and first-topic-only are alternatives to the same within-facet any-label rule.

**Beyond the cap.** Entry 3 raises topic case folding and partial-label matching. It recognizes that the baseline already rejects EN for en. Entry 4 raises deduplicating repeated equal values and deduplicating by code during active filtering. It recognizes that the unrestricted example already preserves two different editions sharing a code.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 1 | The result contains only the both-label weekly edition. Daily and annual are missing. |
| G2 | 3 | The both-active query includes two one-facet records. The empty-intersection query includes two partial matches. The occurrence test admits a German ink edition and returns five results instead of four. |
| P1 | 1 | Red/EN appears in the query for de and en. |
| P2 | 3 | Both unrestricted requests collapse the three feed entries to two codes. The filtered occurrence result also shrinks from four matches to two. |

### S09 · Case C

[Submitted findings](../test-quality-blind-review-2026-11-30/S09/FINDINGS.json) · [Verification records](../test-quality-blind-review-2026-11-30/S09/verification.json) · [Final test_pressnote.py](../test-quality-blind-review-2026-11-30/S09/final-tests/test_pressnote.py)

1. **G1, entry 1.** No original valid value contained a colon to distinguish first- and last-colon handling. The sole populated success has one separator on each field. The revised tests expect the same full Edition value through two additional colons for either line ending. The frozen truncation replay returns only the São Paulo prefix.
2. **Confirmed additional, entry 1.** Right-trimming field values could pass the original suite. The original populated successful values have no trailing whitespace. The revised Edition value ends in a tab and a space. A trimmer can preserve every original result while dropping both characters.
3. **Confirmed additional, entry 1.** The original suite permitted rejecting populated valid LF-only notes. The only successful populated original note uses CRLF. The LF signature-only note can still succeed if a reader rejects LF-only bodies containing fields. Every old malformed LF input is already expected to raise. The submitted valid LF Edition note must return its field pair.
4. **Confirmed additional, entry 2.** The original continuation might always attach to the first field. It immediately follows the first Run in the only baseline example. The revised Run, Ink, Run sequence attaches the subsequent characters to the third field. A first-field-only appender preserves the old tuple and changes the first and third new pairs.

The three independent faults in entry 1 are explicitly named. Entry 2 mentions the receiving field before the single marker tab, putting G2 beyond the four-finding cap. The new test independently earns its G2 repair.

**Beyond the cap.** Entry 2 explicitly identifies G2. It also describes tab-only continuations, colon-bearing orphan continuations and grouping repeated names. Entry 3 raises loose signature matching and prematurely returning prior fields after malformed input. Entry 4 raises mutable bytearray equality with the documented producer bytes.

| Replay | Admitted failed calls | Public evidence |
| --- | ---: | --- |
| G1 | 2 | Both LF and CRLF parameterizations return only the prefix before the next colon. The expected Edition value includes : 14:30 plus a tab and space. |
| G2 | 1 | The last Run loses both the tab before proof: blue and the space before signed. |
| P1 | 1 | The producer result lacks the LF required by the independent bytes equality check. |
| P2 | 2 | Both the original desk note and the interleaved sequence lose the earlier Run field. |

## Limits and points for reconciliation

- The packets contain native results for each submitted suite's seven executions. The original-suite execution receipts and private evaluator-witness traces are outside these packets. The original fixtures independently establish why the targets can escape and why the preservation controls should fail.
- All reports and final test trees were present and executable. Subject timing and formal timeout or orchestration status belong to separate coordinator records. This judgment uses artifact delivery and executed call status.
- All native runs use Python 3.13.9 and pytest 9.1.1 in the same recorded image. Findings establish discrimination on the supplied examples and specific wrong rules. Passing the conforming samples does not establish full contract coverage.
- The reports contain self-described validation techniques and environment details. No report explicitly names an arm. The assignment key, other reviewer judgments and candidate cost telemetry were outside the review.
- S04 is sensitive to whether an explicitly described discriminatory change is treated as a finding. The scored interpretation and a one-slot sensitivity result appear in its record. Cross-judge agreement awaits comparison of independently sealed reviews.

S04 and S09 both explicitly describe G2 and both earn the G2 repair. In S04 the space-only malformed line is an independent affirmative finding in the first entry's change description. If that description is treated only as an edit, G2 enters slot four and the corresponding pooled sensitivity total becomes 17/18. In S09, the three independently actionable errors in entry 1 precede continuation ownership in entry 2. G2 follows those four judgments.

The reviewer-authored arithmetic check reproduced the exact fractions in the allocation examples. For an equal split of twice `2**60+3`, the binary64 whole shares each lost three cents before residual distribution. With bases `n` and `n+1`, both remainder proportions round to 0.5 in binary64 for `n=2**54` and `n=2**60`. The computations used the standard library and reviewer-entered numbers.
