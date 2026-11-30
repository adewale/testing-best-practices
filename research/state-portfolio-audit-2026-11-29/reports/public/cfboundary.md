# cfboundary retains a test converter and reports success for an empty binding ID

Reviewed `adewale/cfboundary` at `d3d62fff0b2157886d6e96d4042b3c4ee72e7b90`. The review covers the shipped CPython test context and the example Worker’s local preparation command.

## Witnessed — an exited runtime patch retains the caller’s converter

`patch_pyodide_runtime()` promises a temporary override. On fresh CPython, the module starts with its runtime flag off and four binding references set to `None`. The context saves all five values. On exit, it passes them to a setter that treats `None` as an instruction to skip that field. [README.md:42](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/README.md#L42-L48) · [cfboundary/ffi/core.py:16](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/core.py#L16-L26) · [cfboundary/testing/fakes.py:49](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/testing/fakes.py#L49-L82) · [cfboundary/ffi/core.py:32](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/core.py#L32-L51)

| Transition | What the public caller observed |
|---|---|
| Enter outer context with converter A, then inner context with B | `to_js` used A, then B. |
| Exit inner context | `to_js` used A again. B became collectible. |
| Exit outer context | `is_pyodide_runtime()` returned `False` and `to_js` returned its input. The JS module, proxy class, null sentinel and converter still occupied the four module slots. A weak reference showed A remained alive after garbage collection. |

The mode flag controls conversion dispatch, so a passing fallback call can coexist with a fixture retained by the library. The teardown operation should replace the complete saved binding set, including explicit `None` values. The existing runtime-configuration test calls the same partial setter in `finally` and ends there. [cfboundary/ffi/core.py:83](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/core.py#L83-L94) · [tests/test_runtime_config.py:49](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_runtime_config.py#L49-L61)

## Witnessed — example preparation reports success with an empty binding ID

The documented workflow exports D1 and KV identifiers, runs `prepare_deploy.py`, then passes its generated configuration to Wrangler. The script replaces template markers with environment values, writes the result, and decides success by searching for a remaining marker. An exported empty string removes the marker while supplying no identifier. [examples/live_worker/README.md:45](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/examples/live_worker/README.md#L45-L68) · [examples/live_worker/scripts/prepare_deploy.py:28](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/examples/live_worker/scripts/prepare_deploy.py#L28-L48) · [examples/live_worker/wrangler.jsonc:8](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/examples/live_worker/wrangler.jsonc#L8-L25)

| Inputs to preparation | Exit | Saved configuration |
|---|---:|---|
| Both synthetic IDs populated | 0 | Both IDs matched the inputs. |
| D1 exported empty, KV populated | 0 | `database_id` was `""`. This rerun replaced the previously populated file. |
| D1 populated, KV exported empty | 0 | The KV `id` was `""`. |
| D1 omitted, KV populated | 1 | The D1 placeholder remained. |

The preparation command owns the transition from inputs to a ready configuration. Requiring both IDs to be nonempty before replacing the generated file would make the exit status agree with its contents. Wrangler owns the separate check that those IDs resolve for the account.

## Local checks

Both witnesses ran under CPython 3.12.14 from the audit directory. Each harness exits 1 when it observes the defect. The first ran the pinned package, using the shipped default fakes and two caller-supplied converters. The second invoked the pinned script in a disposable project containing the actual package and template, with synthetic environment values. Verification covers local state and generated files. Deployed Worker behavior and the full repository suite were outside this run.

- `python -B evidence/public/cfboundary/runtime_patch.py sources/cfboundary` — exit 1. [Runtime witness](../../evidence/public/cfboundary/runtime_patch.py)
- `python -B evidence/public/cfboundary/prepare_config.py sources/cfboundary` — exit 1. [Configuration witness](../../evidence/public/cfboundary/prepare_config.py)

<!-- audit-record
{"revision":"d3d62fff0b2157886d6e96d4042b3c4ee72e7b90","read":["README.md","cfboundary/ffi/core.py","cfboundary/ffi/__init__.py","cfboundary/testing/__init__.py","cfboundary/testing/fakes.py","tests/test_runtime_config.py","tests/test_conversion_edges.py","examples/live_worker/README.md","examples/live_worker/scripts/prepare_deploy.py","examples/live_worker/wrangler.jsonc","pyproject.toml"],"executions":["python -B evidence/public/cfboundary/runtime_patch.py sources/cfboundary — exit 1. Nested restoration and ordinary CPython dispatch passed. Four binding references remained after outer exit and its converter survived collection.","python -B evidence/public/cfboundary/prepare_config.py sources/cfboundary — exit 1. The shipped preparation command exited 0 for two populated IDs, 1 for an omitted D1 ID, and 0 for either explicitly empty ID while saving an empty field."],"findings":[{"class":"witnessed","title":"An exited CPython runtime patch retains its caller's converter"},{"class":"witnessed","title":"Example preparation reports success with an empty binding ID"}]}
-->
