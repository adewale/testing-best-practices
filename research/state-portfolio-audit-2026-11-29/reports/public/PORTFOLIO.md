# Public repository state audit

61 of 61 enrolled repositories have a source-reviewed report. 60 reports include a local execution of product code or a repository check. Reviewers recorded 654 specifically opened files. The coordinator validated their Git blob identities and 813 line citations, and reran selected evidence in 60 repositories.

Eligibility covered owned public repositories created or pushed on or after 29 November 2024 and older repositories with a pull request updated in that interval. The initial default-branch inventory was completed on 29 November 2026 at 07:16:51 UTC. The enrolled set includes 12 forks and 1 archived repositories. The snapshot captures default-branch implementation. Pull requests can change separately.

Each completed repository report came from its own Astra 6.2 reviewer at maximum reasoning effort. Reviewers selected ordinary entry points from the pinned tree, traced state ownership and recovery paths, and recorded which files and operations they inspected. Execution coverage varies by language, dependencies, and repository purpose. Search results and source counts alone cannot establish behavior.

## Evidence grades

| Grade | Records | Meaning |
|---|---:|---|
| Witnessed | 96 | A local run exercised pinned product code and observed the reported effect. Each report describes its trace and fixtures. |
| Candidate | 5 | A failure remains plausible. The code may establish the behavior while its intended contract is unclear, or the proposed production trace may still need a matching execution. |
| Improvement | 1 | An ownership or representation change would clarify an invariant. The review did not observe an incorrect product outcome. |
| None | 2 | The reviewer found no substantiated issue in the stated scope, or the repository only supplies static material. |

A record is one reported finding or a scoped no-finding entry. Shared implementations across forks can contribute similar records. The table counts records per repository across temporal protocols and data representations, including a few single-request parsing cases. Reviewers used the updated skill as it became available, including its worked examples. The sample favored stateful paths. Historical novelty, portfolio-wide defect prevalence and comparative skill performance require separate evidence. [Comparison with earlier high-priority results and related cases](earlier-evidence.md)

## What the failures have in common

| Ownership problem | Observed behavior and structural change | Independent check to retain |
|---|---|---|
| A queue forgets what an operation belongs to | Keyboardia replayed A’s tempo change on B’s socket. Tasche accepted two different article creates and two distinct field changes, then retained just one of each pair. Bind a queued event to its originating session or article and field. Define which operations can actually supersede one another. [Keyboardia](keyboardia.md) · [Tasche](tasche.md) | The receiving endpoint still validates inputs, and replay still needs acknowledgement. These checks protect the transport boundary. |
| A terminal status hides an unfinished effect | PDA marked a scheduled task done before publishing its completion card. A failed card write also suppressed the push and left restart with no pending delivery. Give the completed task and its outstanding effects separate durable states. [PDA](pda.md) | Browser permission, server device membership, and permission to deliver at send time have separate owners. A local enabled flag cannot establish all three. |
| A valid digest identifies bytes, while a writer also needs an identity | GeistFabrik’s older writer could remove the newer writer’s recovery material. Repeated suggestion content could make an uncommitted note look committed. In skill-eval-harness, a supported trace import rewrote sidecars without publishing a matching receipt. Associate journal actions with an attempt or generation, then publish the coherent files and receipt together. [GeistFabrik](geist_fabrik.md) · [Skill evaluation harness](skill-eval-harness.md) | Keep verification of actual bytes and inventories when reading persisted evidence. It correctly exposed the inconsistent generation. |
| Publication consists of multiple visible steps | A grader scheduled between two real renames saw missing output while the publisher eventually exited 0. Cfdoctor’s two successful invocations could mix one capture’s command evidence with the other capture’s on-disk contents. Give each attempt private staging and choose the public generation in one owning operation. [Reader schedule and model](../../evidence/public/skill-eval-harness/publication-model/README.md) · [Cfdoctor](cfdoctor.md) | Keep failure reporting, read-side integrity validation, and controls for interrupted writes. Atomic selection also requires a complete candidate generation. |
| Advancing a cursor or caching derived content discards information | Rayner advanced its step capture before a conflicting observation was repaired. Its export omitted a completed step. Trident kept an obsolete family table when publishing older data. Agentic Mermaid rejected two representable edits because a draft cached a label that the parser correctly derived from changed facts. Commit a complete capture together, own the output inventory, and derive labels from their current inputs. [Rayner](rayner.md) · [Trident](trident.md) · [Agentic Mermaid](agentic-mermaid.md) | Preserve semantic save/reparse comparison, independent observation validation, and checks that all published links resolve to the selected generation. |
| A boundary collapses two meanings into the same value | Good Repo scored a failed read of a known README like a repository with no README. Good README lost the distinction between a quoted obsolete command and the suggested replacement under nested Markdown fences. Preserve unavailable and absent evidence as distinct states, and retain delimiter context until the matching fence closes. [Good Repo](good-repo.md) · [Good README](good-readme.md) | Check failure status at the subprocess boundary, and exercise the actual graded document. An internal enum cannot recover context discarded by an input adapter. |
| States with the same flag have different transition authorities | Planet CF’s recovery scheduler reactivated a healthy feed that an administrator had deliberately disabled. A failure-suspended feed legitimately qualified for recovery. Distinguish manual disablement from failure suspension and let each transition record its cause. [Planet CF](planet_cf.md) | Keep real provider-failure handling and the independent permission check for administrative changes. |
| A receipt belongs to one generation or operation | In Sunrise, a late queue completion credited the newer scan. In Bobbin, the consumer acknowledged a prior receipt after the underlying chunk changed, leaving the new version unenriched. Carry immutable operation identity plus source version into the consumer and account for the outcome against that generation. [Sunrise](sunrise.md) · [Bobbin](bobbin.md) | Actual broker acknowledgement and durable handoff are external effects. A local success flag cannot certify an unsuccessful dead-letter transfer. |
| A comparison admits incompatible measurements | Anti Slop Writing’s actual improvement gate accepted a difference of 0.1667 with p = 0.0078 from identical judgment bytes because the two arms used different scoring modes. Both matched-mode controls measured zero and rejected. Give a comparable pair one scoring contract, sample identity and outcome definition at admission. [Anti Slop Writing](anti-slop-writing.md) | Preserve checks on the underlying judgment and the statistical controls. The observed defect says nothing about the program’s historical studies. |
| A terminal result and its associated work have different clocks | Print with Poppy published success with an expired payment link. After another deadline, the failed operation still had a pending job that ran again. Demoscene marked an owner queued before the broker accepted the work and then suppressed the next attempt. Represent a pending handoff or manual-review outcome explicitly, and give one operation responsibility for publishing its local status. [Print with Poppy](print-with-poppy.md) · [Demoscene](demoscene.md) | Keep the payment handler’s own expiry check and the broker’s acknowledgement of delivery. A new link can expire after publication, and local persistence alone cannot certify handoff. |
| One report combines two versions of its input | Claude History Explorer counted a session, reopened the live file, then attached its newer fingerprint to the earlier count. Stable-before and stable-after controls each produced coherent output. Compute both fields from the same parsed session. [History Explorer](claude-history-explorer.md) | Reopening a file can be appropriate for independent current-state verification when the contract specifies it. Each field of this published row describes a single observation. |
| An input handler can reenter an unfinished transition | A synchronous progress listener in Garten sought to the end. Both the listener and the suspended original animation frame then announced completion. Deferring the same seek by one microtask produced one announcement. Make completion an operation that can succeed once for a given playback generation. [Garten](garten.md) | Keep independent validation of the requested time and the browser’s reduced-motion preference. |

The profile repository contains a single static README. The starter template’s build scripts already stopped their dependent command after a failed build. The reviewers documented those boundaries without proposing a new state abstraction. [Profile repository](adewale.md) · [Starter template](next-starter-template.md)

## Bounded models and production traces

| Protocol | What the actual code did | What Everystate checked |
|---|---|---|
| Keyboardia session replay | The same pending edit was sent on A’s reconnect and B’s replacement socket in two local production-client runs. | Both five-step traces matched the current model. A session-scoped proposed queue preserved the legal reconnect and rejected the cross-session trace, with 22 reachable model states. [Model, recordings and limits](../../evidence/public/keyboardia/model/README.md) |
| Skill evaluation harness publication | The writer completed successfully in both schedules. A reader between the two real renames saw missing output. The outside-window control saw a passing answer before and after. | The two-step model matched the six recorded observations and violated its reader invariant at depth 3. The proposed atomic-selection model covered five reachable states and matched the outside-window control. [Model and recordings](../../evidence/public/skill-eval-harness/publication-model/README.md) |
| Cfdoctor snapshot ownership | Two ordinary local CLI writers both succeeded. The selected manifest described A’s command digest while the actual file belonged to B. | The bounded two-writer model violated the publication invariant at depth 8. Exclusive marker creation preserved it across 22 reachable states in the proposed model. [Real CLI replay](cfdoctor.md) · [Model](../../evidence/public/cfdoctor/Snapshot.tla) |

These models describe selected protocols. Each public report identifies the actual observation and the fixtures or runtime boundary used to obtain it. A proposed representation that passes a bounded model still needs an implementation and a regression check.

## Follow-up source revisions

Two findings on the frozen default branch of testing-best-practices concern a failed judge admitted as final and same-second result directories. The separate working-tree review found three additional problems in the candidate’s input collection, numeric comparison, and fixture calibration. The revised runner and checker passed focused controls for all five mechanisms. That verification used real local CLIs and deterministic judge subprocesses. [Default branch](testing-best-practices.md) · [Candidate review](testing-best-practices-candidate.md) · [Independent repair controls](../../evidence/public/testing-best-practices/candidate/followup/independent-results.md) · [Testing-best-practices PR 41](https://github.com/adewale/testing-best-practices/pull/41)

The GitGraph edit finding also reproduced on `927b907`, a newer Agentic Mermaid main revision reached during the audit. Its two operation failures are counted as one underlying cached-label finding. The earlier seven-item Mermaid repair and upstream PR 626 investigate different code paths. [GitGraph evidence](agentic-mermaid.md) · [Upstream PR 626](https://github.com/adewale/agentic-mermaid/pull/626)

Sunrise and Sunrise Deploy share 349 files with identical paths and bytes. Their pinned scanner implementations differ. The four records concern partial-page retrieval, per-run work attribution, invitation reconciliation, and queue IDs for existing rows. Keep the two traces and their separate commit references when triaging work across the projects. [Sunrise](sunrise.md) · [Sunrise Deploy](sunrise-deploy.md)

## Repository reports

| Repository | Files opened | Local checks | Findings |
|---|---:|---:|---|
| [adewale](adewale.md) | 1 | No | **None** The profile README contains links and owns no runtime state |
| [agentic-mermaid](agentic-mermaid.md) | 12 | Yes | **Witnessed** Stale generated cherry-pick messages cause valid GitGraph edits to be rejected |
| [aha](aha.md) | 7 | Yes | **Witnessed** A stdio call after child exit remains pending<br>**Witnessed** An initial connection refusal persists after the HTTP dashboard starts |
| [anti-slop-writing](anti-slop-writing.md) | 8 | Yes | **Witnessed** Joining different scoring modes makes identical judgments pass the improvement gate |
| [atlas](atlas.md) | 6 | Yes | **Witnessed** Releasing a temperature drag begun on a landmark resets it to the starting landmark |
| [audit-skill](audit-skill.md) | 12 | Yes | **Witnessed** An explicit Blocking verdict passes the Minor case<br>**Witnessed** The skipped-test case awards detection credit for a verdict alone |
| [awesome-claude-skills](awesome-claude-skills.md) | 7 | Yes | **Witnessed** A failed rebuild replaces the last complete ZIP<br>**Witnessed** A successful build packages the ZIP it is creating |
| [bobbin](bobbin.md) | 25 | Yes | **Witnessed** A completed queue receipt suppresses re-enrichment of a backfilled chunk<br>**Witnessed** Rejected dead-letter forwarding still acknowledges the original delivery |
| [cf-advisor-skill](cf-advisor-skill.md) | 4 | Yes | **Candidate** The chat example loses a joined sender's name and leave event across hibernation |
| [cf-workers-design-system](cf-workers-design-system.md) | 11 | Yes | **Witnessed** The homepage selects Markdown even when the client gives it zero quality and accepts HTML<br>**Candidate** Overriding the canonical site URL leaves generated installation links on the original host |
| [cfboundary](cfboundary.md) | 11 | Yes | **Witnessed** An exited CPython runtime patch retains its caller's converter<br>**Witnessed** Example preparation reports success with an empty binding ID |
| [cfdoctor](cfdoctor.md) | 5 | Yes | **Witnessed** Overlapping Pages snapshots can publish conflicting hashes for one deployment list |
| [claude-history-explorer](claude-history-explorer.md) | 11 | Yes | **Witnessed** New-project timeline date depends on session file modification order<br>**Witnessed** An append between reads mixes a one-message count with a two-message fingerprint |
| [demoscene](demoscene.md) | 15 | Yes | **Witnessed** A rejected owner queue send leaves a queued job that suppresses dispatch on the next daily run |
| [embed.oshineye.dev](embed.oshineye.dev.md) | 14 | Yes | **Witnessed** A one-repository refresh removes its untouched sibling from the generated registry<br>**Witnessed** An unavailable manifest becomes a reusable exclusion after the service recovers |
| [fibonacci_durable_object](fibonacci_durable_object.md) | 6 | Yes | **Witnessed** The shared Fibonacci counter loses precision on visit 77 and returns null on visit 1475<br>**Witnessed** A missing Leaflet script overwrites a successfully loaded visit with a data failure |
| [flux-search](flux-search.md) | 7 | Yes | **Witnessed** Resubmitting the same query on page two changes the URL to page one while displaying page two |
| [garten](garten.md) | 13 | Yes | **Witnessed** Changing opacity removes the completed reduced-motion garden's plants<br>**Witnessed** One seek from a progress listener publishes completion twice |
| [geist_fabrik](geist_fabrik.md) | 9 | Yes | **Witnessed** A committed writer can delete a newer writer’s recovery files and leave the journal inconsistent with SQLite<br>**Witnessed** Identical suggestion rows cause crash recovery to discard a backed-up journal annotation |
| [good-pr](good-pr.md) | 6 | Yes | **Witnessed** A commit during readiness checking can suppress the UI evidence requirement<br>**Witnessed** An escaped backtick hides a subsequent screenshot from the visual-evidence linter |
| [good-readme](good-readme.md) | 13 | Yes | **Witnessed** A nested quote makes the README grader reject a correct CLI fix |
| [good-repo](good-repo.md) | 8 | Yes | **Witnessed** A failed README read lowers the rating and recommends adding an existing file<br>**Witnessed** An owner with zero public repositories gets a traceback and no report |
| [guardrails-skill](guardrails-skill.md) | 14 | Yes | **Witnessed** Reversing the required actions keeps the full score<br>**Witnessed** A supported decision heading loses a point |
| [hallmark](hallmark.md) | 12 | Yes | **Witnessed** Two T presses during a pending view transition can persist only one theme change<br>**Witnessed** An unknown theme link can leave a fresh page without its hero, footer or working picker<br>**Improvement** Project history can omit navigation and footer choices required by the next page build |
| [keyboardia](keyboardia.md) | 9 | Yes | **Witnessed** Reconnect queue sends a tempo edit from the previous session to the new session<br>**Witnessed** New and Remix reject a failed destination load after switching the active ID |
| [lempicka](lempicka.md) | 8 | Yes | **Witnessed** An earlier upload can replace the current result and download<br>**Witnessed** Two successful transforms can leave only one gallery entry |
| [livecore](livecore.md) | 8 | Yes | **Candidate** A failed replacement leaves a partial core at the path of the previous complete core |
| [MaintainerBot](MaintainerBot.md) | 11 | Yes | **Witnessed** A transient file-listing error leaves a false missing-README recommendation in the published report<br>**Witnessed** An archived run’s project reference resolves to a later build after the project changes |
| [next-starter-template](next-starter-template.md) | 10 | Yes | **None** No application-owned visitor state or build-order defect found in the inspected paths |
| [olsen](olsen.md) | 13 | Yes | **Witnessed** Clicking Unknown in the Timeline keeps the dated photos in the grid<br>**Witnessed** Directly opening the undated-photo view hides the entire facet rail |
| [oshineye-dev](oshineye-dev.md) | 14 | Yes | **Witnessed** Rayner’s build instructions retain the previous catalog requirements |
| [pda](pda.md) | 17 | Yes | **Witnessed** Notifications can show on for a device absent from the agent's delivery list<br>**Witnessed** A completion-card write failure suppresses the scheduled task's device notification and retries |
| [pi-comfort](pi-comfort.md) | 7 | Yes | **Witnessed** A shorter fence closes the enclosing code block and renders literal code as a heading<br>**Candidate** An image-only user message can give its reply to the preceding prompt |
| [pi-dynamic-workflows](pi-dynamic-workflows.md) | 14 | Yes | **Witnessed** A pipeline emits progress after the workflow tool returns a completed result<br>**Witnessed** A queued agent starts after the library token budget is exhausted |
| [planet_cf](planet_cf.md) | 12 | Yes | **Witnessed** Hourly recovery re-enables a healthy feed an administrator disabled |
| [print-with-poppy](print-with-poppy.md) | 15 | Yes | **Witnessed** A delayed demo checkout succeeds with an unusable payment link<br>**Witnessed** A checkout closed for operator review stays in the retry queue |
| [python-workers-examples](python-workers-examples.md) | 12 | Yes | **Witnessed** Changing chat rooms creates two subscriptions to the new room and duplicates displayed messages<br>**Witnessed** A second firehose status poll during connection setup starts another subscription whose predecessor can abort the object |
| [python-workers-issues](python-workers-issues.md) | 6 | Yes | **Witnessed** A generic setup outage produces a green confirmed issue<br>**Witnessed** An isolated strict XPASS loses the repository's maintenance summary |
| [python-workers-skill](python-workers-skill.md) | 11 | Yes | **Witnessed** Same-day edits and later merge resolutions can retain a verified freshness verdict<br>**Witnessed** The installed queue example stops the batch before forwarding a permanently failed message |
| [pythonbyexample](pythonbyexample.md) | 10 | Yes | **Witnessed** Reset leaves the running message visible after cancelling a pending example run |
| [rayner](rayner.md) | 9 | Yes | **Witnessed** Correcting a failed step capture and retrying silently drops the completed step and its evidence from the project trace |
| [rogue_planet](rogue_planet.md) | 15 | Yes | **Witnessed** Committing an ETag before all entries are stored suppresses recovery after a partial write<br>**Witnessed** Failed template execution truncates the previously published index |
| [skill-eval-harness](skill-eval-harness.md) | 13 | Yes | **Witnessed** Importing a committed run's own trace makes its passing answer an infrastructure failure<br>**Witnessed** An interrupted rerun hides both complete generations from the grader |
| [skill_scanner](skill_scanner.md) | 7 | Yes | **Witnessed** Automatic discovery counts the same local skill twice when run from the account home<br>**Witnessed** The JSON inventory records a missing explicit directory as successfully scanned |
| [skills](skills.md) | 12 | Yes | **Candidate** The published batch-alarm example loses accepted items across instance recreation |
| [slide-maker](slide-maker.md) | 6 | Yes | **Witnessed** Distinct personal and generated decks can publish to the same path and pass verification twice<br>**Witnessed** The default verifier skips a uniquely named deck built through DECKS_DIR |
| [small-app-gardener](small-app-gardener.md) | 11 | Yes | **Witnessed** A detail-page outage removes a previously listed app<br>**Witnessed** A metadata outage publishes zero counts and lowers scores |
| [sunrise](sunrise.md) | 17 | Yes | **Witnessed** A cached second page drops an update from the first page<br>**Witnessed** A later scan takes credit for an earlier scan's queue delivery |
| [sunrise-deploy](sunrise-deploy.md) | 18 | Yes | **Witnessed** A mixed 304/200 refresh resolves an outstanding repository invitation<br>**Witnessed** A repeated candidate is acknowledged under a UUID absent from D1 |
| [swiss-poster-skill](swiss-poster-skill.md) | 12 | Yes | **Witnessed** Repeated critical roles overwrite earlier per-element pixel evidence in the benchmark verdict<br>**Witnessed** Turning reduced motion off after initial page load leaves demo content invisible |
| [tasche](tasche.md) | 12 | Yes | **Witnessed** Offline coalescing drops independent article saves and partial updates<br>**Witnessed** An offline Save audio loses its audio-generation option |
| [testing-best-practices](testing-best-practices.md) | 11 | Yes | **Witnessed** A failed judge process can publish a final passing grade<br>**Witnessed** Two evaluations in the same second overwrite the first result location |
| [tonejs-skill](tonejs-skill.md) | 15 | Yes | **Witnessed** Rerunning the browser probes reports false drift after the delay probe leaves an offline context active<br>**Witnessed** The workflow probe command reports success when the probe runner exits with a startup error<br>**Witnessed** Documentation fallback reports a different installed release as the requested version |
| [trident](trident.md) | 10 | Yes | **Witnessed** Snapshot regeneration and verification retain an obsolete DaveBench family table for a historical collection |
| [vaders](vaders.md) | 10 | Yes | **Witnessed** Restoring the reveal checkpoint drops all 55 aliens and clears an unplayed wave |
| [visivotab](visivotab.md) | 4 | Yes | **Witnessed** A new tab opened before cache publication stays blank after a successful reply<br>**Witnessed** Cache rotation retains one additional background image element per eviction |
| [web2kindle](web2kindle.md) | 14 | Yes | **Witnessed** Workflow completes after the provider refuses the email request<br>**Witnessed** An older successful submission overwrites a newer form rejection |
| [who-to-bother-at-on-x](who-to-bother-at-on-x.md) | 11 | Yes | **Witnessed** An unfinished JSON edit leaves submit enabled and sends the previous company draft<br>**Witnessed** A validated company whose filename contains schema disappears from sitemap, directory API and company page |
| [wwwoshineye](wwwoshineye.md) | 10 | Yes | **Witnessed** Search stays at Loading after its provider script fails |
| [xampler](xampler.md) | 13 | Yes | **Witnessed** Overlapping demo starts persist two copies of every timeline step<br>**Witnessed** Refresh reports the demo complete before any start and after an interrupted replacement |
| [yaket](yaket.md) | 10 | Yes | **Witnessed** Explicit stopwords from a generator apply only to the first language in a batch or stream |

## Later default-branch check

The final repository listing at 08:42:37 UTC identified 1 enrolled default-branch revisions that moved. Each report remains tied to its original commit. Any additional replay at a newer commit is identified within the report. [Head comparison](head-refresh.json)

| Repository | Audited revision | Later observed revision |
|---|---|---|
| agentic-mermaid | [a772f35a](https://github.com/adewale/agentic-mermaid/commit/a772f35aeede5fd5bf96daf01bf4454348886025) | [927b907d](https://github.com/adewale/agentic-mermaid/commit/927b907d79325d8db5b6b892f51fd7b3fd7c94d6) |

## Exclusions

25 older repositories had no qualifying creation, push, or pull-request update. The scope check used each repository’s most recently updated pull request across states.

| Repository | Last push | Latest PR update |
|---|---|---|
| [acnpov](https://github.com/adewale/acnpov) | 2013-07-07T12:52:52Z | No PR recorded |
| [adewale.github.io](https://github.com/adewale/adewale.github.io) | 2015-07-08T20:09:43Z | No PR recorded |
| [amp-by-example](https://github.com/adewale/amp-by-example) | 2016-03-11T03:34:13Z | No PR recorded |
| [amphtml](https://github.com/adewale/amphtml) | 2016-01-13T18:37:24Z | No PR recorded |
| [AxmlParserPY](https://github.com/adewale/AxmlParserPY) | 2015-08-14T14:03:32Z | No PR recorded |
| [Buzz-Chat-Bot](https://github.com/adewale/Buzz-Chat-Bot) | 2010-12-22T18:19:55Z | 2014-06-26T10:12:24Z |
| [buzzsearchengine](https://github.com/adewale/buzzsearchengine) | 2011-01-23T21:32:02Z | 2010-11-22T21:33:14Z |
| [BuzzWatching](https://github.com/adewale/BuzzWatching) | 2010-07-05T23:06:23Z | No PR recorded |
| [codekata](https://github.com/adewale/codekata) | 2010-10-28T17:26:16Z | No PR recorded |
| [cq-challenge-markup](https://github.com/adewale/cq-challenge-markup) | 2011-12-11T23:48:53Z | No PR recorded |
| [dotfiles](https://github.com/adewale/dotfiles) | 2012-01-25T23:01:57Z | No PR recorded |
| [feedvalidator](https://github.com/adewale/feedvalidator) | 2010-06-21T06:24:59Z | No PR recorded |
| [gae-contactswhovefaved](https://github.com/adewale/gae-contactswhovefaved) | 2010-02-07T17:33:38Z | No PR recorded |
| [gaetestbed](https://github.com/adewale/gaetestbed) | 2010-06-06T18:10:34Z | No PR recorded |
| [grpc-common](https://github.com/adewale/grpc-common) | 2015-02-27T18:04:35Z | No PR recorded |
| [grpc-java](https://github.com/adewale/grpc-java) | 2015-03-03T00:20:17Z | No PR recorded |
| [oauthstarter](https://github.com/adewale/oauthstarter) | 2011-01-13T18:51:38Z | No PR recorded |
| [oembed](https://github.com/adewale/oembed) | 2010-10-04T00:04:04Z | No PR recorded |
| [par](https://github.com/adewale/par) | 2015-06-13T21:36:52Z | No PR recorded |
| [qc](https://github.com/adewale/qc) | 2012-06-07T09:46:52Z | No PR recorded |
| [scna-randori](https://github.com/adewale/scna-randori) | 2010-10-17T01:17:00Z | No PR recorded |
| [speakerconf.github.io](https://github.com/adewale/speakerconf.github.io) | 2014-01-05T20:03:29Z | No PR recorded |
| [streamer](https://github.com/adewale/streamer) | 2011-02-06T13:55:27Z | No PR recorded |
| [tools](https://github.com/adewale/tools) | 2011-02-16T09:32:46Z | No PR recorded |
| [venus](https://github.com/adewale/venus) | 2011-10-07T21:17:47Z | No PR recorded |
