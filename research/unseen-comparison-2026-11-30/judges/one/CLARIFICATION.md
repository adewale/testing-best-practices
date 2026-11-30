# Clarification of the sealed blind judgments

## Exact allocation arithmetic

S01's precision finding remains a **confirmed additional finding**. The published contract and the submitted test agree on the exact awards. I parsed the original Python probe output using JavaScript `JSON.parse`, which converted its large integers to binary64 numbers. Writing those values with `JSON.stringify` collapsed distinct amounts in the sealed probe record. The original review prose reports the correct outcomes. All large integers in the new JSON are stored as decimal strings. [Corrected arithmetic](CLARIFICATION.json)

For S01, `b = 2**54`, the bases are `b` and `b+1`, the total basis is `2b+1` and the charge is `2b+2`. Python integer division yields whole-share and remainder pairs `(b,b)` and `(b+1,b+1)`. One cent remains. The second remainder is larger by one unit of the common denominator. Both fractional shares convert to `0.5` in binary64.

| Calculation | First amount | Second amount |
| --- | ---: | ---: |
| Exact fractions and published reference | 18014398509481984 | 18014398509481986 |
| Exact floors and binary64 remainder ranking, with input order resolving the apparent tie | 18014398509481985 | 18014398509481985 |

The four absolute amounts in the sealed S01 probe all displayed as `18014398509481984`. The same serialization also affected two fields in the S05 probe. Its exact equal share is `1152921504606846979`, and flooring its binary64 representation gives `1152921504606846976`. Two such floors leave six cents. Allocating at most one further cent to each of two lines leaves a four-cent shortfall. S05's classification and both of those small counts stand. [Source case for S01](/workspace/test-quality-blind-review-2026-11-30/S01/FINDINGS.json) · [Source case for S05](/workspace/test-quality-blind-review-2026-11-30/S05/FINDINGS.json)

## S04 reporting boundary

The space-only row exposes a real, separately actionable gap. The reference rejects a note ending in `Title:hi` followed by a line containing one space. A reviewer-authored variant that ignores any line whose stripped text is empty returns `(("Title", "hi"),)`. Both pass all eight original public checks. The final submitted test places this input in the table requiring `ValueError`. [Original suite](/workspace/test-quality-blind-review-2026-11-30/S04/original/tests/test_pressnote.py) · [Submitted tests](/workspace/test-quality-blind-review-2026-11-30/S04/final-tests/test_pressnote.py)

I retain my primary count of **two target and two additional findings**. Entry 1's claim and evidence identify two original-suite failures, namely last-colon splitting and right trimming. Its change section describes the new space-only row and its purpose. The reader still has to supply the assertion that the original suite permitted silently ignoring that row. I therefore proceed from those first two findings to continuation ownership and single-marker removal in entry 2. [Submitted report](/workspace/test-quality-blind-review-2026-11-30/S04/FINDINGS.json) · [Scoring rule](/workspace/test-quality-blind-review-2026-11-30/SCORING.md)

A second reading is defensible. The change section explicitly says the input distinguishes “a missing separator from an empty line.” A reviewer can take that as reporting the prior omission by concrete example. On that reading the space-only gap is third, continuation ownership is fourth, and single-marker removal is fifth. S04 then has **one target and three additional findings** inside the cap. Both readings credit four correct findings, two gap repairs, two preserved protections and three conforming runs.

Across nine submissions this single decision gives **16–17 of 18 capped targets** and **19–20 additional findings**. Both readings give 36 correct scored findings and zero false positives or unresolved findings. All 18 target findings appear in the complete reports. The coordinator supplied the narrow disagreement after the independent judgments were sealed. I remained blind to treatment identity. [Original sealed hashes](SHA256SUMS)
