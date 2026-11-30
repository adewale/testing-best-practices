# adewale/skills

The frozen main branch publishes Cloudflare’s skill guides and contains zero commits unique to the fork. A local SQLite replay confirmed an inherited example accepts two copies of the first item after the caller submitted two different items. The November 26 audit identified this same weakness. No fork PR is proposed.

Frozen default branch `main` at [`d3113039790f`](https://github.com/adewale/skills/tree/d3113039790f64e052ff80f351190da65e9b7510).

## Reviewed scope

The complete tree contains 353 blobs, including 344 Markdown documents and nine skill entry points. The sample covers both plugin marketplaces, the two testing guides and the storage batch example. The March 3 main commit predates the fork’s March 27 creation and is 325 commits behind upstream ff191de7d903, with the fork SHA as merge base. Eight other fork branch tips exist. One supplied upstream PR #39, which touched the Cloudflare skill index and Dynamic Workers guide and closed unmerged. The frozen inventory recorded zero open or closed PRs targeting the fork.

**Fork distribution and checks** — README.md:14, README.md:20 and README.md:27 direct installations to cloudflare/skills. Both marketplace entries register the root plugin under Cloudflare ownership at .claude-plugin/marketplace.json:5 and .cursor-plugin/marketplace.json:4. Neither a native test runner nor a workflow appears in the pinned tree.

GitHub returned zero exact-SHA checks, zero exact-SHA workflow runs and zero recent main workflow runs for the fork. The parent comparison and upstream PR evidence are in receipts.json.

**Downstream Workers examples** — The Durable Objects skill directs readers to its test guide at skills/durable-objects/SKILL.md:35. That guide shows npx vitest run at skills/durable-objects/references/testing.md:254. The storage guide documents an application-supplied Wrangler configuration and Vitest dependencies at skills/cloudflare/references/do-storage/testing.md:14 and skills/cloudflare/references/do-storage/testing.md:20.

Only the final SQL count and equality in the batch example ran locally, against four seeded in-memory SQLite databases. The fork supplies no configured Workers project to run the complete example.

## Findings and retained proof

### The batch example accepts a duplicate in place of a submitted item

After the alarm, both submitted items must be present with their original multiplicities. Either storage order is permissible.

The example counts rows at skills/cloudflare/references/do-storage/testing.md:85 and expects two at skills/cloudflare/references/do-storage/testing.md:87. SQLite accepted the original pair, its reverse and [item1, item1]. It rejected the one-row control. Only the duplicate pair passed with a different multiset from the submissions.

Expected behavior comes from the two different addItem arguments at skills/cloudflare/references/do-storage/testing.md:75 and the per-item insert at skills/cloudflare/references/do-storage/patterns.md:88. The storage index sends readers to the test example at skills/cloudflare/references/do-storage/README.md:61.

Keep the real storage read and order freedom. A reader maintaining this example can assert the stored item multiset against the submitted literals. The fork’s default branch carries the upstream snapshot, and the exact guide path is absent from upstream ff191de7d903. The evidence supports no fork PR.

History comparison — known replay. November 26 skills-02 substituted an unrelated item. This run substituted a second copy of the first item and freshly reproduced the same count-only weakness. The November 23 catalogue found zero PRs targeting the fork.

Evidence classification — witnessed, missed fault, positive control.

[skills/cloudflare/references/do-storage/patterns.md L88](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/patterns.md#L88) [skills/cloudflare/references/do-storage/testing.md L75](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/testing.md#L75) [skills/cloudflare/references/do-storage/testing.md L85](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/testing.md#L85) [skills/cloudflare/references/do-storage/testing.md L87](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/testing.md#L87) [skills/cloudflare/references/do-storage/README.md L61](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/README.md#L61)

### The sibling guide checks two named counters independently

A counter incremented twice should read two while a different counter incremented once should read one.

The example reads both stubs and expects 2 and 1 respectively at skills/durable-objects/references/testing.md:73 and skills/durable-objects/references/testing.md:74. The assertions express per-instance isolation. This observation comes from reading the guide.

Expected behavior comes from the two distinct names and three increments in skills/durable-objects/references/testing.md:65.

Retain both reads and their different expected values in the published example.

History comparison — no finding. The November 26 report also retained the example in its “isolates different instances” section.

Evidence classification — retained.

[skills/durable-objects/references/testing.md L65](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/durable-objects/references/testing.md#L65) [skills/durable-objects/references/testing.md L73](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/durable-objects/references/testing.md#L73) [skills/durable-objects/references/testing.md L74](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/durable-objects/references/testing.md#L74)

## Executed checks

**Baseline** — Exit 0. The published count was 2 for [item1, item2], and the stored multiset matched the submissions.

```text
python3 evidence/public/skills/batch_rows.py sources/skills baseline
```

**Fault** — Exit 0. [item1, item1] still yielded 2. An independent comparison with the submitted literals identified the missing item2.

```text
python3 evidence/public/skills/batch_rows.py sources/skills fault
```

**Allowed** — Exit 0. [item2, item1] yielded 2 and preserved the submitted multiset.

```text
python3 evidence/public/skills/batch_rows.py sources/skills allowed
```

**Control** — Exit 1. One stored item yielded 1 against the example’s expected 2.

```text
python3 evidence/public/skills/batch_rows.py sources/skills control
```

## Invariant owner and independent checks

In the published BatchProcessor, addItem accepts items into an instance array and schedules delivery at skills/cloudflare/references/do-storage/patterns.md:81. The alarm copies and clears the array before inserting values at skills/cloudflare/references/do-storage/patterns.md:85. An implementation that must survive a restart can persist the pending item before acknowledging acceptance and consume it on delivery. Reading the stored item values still checks the independent delivery contract.

## Limits

- This replay exercised the example’s SQL assertion. Workers runtime behavior, client installation, external services and other branch content were outside the sample.
- November 26 skills-01 and skills-03 reported helper-call arity and a concurrent-result assertion at this same revision. The November 29 “The batch-alarm example loses accepted work on restart” report exercised instance recreation. Those three results remain historical and were not rerun here. Absence of the old guide path at the newer upstream SHA establishes no conclusion about equivalent guidance elsewhere.

## Tooling observation

Comparing the fork and parent at immutable SHAs settled ownership here. Counting PRs against the fork alone would also have missed its side branch’s closed contribution to the parent.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/README.md) | `7ec8f24d386fc87667a2bebf3317b85634a4e71b` |
| [.claude-plugin/marketplace.json](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/.claude-plugin/marketplace.json) | `f62bbd50d9ddd14cf4ab73bbd78b5477edc4c6bf` |
| [.claude-plugin/plugin.json](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/.claude-plugin/plugin.json) | `9e4a69d105a9b00d2cc8fbe4fb2af4cb23a8de26` |
| [.cursor-plugin/marketplace.json](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/.cursor-plugin/marketplace.json) | `0ad5b949bd25ca17ff247edb27d7f13ab61eb669` |
| [.cursor-plugin/plugin.json](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/.cursor-plugin/plugin.json) | `cf40c555507fd457c4e90c6a5521a5ac38596f8c` |
| [skills/durable-objects/SKILL.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/durable-objects/SKILL.md) | `b595f1c2182f3b7d6f944d7ba0ac59667fba78aa` |
| [skills/durable-objects/references/testing.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/durable-objects/references/testing.md) | `c4fb7e9491173760117e2bce01431bb88fa7cdbe` |
| [skills/cloudflare/references/do-storage/README.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/README.md) | `426d2c45075ef785256b4b2a47aea7c0a74b763e` |
| [skills/cloudflare/references/do-storage/patterns.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/patterns.md) | `73bca6f9eb5efc4735a6fb5fae1862e19581ac60` |
| [skills/cloudflare/references/do-storage/testing.md](https://github.com/adewale/skills/blob/d3113039790f64e052ff80f351190da65e9b7510/skills/cloudflare/references/do-storage/testing.md) | `d348d87372b8e7337356586721d3469f2059a6e5` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [batch_rows.py](../evidence/skills/batch_rows.py) | `b2dfc4ceaa3fcebcf134cc2205eb41b433d59c0923b53e6f618705d67fd74e77` |
| [receipts.json](../evidence/skills/receipts.json) | `a62c0e247a445ef94224fea4231025367b2140d1b95aa1e7b5fb9241bad74f4d` |

The GitHub snapshot returned no check-run records for the frozen commit.
