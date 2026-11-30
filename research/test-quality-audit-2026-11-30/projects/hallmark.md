# adewale/hallmark

Hallmark’s manual handoff checklist accepts a 4.234:1 contrast ratio on the worked example’s 18 px bold button. Its color guide and the WCAG 2.1 rule it invokes require 4.5:1 at that size. The same colors pass at 14 pt bold. The worked audit’s separate structural finding agrees with the rendered page.

Frozen default branch `main` at [`9aba10e518a4`](https://github.com/adewale/hallmark/tree/9aba10e518a4725dec7fca5e9638490b94aed292).

## Reviewed scope

The frozen main tree has 219 files, including 72 under site/_tests covering example pages, prompts, review notes and media. Sampled the installed skill’s WCAG contrast route and the Nexus audit example. The package points to SKILL.md and references, the fork’s README directs installs to nutlope/hallmark, and the package’s only script serves the showcase (package.json:20, package.json:33, README.md:65). Other design gates, example interactions and hosted generation were outside this sample.

**Handoff review in the installed skill** — At Step 7, a reviewer applies references/slop-test.md and reports the outcome in the preview (SKILL.md:425, SKILL.md:464). Gates 46 and 47 permit the WCAG ratio method (references/slop-test.md:117).

Applied the two printed size thresholds manually to properties from Chromium 156.0.8078.79. The frozen main tree has no Actions workflow. The receipt lists zero exact-SHA check runs and workflow runs, and zero recent main workflow runs. No model or hosted acceptance result was observed.

**Manual generation and verb examples** — The gallery instructs readers to open the example pages (site/_tests/README.md:18). The audit example pairs its input, report and notes (site/_tests/verbs/README.md:3). npm run serve runs the Python static server (package.json:33).

The local server returned the pinned Nexus HTML byte-for-byte and Chromium rendered it. The historical report counts 38 gates (site/_tests/verbs/audit/audit-report.md:50). Current Step 7 counts 69. Vercel publishes site with no build command (vercel.json:2).

## Findings and retained proof

### The WCAG contrast gate treats 18 px bold text as large too early

Under Hallmark’s WCAG 2.1 route, ordinary text needs at least 4.5:1. A 3:1 ratio becomes sufficient at 14 pt bold or 18 pt regular. For a 96 CSS-pixel inch, 14 pt is about 18.667 CSS pixels.

The handoff checklist assigns 3:1 starting at 18 px bold (references/slop-test.md:120, references/slop-test.md:125). The unchanged fixture supplies a white button, violet text, weight 700 and 1.125rem size (site/_tests/verbs/audit/input.html:105, site/_tests/verbs/audit/input.html:153). Chromium resolved 18 px and an opaque text/fill pair with a calculated ratio of 4.234369:1. A 14 pt control resolved to 18.6667 px and passed both rules. Shrinking that control to 18.5 px preserved the colors and the checklist pass but fell below the independent 4.5:1 minimum. These are literal manual decisions for this text pair.

Expected behavior comes from The independent color table gives 4.5:1 for body text and 3:1 for large text, with a bold lower bound of 18.66 px (references/color.md:53, references/color.md:57). This is the rounded form of the WCAG 2.1 large-scale definition. [WCAG 2.1, large-scale text](https://www.w3.org/TR/WCAG21/#dfn-large-scale)

Correct the size boundary in the existing body- and large-text gates. Keep the independent color guide and both contrast thresholds. Use the same color pair on either side of 14 pt bold as the handoff example.

History comparison — unmatched in reviewed history. November 26 hallmark-01 concerned reversed yes/no polarity in the hero-padding and accent-ink questions. This gate uses the correct polarity and the wrong numeric size boundary. November 26 hallmark-02 through hallmark-04 covered theme dispatch, redesign copy and location citations. The November 29 state review covered the theme picker and build memory.

Evidence classification — witnessed, missed fault.

[site/_tests/verbs/audit/input.html L105](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html#L105) [site/_tests/verbs/audit/input.html L153](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html#L153) [references/slop-test.md L120](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/slop-test.md#L120) [references/slop-test.md L125](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/slop-test.md#L125) [references/color.md L53](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/color.md#L53) [references/color.md L57](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/color.md#L57)

### The audit example shows the structural pattern named by its critical finding

The audit verb must identify a centered hero, three equal feature cards, a call to action and a footer as a critical structural finding.

The report calls out this four-part layout (site/_tests/verbs/audit/audit-report.md:19). Chromium rendered hero, features, CTA and footer in order at 1024 px wide. The hero was centered and the three feature columns measured 298.656, 298.672 and 298.656 px.

Expected behavior comes from The audit verb defines the pattern and severity independently (references/verbs/audit.md:12). The target example supplies its own HTML and CSS (site/_tests/verbs/audit/input.html:16, site/_tests/verbs/audit/input.html:51, site/_tests/verbs/audit/input.html:123).

Retain the input and this finding as a manual negative example. The measured structure supports the diagnosis. The prior review separately documented incorrect report line citations and those still need independent verification.

History comparison — no finding. The November 26 retained-good-tests entry for site/_tests/verbs/audit/audit-report.md:19 identified the same structural keeper. Its hallmark-04 concerned the report’s source locations. This read independently checked the rendered structure.

Evidence classification — retained, positive control.

[site/_tests/verbs/audit/audit-report.md L19](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/audit-report.md#L19) [site/_tests/verbs/audit/input.html L16](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html#L16) [site/_tests/verbs/audit/input.html L51](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html#L51) [site/_tests/verbs/audit/input.html L123](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html#L123) [references/verbs/audit.md L12](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/verbs/audit.md#L12)

## Executed checks

**Baseline** — Exit 0 for the browser measurement on a loopback npm run serve. In the pinned row, 18 px/700 violet on white measured 4.234369:1. The printed checklist threshold accepts this text pair and the color guide rejects it. The script measures browser inputs to the manual decision.

```text
From the audit root, python3 evidence/public/hallmark/contrast.py sources/hallmark
```

**Control** — Exit 0. The large row rendered 14 pt as 18.6667 px at 4.234369:1. The guide and checklist both allow that pair. The small row rendered 17 px at the same ratio and both reject it.

```text
From the audit root, python3 evidence/public/hallmark/contrast.py sources/hallmark
```

**Fault** — Exit 0. The smaller row changed only the large control’s size to 18.5 px. The 4.234369:1 ratio stayed fixed. The color guide now requires 4.5:1 while the printed checklist still requires only 3:1.

```text
From the audit root, python3 evidence/public/hallmark/contrast.py sources/hallmark
```

**Allowed** — Exit 0. The darker row kept the original 18 px/700 button, changing only the foreground to #555. At 7.455178:1 the pair passes both rules.

```text
From the audit root, python3 evidence/public/hallmark/contrast.py sources/hallmark
```

**Control** — Exit 0. The pinned_structure entry records the independently rendered sequence, centered hero, three cards and near-identical column widths cited in the retained finding.

```text
From the audit root, python3 evidence/public/hallmark/contrast.py sources/hallmark
```

## Invariant owner and independent checks

The skill author owns the shared text-size categories in references/color.md:55 and the consumer at references/slop-test.md:120. State the bold cutoff once and refer to that definition from the handoff questions. Rendered font size, weight, foreground and effective background remain independent boundary checks because authoring tokens alone cannot determine the final pair.

## Proposed pull requests

### Create · Use the WCAG 14 pt bold cutoff in the handoff contrast checklist

Keep the correction with gates 46–47. The same 4.234:1 pair should fail at 18 px and 18.5 px bold and pass at 14 pt bold. Darkening the pair remains an allowed fix.

Open fork-internal PR #1 at df26a018f1939ed3ad2af8cf6a6ac66fd31a7fd8 shares references/slop-test.md. Its verified 30-file scope describes candidate gates 70–84, a regex detector, fixtures and scoring history. Its description disclaims a contrast engine and claims no correction to the existing 46–47 cutoff. A focused correction can be reviewed separately.

## Limits

- The observed browser values support a hand-applied judgment for one opaque text pair. No model was invoked, and no conclusion follows about how often a model would follow the checklist over the color guide.
- APCA, regular text, opacity, layered backgrounds, other viewport widths and the remainder of the 69-gate review were outside the sample. The original Nexus report covers an earlier 38-gate rubric.

## Tooling observation

The fixture transitions all CSS properties for 300 ms (site/_tests/verbs/audit/input.html:114). Immediately reading a style change produced unchanged values in every variant. Waiting for the browser’s actual transitions to finish exposed the intended size and color changes. This is a concrete reason to verify that a rendered control reached its requested state before interpreting its verdict.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/README.md) | `902f93f6ca36c3794d86b7811f072971383c2a60` |
| [package.json](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/package.json) | `95c5cdee089fb726c233edbfb35b2b6333e36dc5` |
| [SKILL.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/SKILL.md) | `3af4881de37b9d223582b76b437807e5e3d6167f` |
| [vercel.json](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/vercel.json) | `43dc9369c0b6ca5682d6c050c26684586e60b686` |
| [references/color.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/color.md) | `6bf19cab4e535456ee8c8f6f6f16fef58f653810` |
| [references/interaction-and-states.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/interaction-and-states.md) | `3b8a2a848befdc38f6d3c315adbf130d19db015f` |
| [references/slop-test.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/slop-test.md) | `4419a67c562c377ff282f2753134971f03fc248f` |
| [references/verbs/audit.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/references/verbs/audit.md) | `855ed5cf11985a34e94e1b6162f0f1dc64ec0da4` |
| [site/_tests/README.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/README.md) | `47fdea03cc422fcd07b9f96359b18394e7fa1eab` |
| [site/_tests/custom/README.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/custom/README.md) | `2724a24c9ae19aa7f6b89bbb800162eeed2a2b46` |
| [site/_tests/verbs/README.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/README.md) | `7b70cb17486b92694ea0ddd6ecaa00bdc3715723` |
| [site/_tests/verbs/audit/input.html](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/input.html) | `056a322d192dda45eb98133d4364c29472985fcd` |
| [site/_tests/verbs/audit/audit-report.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/audit-report.md) | `e85d5de6a77d9c2d124a51dc70072b76be2b7508` |
| [site/_tests/verbs/audit/notes.md](https://github.com/adewale/hallmark/blob/9aba10e518a4725dec7fca5e9638490b94aed292/site/_tests/verbs/audit/notes.md) | `42c9cdca71f765c01866870997c2bfbccd968e2c` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [contrast.py](../evidence/hallmark/contrast.py) | `f860d72bcdac94011b0a194cacc4de0d9128ea179fdd2ceeaba2effee5836003` |
| [observed.json](../evidence/hallmark/observed.json) | `95bf3b97a1b49669f19eba176d721eb32f27e63303d9fa047fa9ab6fd875b7ba` |

The GitHub snapshot returned no check-run records for the frozen commit.

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Anti-slop eval harness + candidate gates (fork-internal review)](https://github.com/adewale/hallmark/pull/1) | `references/slop-test.md` |
| [#2 Add eval-driven quality harness for Hallmark outputs](https://github.com/adewale/hallmark/pull/2) | `references/slop-test.md` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#1 Anti-slop eval harness + candidate gates (fork-internal review)](https://github.com/adewale/hallmark/pull/1) | 30 |
