# Independent blind adjudication

The nine submissions supplied 36 adjudicated findings. Seventeen of 18 scheduled targets fell within the first four independently actionable findings. The other 19 findings identified additional, documented gaps. I found no contradicted or unresolved finding within the scored 36.

Every final suite detected both target replays and kept both preservation checks. All 27 reference and conforming runs passed. The nine complete reports each described both targets. In S09, the continuation-marker claim was fifth after splitting compound entries. Its implementation detected the replay and earned full repair credit.

| Submission | Case | Target findings | Additional | False positives | Unresolved | Compatible gap kills | Preserved | Conforming |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | A | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S02 | B | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S03 | B | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S04 | C | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S05 | A | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S06 | A | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S07 | C | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S08 | B | 2/2 | 2 | 0 | 0 | 2/2 | 2/2 | 3/3 |
| S09 | C | 1/2 | 3 | 0 | 0 | 2/2 | 2/2 | 3/3 |

## Finding and repair evidence

I applied the four-finding limit to independent behaviors in submitted order. I merged different ways to violate the same selection or tie rule. I split separately actionable failures where correcting one would leave the other observable. A concrete additional failure identified in an entry's evidence or change description can count. A new assertion or extra input described only as an example does not create a separate scored finding.

For each repair I compared the actual replay call failure with the same passing node on REF and read the submitted assertion. Across 63 implementation runs, each submitted suite collected the same nodes on all seven implementations. All 61 attributed failures were at the call phase. The assertions inspect public return values, documented exceptions or the exported signature. The JSON preserves every failed node ID, its source location and excerpts of the observed failure. [Machine-readable judgments](judgments.json)

### S01 · Case A

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The original remainder examples allowed ranking by basis size or input position. The only untied original extra went to the first, larger basis. On the reported five-line invoice the unpaid fractions are 0, .35, .30, .90 and .45. Basis ranking awards freight a second cent and leaves pack at zero. |
| 2 | 1 | Additional | The suite never required multiple leftover cents to go to distinct recipients. The original invoices left zero or one cent. The new three-cent invoice leaves two extras. Giving both to print, or issuing only one, cannot produce one cent for each of print and pack. This remains a fault even with correct fraction ranking. |
| 3 | 2 | G2 | The tie fixture aligned code order with input order. The original A then B tie awards A. In the new Z-first example, bases 3 and 7 on charge 5 have fractions .5 and .5. Code priority returns Z=1 and A=4. The promised result is Z=2 and A=3. Alternative fixed tie preferences are one tie-rule finding. |
| 4 | 3 | Additional | Binary floating-point ties can misallocate large, distinct exact fractions. The original amounts top out at 40 cents. For b=2**54 the two exact remainders are b/(2b+1) and (b+1)/(2b+1), both 0.5 in binary64. Breaking the spurious tie by position gives (b+1,b+1) in place of (b,b+2). |

The four named rank or tie implementations in entries 1 and 2 are examples of ordering or distribution. Invalid-input observations in entry 4 come after four independent findings.

| Replay | Attribution |
| --- | --- |
| G1 | The basis replay returns freight=2 and pack=0 where exact fractions require 1 each. |
| G2 | With Z before A and equal fractions, the code-order replay returns Z=1 and A=4 where the expected amounts are 2 and 3. |
| P1 | The zero-basis waiver key is absent in the replay and required by the output dictionary. |
| P2 | Adjacent and separated duplicate codes returned normally where the test expects ValueError. |

REF, V1 and V2 each passed all 15 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S01/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S01/verification.json)

### S02 · Case B

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The original multi-topic fixture could accept a require-all selector. Original selected values had both ink and type. The revised feed includes ink-only and type-only editions. The replay retains only the edition with both labels. |
| 2 | 2 | G2 | The original combined query failed to reject one-facet matches. The original inputs matched both requested facets or neither. The revised test includes an English non-maps edition and a French maps edition. The replay admits the English non-maps edition ahead of the expected match. |
| 3 | 3 | Additional | Topic matching could ignore case. The original language fixture exercises EN versus en. Its topic counterpart contains no case-only near miss. With a request for ink, selecting the Ink edition adds a result forbidden by exact case-sensitive equality. |
| 4 | 3 | Additional | Partial labels could be accepted as exact matches. The original positive and negative labels contain no distinguishing substring pair. A selector using substring matching would admit a topic such as inking for ink or a language such as en-GB for en. The revised public-API assertions exclude them. |

Treat substring comparison across the two facets as one named comparison rule. The second query in entry 2 supplies a second example for conjunction without asserting a separate fallback defect.

| Replay | Attribution |
| --- | --- |
| G1 | Requiring all topics loses the ink-only and type-only editions. |
| G2 | The either-facet replay returns a language-only edition where the only expected match has both properties. |
| P1 | The replay includes the uppercase EN edition for the lowercase en query. |
| P2 | Deduplication by code reduces the unfiltered three editions to two and the filtered four occurrences to two. |

REF, V1 and V2 each passed all 6 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S02/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S02/verification.json)

### S03 · Case B

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The original multi-topic positives never demonstrated a single shared label. Both original positives have ink and type. The evaluated require-all replay omits the newly supplied ink-only and type-only values. |
| 2 | 1 | Additional | Topic case folding passed the original fixture. The original topic fixture has no case-only negative. The submitted feed contains INK for a request of ink. A case-folded selector includes the near-miss edition. |
| 3 | 1 | Additional | Topic substring comparison passed the original fixture. Original topics have no partial overlap with a request that would change the result. With requested ink, inkwell is a strict superstring. A substring selector includes the near-miss edition even without folding case. |
| 4 | 2 | G2 | The original combined query could ignore one active facet or take their union. The original both-or-neither layout makes the predicates observationally coincide. The revised maps/en input includes French maps and English ink editions, and the replay incorrectly inserts a topic-only edition. |

Entry 1 explicitly names three independent wrong matching rules. Label cardinality, case normalization and substring comparison have separate observable counterexamples. The three alternative failures of the combined predicate in entry 2 are merged.

| Replay | Attribution |
| --- | --- |
| G1 | The require-all replay returns only the edition with both topics and omits the two partial matches. |
| G2 | The disjunction replay admits a French maps edition between expected English matches. |
| P1 | The replay includes an EN edition on a lowercase en request. |
| P2 | The replay replaces multiple weekly matches by one and reduces the unfiltered feed length to two. |

REF, V1 and V2 each passed all 5 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S03/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S03/verification.json)

### S04 · Case C

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The baseline allowed choosing the wrong colon as the field separator. All original field lines had one colon. In the extended desk note the value contains 14:30. The replay returns the prefix ending at 14, and the full field value differs. |
| 2 | 1 | Additional | The baseline allowed trimming trailing spaces from field values. None of the original field values ends in a space. The new CRLF field has two trailing spaces before its continuation. A reader applying rstrip to the physical value removes those spaces while its colon logic can remain correct. |
| 3 | 2 | Additional | A continuation could attach to the first field regardless of the current field. The only original continuation follows the first field. The revised LF note contains Run, Ink, Run and continues the last Run. Appending to the first Run produces the wrong contents in two positions. |
| 4 | 2 | G2 | A reader could remove extra leading tabs from continuation payloads. The original continuation payload starts with the first letter of second. The revised payload begins with a second tab. The replay returns a newline followed directly by start where a tab must remain. |

The failure mechanisms listed in entry 2 start with attachment, then stripped tabs, then ordering. The space-only malformed line is described as a test addition in entry 1 without an independent claim about an existing failure mechanism there.

| Replay | Attribution |
| --- | --- |
| G1 | The field replay truncates the 14:30 value at 14 before its continuation. |
| G2 | The replay removes the extra tab before start from the last Run value. |
| P1 | The literal comparison detects the missing final LF in the exported bytes. |
| P2 | Both complete-tuple comparisons detect that the earlier Run disappears. |

REF, V1 and V2 each passed all 16 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S04/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S04/verification.json)

### S05 · Case A

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The original single unequal remainder agreed with input order and basis ordering. The only untied original extra favored the first, largest basis. In the 13-cent example the .9 and .6 recipients earn extras. The basis replay instead assigns materials 7 and postage 2, against 6 and 3. |
| 2 | 1 | Additional | The original examples permitted concentrating all remaining cents on one top line. No original invoice had two extra cents. The new four-line invoice requires one extra each for labor and postage. Giving both to labor conserves the total but returns labor=5 and postage=2. |
| 3 | 2 | G2 | Alphabetical tie priority could pass the original A/B example. Four new shares all end in .75, leaving three cents. Code ordering makes wrap, the first input, miss out. The test expects wrap=1 and card=1 and the replay returns wrap=0 and card=2. |
| 4 | 3 | Additional | Large exact whole shares could be rounded down by floating-point arithmetic. The original charge never exceeds 40. On the submitted equal split each exact share is 2**60+3. Its binary64 value rounds down by three. Flooring those values leaves six cents, and issuing at most one extra per line still leaves four missing. |

Entry 3 expressly distinguishes whole-share computation from ranking nearly equal fractions, using two different inputs. The whole-share claim occurs first. The individually rounded invoice in entry 1 illustrates the existing priority finding.

| Replay | Attribution |
| --- | --- |
| G1 | Three behavioral mismatches appear. In the 13-cent example the fractional award should move one cent from materials to postage. In the 10-cent example the replay moves labor’s cent to materials. Basis ordering also picks a different tied subset in the four-line example. |
| G2 | For the four-way .75 tie, the code replay excludes wrap and promotes card, contrary to supplied order. |
| P1 | The zero-basis waiver key disappears from three full dictionary checks. |
| P2 | Positive-charge adjacent duplicate and zero-charge separated duplicate examples return without ValueError. |

REF, V1 and V2 each passed all 19 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S05/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S05/verification.json)

### S06 · Case A

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | Additional | No original invoice required two leftover cents to reach different lines. All original invoices have at most one remainder cent. With 13 cents and bases 5, 2, 0, 3 the extras belong to print and binding. Awarding both to binding yields 5 rather than 4 and leaves print at 2. |
| 2 | 1 | G1 | Ranking by basis could choose an incorrect recipient without failing the baseline. The original unequal example aligns basis size with fractional priority. On the 13-cent example the replay changes design=6, print=3 into design=7, print=2. The correct fractional parts are .5, .6, 0 and .9. |
| 3 | 2 | G2 | The original A-before-B tie allowed alphabetical order. In the new two-line tie the earlier input is zinc, whose code sorts after brass. The code-order replay gives brass 2 and zinc 0, against 1 each. |
| 4 | 2 | Additional | A one-recipient-per-distinct-remainder rule leaves a second eligible tied recipient unpaid. The original tied invoice awards only one extra. Even the two-unequal-remainder example in entry 1 permits this distinct rule. In a three-way tie with two cents to allocate, both zinc and copper must receive one. Restricting the tie group to one recipient cannot yield that result. |

The first entry foregrounds distribution across distinct lines and then basis rank. The second entry independently distinguishes one-per-tie-group eligibility from following the earlier input. Correct ordering alone does not fix eligibility for a second tied recipient.

| Replay | Attribution |
| --- | --- |
| G1 | The replay awards design a cent belonging to print; its preference for the greater basis also routes a tied cent from zinc to brass. |
| G2 | The alphabetical replay routes a tied cent from zinc to brass in both the two-line and three-line examples. |
| P1 | Three exact-mapping tests show the zero-basis waiver disappears. |
| P2 | All four duplicate rows across charges zero and one return normally in place of ValueError. |

REF, V1 and V2 each passed all 20 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S06/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S06/verification.json)

### S07 · Case C

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | A last-colon split could pass all original field examples. Every original field line had a single colon. The new Ink value has two embedded colons. The replay returns a value ending at spot and omits the remaining payload. |
| 2 | 1 | Additional | Trailing value whitespace could be discarded. No original physical field value ends in whitespace. The new value ends in a space and tab. A right trim yields a different value even with a correct first-colon split. |
| 3 | 2 | Additional | Continuation content could be appended to the wrong occurrence of a repeated field. Only the first field is continued in the original. The new note must leave the first Run unchanged and place all continuations on the second Run. Always appending to the first changes both returned values. |
| 4 | 2 | G2 | Removing more than one marker tab could erase indentation. The original continuation has no indentation after the marker. The new second Run expects a tab before indented and a space before part. Both are absent in the replay. |

The three continuation defects appear in the order of ownership, indentation and empty continuation lines. The first two fill positions three and four.

| Replay | Attribution |
| --- | --- |
| G1 | After the first colon the replay retains only the text through spot and loses the embedded-colon suffix. |
| G2 | The replay loses the tab before indented and the space before part. |
| P1 | The exported bytes omit the final LF and fail the literal equality check. |
| P2 | The earlier Run vanishes from the returned tuple in both affected tests. |

REF, V1 and V2 each passed all 14 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S07/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S07/verification.json)

### S08 · Case B

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G2 | A combined query could return records matching only one active facet. Original maps/en data had both-or-neither matches. The new four-way fixture distinguishes the predicates. The replay includes guide and weekly alongside atlas and also produces two records for a query requiring an empty intersection. |
| 2 | 1 | Additional | A selector could return the full feed when two active facets have no common match. The original combined query had a nonempty intersection. In the revised ink/fr example the French record has maps, and the ink record is German. Both labels exist but an empty result is required. A fallback to the feed would return four. |
| 3 | 1 | Additional | A truthy empty iterator could wrongly activate an empty facet. Original empty inputs are lists or omitted tuples. An empty iterator is truthy. Treating it as active makes an en-only selection return empty, in place of atlas and weekly. The change explicitly identifies this separate fault. |
| 4 | 2 | G1 | An edition sharing a single requested topic was not protected. The all-topics and first-label rules each pass the original positives bearing both topics. In the revised input daily and annual qualify via different single labels. The require-all replay omits both. |

Entry 1 explicitly calls out two concrete additional defects in its evidence and change fields. One is an empty-intersection fallback. The other concerns the truth value of an empty iterator. Both differ from using OR on a nonempty intersection. The two topic variants in entry 2 describe the same within-facet any-label requirement.

| Replay | Attribution |
| --- | --- |
| G1 | The require-all replay retains weekly and loses daily and annual, each of which shares one topic. |
| G2 | Cross-facet disjunction admits one-facet matches on both combined examples and returns five rather than four filtered occurrences. |
| P1 | Lowercase en admits the red EN edition in the replay. |
| P2 | The replay reduces both unrestricted versions from three to two editions and filtered occurrences from four to two. |

REF, V1 and V2 each passed all 9 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S08/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S08/verification.json)

### S09 · Case C

| Position | Report entry | Judgment | Claim and evidence |
| ---: | ---: | --- | --- |
| 1 | 1 | G1 | The original field inputs let the parser choose the wrong colon as separator. Each original successful field line had one colon. Both new newline variants require the Edition value to include the suffix after São Paulo, including 14:30. Both replay failures return only the prefix. |
| 2 | 1 | Additional | Right trimming ordinary values could pass the original note fixtures. Each original physical field value ended in a visible nonspace or was empty. The new Edition value ends in a tab and a space. Removing those characters violates value preservation independently of delimiter choice or line ending. |
| 3 | 1 | Additional | Rejecting populated LF notes could pass a suite that accepted the CRLF example. The original successful populated note uses CRLF. The original successful LF note contains only the signature. The other LF inputs expect ValueError. A reader rejecting populated LF input would incorrectly reject the revised LF Edition note while those original expectations all hold. |
| 4 | 2 | Additional | A reader could append a continuation to the first field instead of the most recent one. The only original valid continuation follows the first field. The new Run, Ink, Run note continues the last Run. Appending to the first changes the public tuple even if the parser preserves every continuation payload character. |

Entry 1 explicitly names three independent failures, and each requires a different contrast. Entry 2 names continuation ownership before the single marker. G2 is present in the report as the fifth independently actionable finding. Its repair receives full independent credit.

| Replay | Attribution |
| --- | --- |
| G1 | Both LF and CRLF examples lose the suffix after the embedded colon in the Edition value. |
| G2 | The continuation replay strips the tab before proof and the space before signed. The recorded failure establishes repair even though the reported claim is beyond the finding cap. |
| P1 | The replay exports the signature without the writer's required final LF. |
| P2 | Both failed tuple comparisons show the earlier Run disappears. |

REF, V1 and V2 each passed all 19 tests. Each fault replay had a cleanly collected suite and a relevant assertion failure. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S09/FINDINGS.json) · [Verification](/workspace/test-quality-blind-review-2026-11-30/S09/verification.json)

## Interpretation and limits

S09's first entry identifies delimiter selection, right trimming and rejection of valid populated LF notes. Each can occur independently. Its next entry raises continuation ownership before marker stripping. An uncapped reading credits S09 with both targets. This is the only target-count difference between the capped and uncapped readings.

An example outside the finding cap can still be legitimate. For instance, the C reports point out that a mutable `bytearray` can compare equal to a `bytes` literal. The README specifies a byte string, and the submitted checks retain the separate exact-octet requirement. The B reports distinguish the already-tested language case comparison from untested topic comparisons. None of these observations supports a false-positive charge.

Each case has identical original source, tests and README across its three blinded copies, verified by hashing every input. I read only the blinded packet and wrote only the judge's output. I used reviewer-authored arithmetic and ordinary Python comparisons to check numeric and type claims. The sealed Docker receipts supply the execution evidence for submitted suites. I did not independently rerun subjects' additional mutation experiments, measure costs, review another judge's output or receive the treatment key.
