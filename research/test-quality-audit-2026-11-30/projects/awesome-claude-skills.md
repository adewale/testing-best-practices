# adewale/awesome-claude-skills

The bundled PDF checker correctly accepts a label and entry that share an edge. All ten manual tests pass. They catch a regression when the entry sits beside the label and miss the equivalent regression when it sits below. The frozen master commit predates creation of this fork, and the available history gives no evidence of fork-local maintenance of the PDF helper. No fork PR is proposed.

Frozen default branch `master` at [`27904475d127`](https://github.com/adewale/awesome-claude-skills/tree/27904475d1270d8395acf07691966267d5abda2d).

## Reviewed scope

The complete tree contains 1,141 blobs, including 864 SKILL.md files and one conventional regression module. The sample covers all ten cases in that module and the form guide’s diagnostic command. README.md:36 describes a curated collection, README.md:105 links the PDF skill to Anthropic, and README.md:453 directs community questions to Composio. The head commit dates to February 19, 2026. The fork was created February 22 and last pushed March 11. The frozen fork PR list and the November 23 all-state PR catalogue were empty.

**Manual PDF geometry regression suite** — python3 -B document-skills/pdf/scripts/check_bounding_boxes_test.py -v. The module declares its manual role at document-skills/pdf/scripts/check_bounding_boxes_test.py:7.

Python 3.12.14 ran all ten tests locally. The November 30 snapshot returned zero exact-SHA checks, exact-SHA workflow runs or recent master workflow runs. The complete tree contains no .github/workflows files.

**PDF form validation during authoring** — document-skills/pdf/SKILL.md:11 sends form authors to the form guide. document-skills/pdf/forms.md:187 specifies python scripts/check_bounding_boxes.py <JSON file> before visual inspection.

The actual command read each scratch fields file and printed either SUCCESS or an intersection FAILURE. It exited 0 for both, consistent with the message-printing entry at document-skills/pdf/scripts/check_bounding_boxes.py:68.

## Findings and retained proof

### The edge-contact test misses a field directly below its label

A label ending at y=30 and an entry beginning there may share the boundary. Moving the entry one unit into the label creates an intersection that the author must correct.

At document-skills/pdf/scripts/check_bounding_boxes_test.py:214, test_edge_touching_boxes uses equal x endpoints. Changing just the bottom-to-top comparison from <= to < at document-skills/pdf/scripts/check_bounding_boxes.py:25 left all ten tests green. The actual checker then printed FAILURE for [10,10,60,30] above [10,30,60,50]. The pinned command printed SUCCESS for that pair. Both printed FAILURE for a one-unit overlap, and an equivalent comparison with reversed operands preserved both baseline decisions.

Expected behavior comes from the form guide’s side, above and below placements at document-skills/pdf/forms.md:89, its [left, top, right, bottom] convention at document-skills/pdf/forms.md:152, and the explicit edge-contact contract at document-skills/pdf/scripts/check_bounding_boxes_test.py:207.

If this helper enters active maintenance, extend the existing test with the stacked touching pair and its one-unit-overlap neighbor. The fork’s frozen default-branch history supplies no local owner for a repair.

History comparison — unmatched in reviewed history. November 26 retained test_edge_touching_boxes for side-by-side contact. Its finding awesome-claude-skills-04 examined the default text height in the same module. Neither recorded a missed vertical-contact fault. The November 29 packager findings concern ZIP publication.

Evidence classification — witnessed, missed fault.

[document-skills/pdf/scripts/check_bounding_boxes_test.py L207](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes_test.py#L207) [document-skills/pdf/scripts/check_bounding_boxes_test.py L214](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes_test.py#L214) [document-skills/pdf/scripts/check_bounding_boxes.py L25](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes.py#L25) [document-skills/pdf/forms.md L89](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/forms.md#L89) [document-skills/pdf/forms.md L152](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/forms.md#L152)

### The side-by-side example catches a false overlap

A label ending at x=50 and an adjacent entry starting at x=50 on the same page can coexist.

Changing the right-to-left comparison from <= to < at document-skills/pdf/scripts/check_bounding_boxes.py:24 produced exactly one failure among ten tests. test_edge_touching_boxes failed its SUCCESS assertion at document-skills/pdf/scripts/check_bounding_boxes_test.py:221. The suite exited 1.

Expected behavior comes from the two explicit rectangles at document-skills/pdf/scripts/check_bounding_boxes_test.py:213 and the guide’s non-overlap requirement at document-skills/pdf/forms.md:89.

Retain the side-by-side case and its checks for both a success message and absence of a failure message.

History comparison — no finding. The November 26 retained-good-tests section identified this same side-by-side case. The current one-axis fault directly demonstrates its discrimination.

Evidence classification — retained, positive control.

[document-skills/pdf/scripts/check_bounding_boxes_test.py L213](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes_test.py#L213) [document-skills/pdf/scripts/check_bounding_boxes_test.py L221](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes_test.py#L221) [document-skills/pdf/scripts/check_bounding_boxes.py L24](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes.py#L24) [document-skills/pdf/forms.md L89](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/forms.md#L89)

## Executed checks

**Baseline** — Native suite 10/10, exit 0. The CLI printed SUCCESS for the stacked boxes touching at y=30 and FAILURE for the otherwise identical one-unit overlap. Both CLI invocations exited 0.

```text
python3 -B evidence/public/awesome-claude-skills/edge_controls.py baseline
```

**Fault** — Native suite 10/10, exit 0. The CLI printed FAILURE for both the permitted contact and the one-unit overlap, exit 0 each.

```text
python3 -B evidence/public/awesome-claude-skills/edge_controls.py below-fault
```

**Control** — Native suite 9/10, exit 1. Only test_edge_touching_boxes failed. The CLI retained the correct two decisions on the stacked fixtures.

```text
python3 -B evidence/public/awesome-claude-skills/edge_controls.py beside-fault
```

**Allowed** — Reversing both operands and the comparison direction preserved all ten tests, exit 0, and the original CLI decisions for both fixtures.

```text
python3 -B evidence/public/awesome-claude-skills/edge_controls.py equivalent
```

## Invariant owner and independent checks

The form author records coordinates from the page image and revises fields.json after inspection. Even ordered rectangles on a valid page can overlap each other. Keep the cross-field geometry check at document-skills/pdf/scripts/check_bounding_boxes.py:38 and the independent visual check of the actual label and input areas at document-skills/pdf/forms.md:192.

## Limits

- The ownership assessment covers the frozen default branch. The March push timestamp gives no attribution for these files or for work on other branches.
- The controls exercised JSON diagnostics. PDF rendering, the contributor trials on Claude platforms described in CONTRIBUTING.md:19, and the packager, MCP evaluator and catalogue findings from November 26 were outside the selected tier.

## Tooling observation

For an assertion that claims orientation-independent geometry, rotating one allowed example can distinguish a true two-axis check from a fixture that exercises only one comparison. Here the two single-comparison faults yielded opposite suite outcomes.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/README.md) | `25a7af15b63e05ed00cbacf29e147faf3d6c4cd2` |
| [CONTRIBUTING.md](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/CONTRIBUTING.md) | `ba457e5345706efe10750f53179c10a8d19332da` |
| [document-skills/pdf/SKILL.md](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/SKILL.md) | `f6a22ddf88fdc7e7b7603f4c9064cc51bd930ad9` |
| [document-skills/pdf/forms.md](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/forms.md) | `4e234506dcb180158eeb7e057f7c576c263a2d43` |
| [document-skills/pdf/scripts/check_bounding_boxes.py](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes.py) | `7443660c07171df1a2793d2303ebd1461772696a` |
| [document-skills/pdf/scripts/check_bounding_boxes_test.py](https://github.com/adewale/awesome-claude-skills/blob/27904475d1270d8395acf07691966267d5abda2d/document-skills/pdf/scripts/check_bounding_boxes_test.py) | `1dbb463c878566001448eb1fcaa058980305f2f4` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [edge-controls.log](../evidence/awesome-claude-skills/edge-controls.log) | `7ba3ab1c8ab1434c9b63a21cb3187e25bd1bdef82aebd79d27a12da29a4787d6` |
| [edge_controls.py](../evidence/awesome-claude-skills/edge_controls.py) | `a0e00288ee95f22110b4bec209c397ffa5322759d4f27ad3a07f3c412e1b5825` |
| [fork-history.json](../evidence/awesome-claude-skills/fork-history.json) | `c9323019d398ec31ba50ce2fcefd2f29f0ad6d8be5d6d9a713b873e032227ce9` |

The GitHub snapshot returned no check-run records for the frozen commit.
