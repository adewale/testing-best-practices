# python-workers-issues can confirm an issue when setup fails

Reviewed the path from an active-issue check to pytest's exit status and the repository's terminal summary on public `main` at `d859dd5e2e6b1b54d130e0e93736caf49c753e09`. Maintainers use a confirmed result to keep an issue active and a strict unexpected pass to investigate an upstream fix. [README.md:18–24](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/README.md#L18-L24)

| Event | Who owns the next decision |
| --- | --- |
| An active check's prerequisite fails | The check should raise an ordinary failure. Its designated `PlatformBugReproduced` exception is reserved for observing the known symptom. [tests/test_examples.py:7–25](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L7-L25) |
| The check raises that exception or completes successfully | Pytest's strict marker translates the exception to `XFAIL` and successful completion to a failing `XPASS(strict)`. The terminal hook then renders the maintenance label from pytest's reported outcomes. [tests/test_examples.py:10–25](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L10-L25) · [tests/conftest.py:33–55](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L33-L55) |

## Witnessed — an unavailable prerequisite produces a green confirmation

For issue 4b, a single HTTP 503 from the initial setup operation set `crash_at`. That field was sufficient to raise `PlatformBugReproduced`. With exactly one canned setup response and zero subsequent observations, pytest reported `XFAIL`, printed `CONFIRMED`, and exited 0. A 429 at the same point produced the ordinary setup assertion and exit 1. A maintainer can reach this decision whenever the deployed-test fixture supplies a URL. [tests/test_examples.py:219–228](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L219-L228) · [tests/test_examples.py:254–264](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L254-L264) · [tests/conftest.py:285–310](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L285-L310)

Have the setup operation raise an ordinary failure on a generic service error. Give the operation that verifies the specific symptom sole authority to raise the confirmation exception. This keeps the failing stage and its diagnostic available to the maintainer.

## Witnessed — a focused strict XPASS loses its maintenance summary

I supplied valid echo results to the active header check. When selected alone it produced `XPASS(strict)` and exit 1, but the repository's `NOT REPRODUCED` line was absent. Running the same check with one independent passing header check restored that line. The hook returns early whenever its `xfailed` and `passed` lists are empty, skipping the `failed` list where pytest stores strict unexpected passes. Include all three lists when deciding whether to render the summary. Pytest's built-in failure and exit status were correct in both runs. [tests/test_examples.py:74–100](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L74-L100) · [tests/test_examples.py:103–123](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L103-L123) · [tests/conftest.py:35–53](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L35-L53)

## Local evidence

The four selections ran the original test bodies, marker, pytest 9.0.2 and checked-in terminal hook on Python 3.13.5. The witness supplied in-memory response objects, echo observations and fixture addresses. It disabled socket operations, subprocesses, plugin autoload and pytest's cache. The observed behavior belongs to the repository's test harness. Worker execution, deployment, provider behavior and the broader suite were outside this check. [Witness script](../../evidence/public/python-workers-issues/check_results.py) · [Recorded observations](../../evidence/public/python-workers-issues/observations.json)

From the audit directory, the following command used the existing pytest installation and exited 0 after checking all four expected observations.

```sh
PYTHONPATH=/tmp/planet-cf-assess-6401cafd/deps /usr/bin/python3 -B evidence/public/python-workers-issues/check_results.py sources/python-workers-issues
```

<!-- audit-record
{"revision":"d859dd5e2e6b1b54d130e0e93736caf49c753e09","read":["README.md","tests/test_examples.py","tests/conftest.py","3-httpx-headers/src/entry.py","pyproject.toml","uv.lock"],"executions":["check_results.py ran the pinned issue 4b decision and terminal hook under pytest 9.0.2 with one canned setup response each for 503 and 429","check_results.py ran the pinned active header check alone and together with the passing synchronous-client header check using in-memory observations"],"findings":[{"class":"witnessed","title":"A generic setup outage produces a green confirmed issue"},{"class":"witnessed","title":"An isolated strict XPASS loses the repository's maintenance summary"}]}
-->
