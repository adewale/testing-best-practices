"""Exercise the pinned workflow example with its own SQLite-backed D1 test binding."""

import argparse
import asyncio
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_example(source):
    # Import only modules actually used by these routes, bypassing the package's
    # eager imports of unrelated provider integrations in __init__.py.
    package = ModuleType("xampler")
    package.__path__ = [str(source / "xampler")]
    sys.modules["xampler"] = package
    ffi = ModuleType("cfboundary.ffi")
    ffi.to_py = lambda value: value
    ffi.d1_null = lambda value: value
    sys.modules["cfboundary"] = ModuleType("cfboundary")
    sys.modules["cfboundary.ffi"] = ffi

    class Response:
        def __init__(self, body, *, headers=None):
            self.body = body

        @classmethod
        def json(cls, data):
            return cls(json.dumps(data))

    workers = ModuleType("workers")
    workers.Response = Response
    workers.WorkerEntrypoint = object
    workers.WorkflowEntrypoint = object
    sys.modules["workers"] = workers

    example = source / "examples/state-events/workflows-pipeline"
    entry = load_file("pipeline_entry", example / "src/entry.py")
    doubles = load_file("example_doubles", source / "tests/cloudflare_doubles.py")
    binding = doubles.SqliteD1Binding()
    binding.connection.executescript((example / "db_init.sql").read_text())
    worker = entry.Default()
    worker.env = SimpleNamespace(DB=binding)
    return worker, binding, doubles


async def witness(source):
    worker, binding, doubles = load_example(source)

    async def request(path):
        return await worker.fetch(SimpleNamespace(url="https://demo.invalid" + path))

    async def read_json(path):
        return json.loads((await request(path)).body)

    read_path = "/timeline/demo-instance"
    evidence = {"page": (await request("/")).body, "empty": await read_json(read_path)}
    assert evidence["empty"]["count"] == 0
    evidence["started"] = await read_json("/demo/start")
    assert evidence["started"] == {"instance_id": "demo-instance"}
    evidence["complete"] = await read_json(read_path)
    control_steps = [event["step"] for event in evidence["complete"]["events"]]
    assert len(control_steps) == len(set(control_steps)) == 7
    assert control_steps[-1] == "summarize"
    assert await read_json("/demo/start") == evidence["started"]
    sequential = await read_json(read_path)
    assert [event["step"] for event in sequential["events"]] == control_steps

    deleted, resume = asyncio.Event(), asyncio.Event()
    original_run = doubles.SqliteD1Statement.run

    async def pause_after_first_delete(statement):
        result = await original_run(statement)
        if asyncio.current_task() is first and statement.sql.lstrip().startswith("DELETE"):
            deleted.set()
            await resume.wait()
        return result

    async with asyncio.timeout(5):
        with patch.object(doubles.SqliteD1Statement, "run", pause_after_first_delete):
            first = asyncio.create_task(read_json("/demo/start"))
            await deleted.wait()
            after_delete = await read_json(read_path)
            second_result = await read_json("/demo/start")
            after_second = await read_json(read_path)
            resume.set()
            first_result = await first
    assert first_result == second_result == evidence["started"]
    final = await read_json(read_path)
    final_steps = [event["step"] for event in final["events"]]
    assert after_delete["count"] == 0 and after_second["count"] == 7
    assert final_steps == control_steps + control_steps

    # A failure at the fourth insert exercises the independently committed prefix.
    await read_json("/demo/start")
    assert (await read_json(read_path))["count"] == 7
    binding.connection.execute("""
        CREATE TRIGGER stop_on_transform BEFORE INSERT ON workflow_timeline
        WHEN NEW.step = 'transform'
        BEGIN SELECT RAISE(ABORT, 'synthetic statement failure'); END
    """)
    try:
        await read_json("/demo/start")
    except sqlite3.IntegrityError as error:
        assert str(error) == "synthetic statement failure"
    else:
        raise AssertionError("the storage failure should reach the start caller")
    evidence["partial"] = await read_json(read_path)
    partial_steps = [event["step"] for event in evidence["partial"]["events"]]
    assert partial_steps == control_steps[:3]
    binding.connection.execute("DROP TRIGGER stop_on_transform")
    await read_json("/demo/start")
    recovered = await read_json(read_path)
    assert [event["step"] for event in recovered["events"]] == control_steps

    observations = {
        "start_id": evidence["started"]["instance_id"],
        "sequential_repeat_count": sequential["count"],
        "after_first_delete": after_delete["count"],
        "after_second_start_returned": after_second["count"],
        "after_both_starts_returned": final["count"],
        "final_step_counts": dict(Counter(final_steps)),
        "failed_refresh_persisted_steps": partial_steps,
        "retry_count": recovered["count"],
    }
    print(json.dumps(observations, indent=2), flush=True)
    subprocess.run(
        ["node", str(Path(__file__).with_name("dashboard.cjs"))],
        input=json.dumps(evidence),
        text=True,
        check=True,
    )
    binding.connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="pinned xampler checkout")
    args = parser.parse_args()
    asyncio.run(witness(args.source.resolve()))
