# adewale/python-workers-examples

The shipped FastAPI app greeted both Dominik and Ada correctly. Its pytest case stayed green when the handler always greeted Dominik and failed when valid JSON gained one space. The fork maintains this integration harness and has an exact-revision green CI job. One test-only change can address both results.

Frozen default branch `main` at [`462a5913e17b`](https://github.com/adewale/python-workers-examples/tree/462a5913e17bcfaa2614d7022a8e4766462652ee).

## Reviewed scope

The complete tree contains 116 tracked files and 15 numbered examples. Native pytest collection selected ten cases in tests/test_examples.py. I read that module and its fixture, traced the FastAPI Worker and calibrated one case, test_03_fastapi. README.md:7 identifies Cloudflare's upstream project. The fork is active in this owner’s history: LESSONS_LEARNED.md:11 identifies its merged runtime and harness repair, and LESSONS_LEARNED.md:23 documents its request-time FastAPI import. The fork had four historical PRs and no open PRs at the freeze.

**Workers runtime integration** — .github/workflows/ci.yml:5 selects main pushes and PRs to main. The test job uses Python 3.13, prepares pywrangler, runs uv run pytest -vv, then Ruff. tests/conftest.py:36 launches a local Worker with per-test storage.

The exact-SHA test job succeeded on November 5, run 42037744291, job 127280198748. The latest cached main run was scheduled Semgrep on November 30, run 46369622450, on the same SHA. Local collection found ten cases. An unchanged offline attempt at the selected Workers case stopped at fixture setup because pywrangler was unavailable. https://github.com/adewale/python-workers-examples/actions/runs/42037744291/job/127280198748

**FastAPI HTTP behavior on loopback** — The original pytest function and fixture ran with the pywrangler launcher replaced by Uvicorn serving the actual FastAPI/Jinja2 app. The host supplied the MESSAGE value from 03-fastapi/wrangler.jsonc:11.

The pinned source passed the repository case and a separate two-name HTTP control. The local run exercises Python route handling, HTTP requests and JSON serialization. The Workers ASGI bridge and request-time initialization are covered separately by the repository's runtime entry point.

## Findings and retained proof

### A handler that always greets Dominik passes the FastAPI case

GET /hi/{name} returns a successful application/json response whose greeting contains the supplied path name.

tests/test_examples.py:34 sends one greeting request. In a scratch copy of 03-fastapi/src/app.py:18, fixing the template argument to Dominik left the unmodified pytest case green. A second ordinary request to /hi/Ada returned HTTP 200 and Hello, Dominik! with the correct media type. The two-name control failed on Ada. Both names passed against the shipped handler.

Expected behavior comes from The root message advertises /hi/<name> at 03-fastapi/src/app.py:12. tests/test_examples.py:36 specifies the greeting format for Dominik and 03-fastapi/src/app.py:5 defines the named Jinja template. The independent control used written literals for both Dominik and Ada.

Exercise a second distinct name in the existing integration case and check the decoded message for each. Retain the status and media-type checks at tests/test_examples.py:35 and tests/test_examples.py:37 and the runtime startup path at 03-fastapi/src/worker.py:5.

History comparison — related mechanism. November 26 python-workers-examples-05 used a wrong greeting that the single Dominik assertion rejected. A handler that returns exactly that fixture’s greeting for every input exposes a different outcome. The November 23 catalogue’s merged #2 repaired request-time startup, workflow completion and fixture isolation. Merged #3 documented other examples’ coverage. November 29’s two WebSocket findings concern different owners.

Evidence classification — witnessed, missed fault.

[tests/test_examples.py L36](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/test_examples.py#L36) [tests/test_examples.py L34](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/test_examples.py#L34) [03-fastapi/src/app.py L12](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/app.py#L12) [03-fastapi/src/app.py L5](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/app.py#L5) [03-fastapi/src/app.py L18](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/app.py#L18)

### One space in valid greeting JSON fails the text assertion

A successful application/json greeting retains its meaning when a JSON serializer includes whitespace after the member separator.

With only the greeting route returning JSON encoded with one space after the colon, tests/test_examples.py:36 failed on its exact response.text comparison. Both names still decoded to their expected messages with HTTP 200 and application/json. The compact baseline passed both checks.

Expected behavior comes from 03-fastapi/src/app.py:19 returns a mapping. tests/test_examples.py:37 requires application/json. JSON grammar permits whitespace around structural characters (RFC 8259 §2).

Compare the decoded greeting while retaining the expected message, HTTP status, content type and existing Worker startup coverage.

History comparison — known replay. November 26 python-workers-examples-05 recorded the same raw-text comparison rejecting equivalent JSON at the first route and separately tested /env status. This replay changed only the greeting serializer and witnessed the assertion at line 36. Merged #2 and #3 in the November 23 catalogue did not repair JSON comparison.

Evidence classification — witnessed, rejected allowed change.

[tests/test_examples.py L36](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/test_examples.py#L36) [tests/test_examples.py L37](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/test_examples.py#L37) [03-fastapi/src/app.py L19](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/app.py#L19)

## Executed checks

**Baseline** — Native pytest discovery collected all 10 cases in the pinned test module, exit 0.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py baseline collect
```

**Baseline** — The unmodified dev_server fixture attempted the example offline with dependency installation disabled. uv reported ‘Failed to spawn: pywrangler’. Pytest stopped during setup, exit 1. No HTTP assertion ran.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py baseline workerd
```

**Baseline** — The shipped app passed the unmodified test_03_fastapi assertions across its three routes through the reduced loopback launcher, 1 passed, exit 0.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py baseline repository
```

**Control** — /hi/Dominik and /hi/Ada returned HTTP 200, application/json and the two expected greetings, exit 0.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py baseline semantic
```

**Fault** — The handler used the sample name for every greeting. The unmodified pytest case still reported 1 passed, exit 0.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py fixed-name repository
```

**Control** — The separate HTTP check rejected Hello, Dominik! for /hi/Ada. HTTP status and media type still matched, exit 1.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py fixed-name semantic
```

**Allowed** — The existing case failed at tests/test_examples.py:36 on a single added JSON space, 1 failed, exit 1.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py json-space repository
```

**Control** — The parsed two-name check accepted the same formatted responses, exit 0.

```text
python3 -B evidence/public/python-workers-examples/fastapi_control.py json-space semantic
```

## Invariant owner and independent checks

FastAPI supplies the string path parameter and say_hi at 03-fastapi/src/app.py:17 owns template rendering. A string type permits both the incoming name and a hard-coded name. The HTTP check supplies independent evidence that the path value reached the response. The repository's Workers launcher separately exercises the bridge and initialization on a request.

## Proposed pull requests

### Create · Check FastAPI greetings as decoded JSON for two names

Keep the fork’s existing test_03_fastapi, runtime fixture, root route, environment-binding check, status checks and media types. Add a second distinct greeting and assert the expected message in parsed JSON. A fixed sample name should fail and both compact and spaced JSON should pass. The fork previously maintained this example’s runtime entry and shared integration harness in merged #2.

Zero open PRs in the frozen inventory. Merged #2 repaired the Worker startup and integration harness, #3 recorded their limitations and #4 pinned Actions. The proposed change belongs in the existing pytest case.

## Limits

- The offline Workers execution stopped before startup. Loopback controls used CPython 3.12.14, pytest 9.1.1, Requests 2.32.3, FastAPI 0.141.1 and Jinja2 3.1.6 with Uvicorn 0.52.1. CI selects Python 3.13. Runtime import timing and Cloudflare ASGI or deployment behavior were outside the local controls.
- The other nine collected cases and examples 11–15 received no local behavioral execution. The October 8 passed, 1 xfailed and 1 xpassed counts in LESSONS_LEARNED.md:63 belong to historical PR #2. The November 5 receipt establishes job success.

## Tooling observation

The same greeting check produced opposite mistakes for a fixed name and an equivalent encoding. Recording the repository assertion and the separate two-name check side by side makes both decisions reproducible while keeping the replaced runtime launcher visible.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/README.md) | `fc73d82827ff37561ff4398edb9f5ad508d2b9f1` |
| [LESSONS_LEARNED.md](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/LESSONS_LEARNED.md) | `aae80f05d6f342891d14f410b9672a76e8bbc725` |
| [docs/engineering-guidance.md](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/docs/engineering-guidance.md) | `0cb64d3cc3bd664156ce1064ddc54137de95b73e` |
| [.github/workflows/ci.yml](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/.github/workflows/ci.yml) | `80bf83b8e889d06a75ba2fa5f650cb1cf15e7ab1` |
| [pyproject.toml](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/pyproject.toml) | `334ca207c0d9b621364ccaf0e67c3b2883a73e7f` |
| [tests/conftest.py](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/conftest.py) | `07c5a33f4dd0ba94bf98464a315bf6bc8c7331bb` |
| [tests/test_examples.py](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/tests/test_examples.py) | `912729c999556193dc2aea1af6cb8bf697f842be` |
| [03-fastapi/README.md](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/README.md) | `c510610f6162c61c810011cb13450bfb27979b1b` |
| [03-fastapi/pyproject.toml](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/pyproject.toml) | `4672661da34e1d9aff995f0427fc0b3c62ba20ff` |
| [03-fastapi/wrangler.jsonc](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/wrangler.jsonc) | `540d6afa647b3af45efe7bf95f2489061a0a5117` |
| [03-fastapi/src/app.py](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/app.py) | `3fb3a67f9e104e45aec0eb5b1eb8dd22fe808dd9` |
| [03-fastapi/src/worker.py](https://github.com/adewale/python-workers-examples/blob/462a5913e17bcfaa2614d7022a8e4766462652ee/03-fastapi/src/worker.py) | `e0ddd1dbe710c6e4389dac0a3f8f7d14d7c35e1c` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [baseline-collect.txt](../evidence/python-workers-examples/baseline-collect.txt) | `642b98bbb0d12b9a43814987de36d4344c6b0f3fa126dc44dd440d486c8d7937` |
| [baseline-repository.txt](../evidence/python-workers-examples/baseline-repository.txt) | `21b5641e6948ae11e8110b9af1565aef0b406af295e2633171c9cb41741b09fb` |
| [baseline-semantic.txt](../evidence/python-workers-examples/baseline-semantic.txt) | `6812b6cfe0a671f7df3269705d348a179565636373f8268cc511d79af201de18` |
| [baseline-workerd.txt](../evidence/python-workers-examples/baseline-workerd.txt) | `2896e96d8fdc642c7ac7456c3074077844c564b16680b0b150b0b77a14da8a50` |
| [fastapi_control.py](../evidence/python-workers-examples/fastapi_control.py) | `1e5157ebfed0f333166b71234e5c9e842fa29f4a93e92f06092d9616edbff57f` |
| [fixed-name-repository.txt](../evidence/python-workers-examples/fixed-name-repository.txt) | `24b53d3702c404de638de7b3fdb51cf658c17c8d0fa9ecff7264f6d5c0eb7fb3` |
| [fixed-name-semantic.txt](../evidence/python-workers-examples/fixed-name-semantic.txt) | `00dd36686e9a4a5efadb0a2c2b3a998886706583ab2ff64d77ab2ce1f73496f8` |
| [json-space-repository.txt](../evidence/python-workers-examples/json-space-repository.txt) | `8fff2e8dba09a15bd256b75a92d16eb1d3249816c4e834745e81d3cd5e9cde89` |
| [json-space-semantic.txt](../evidence/python-workers-examples/json-space-semantic.txt) | `bd9ac2210aaf193767bbe0fc32d11255dafac8e1ec2bdf9dbf9117b7222d7fcd` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/46369622450) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/46232457517) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/46118495009) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/45957496324) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/45774712240) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/45568957091) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/45360466272) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/45123795689) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44990366071) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44873809121) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44686382383) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44472412250) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44251371839) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/44035575520) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/43809952982) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/43681060157) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/43561646436) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/43373297252) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/43167039574) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-examples/actions/runs/42964210718) | schedule | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Upgrade Ruff to 0.16.0 and restore Workers CI](https://github.com/adewale/python-workers-examples/pull/2) | `tests/test_examples.py` |
| [#3 Document Ruff rollout lessons and shared engineering guidance](https://github.com/adewale/python-workers-examples/pull/3) | `tests/test_examples.py` |
