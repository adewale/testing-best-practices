"""Exercise the frozen example and pytest test on loopback with an ASGI host."""

import argparse
from contextlib import contextmanager
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from types import SimpleNamespace

sys.path.extend([
    "/tmp/test-audit-validation/lib/python3.12/site-packages",
    "/usr/lib/python3/dist-packages",
])
os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
os.environ["NO_PROXY"] = "127.0.0.1,localhost"

import fastapi
import jinja2
import pytest
import requests
import uvicorn


SOURCE = Path(__file__).resolve().parents[3] / "sources" / "python-workers-examples"
SAY_HI = 'message = template.render(name=name)\n    return {"message": message}'


def prepare_app(scratch, mode):
    path = scratch / "app.py"
    shutil.copyfile(SOURCE / "03-fastapi/src/app.py", path)
    if mode != "baseline":
        code = path.read_text()
        assert code.count(SAY_HI) == 1
        if mode == "fixed-name":
            replacement = SAY_HI.replace('name=name', 'name="Dominik"')
        else:
            code = 'import json\nfrom fastapi import Response\n' + code
            replacement = SAY_HI.replace(
                'return {"message": message}',
                'return Response(json.dumps({"message": message}), media_type="application/json")',
            )
        path.write_text(code.replace(SAY_HI, replacement))
    spec = importlib.util.spec_from_file_location("example_app", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


@contextmanager
def serve(app):
    config_path = SOURCE / "03-fastapi/wrangler.jsonc"
    binding = SimpleNamespace(**json.loads(config_path.read_text())["vars"])

    async def bound_app(scope, receive, send):
        scope["env"] = binding
        await app(scope, receive, send)

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        config = uvicorn.Config(bound_app, log_level="error", ws="none", lifespan="off")
        server = uvicorn.Server(config)
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 5
            while not server.started and thread.is_alive() and monotonic() < deadline:
                sleep(0.01)
            assert server.started, "loopback ASGI host did not start"
            yield port
        finally:
            server.should_exit = True
            thread.join(5)
            assert not thread.is_alive(), "loopback ASGI host did not exit"


def check_meaning(port):
    for path, greeting in [("/hi/Dominik", "Hello, Dominik!"), ("/hi/Ada", "Hello, Ada!")]:
        response = requests.get(f"http://127.0.0.1:{port}{path}", timeout=3)
        print(f"{path} {response.status_code} {response.headers['content-type']} {response.text!r}")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        assert response.json() == {"message": greeting}, f"{path} expected {greeting!r}"
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["baseline", "fixed-name", "json-space"])
    parser.add_argument("check", choices=["collect", "workerd", "repository", "semantic"])
    args = parser.parse_args()
    print(f"CPython {sys.version.split()[0]} pytest {pytest.__version__} requests {requests.__version__} "
          f"FastAPI {fastapi.__version__} Jinja2 {jinja2.__version__} uvicorn {uvicorn.__version__}",
          flush=True)
    with TemporaryDirectory() as location:
        scratch = Path(location)
        test_dir = scratch / "tests"
        test_dir.mkdir()
        for name in ["conftest.py", "test_examples.py"]:
            shutil.copyfile(SOURCE / "tests" / name, test_dir / name)
        shutil.copyfile(SOURCE / "pyproject.toml", scratch / "pyproject.toml")
        options = ["-q", "-s", "--tb=short", "-p", "no:cacheprovider"]
        test_file = str(test_dir / "test_examples.py")
        if args.check == "collect":
            return pytest.main([*options, "--collect-only", test_file])
        if args.check == "workerd":
            shutil.copytree(SOURCE / "03-fastapi", scratch / "03-fastapi")
            os.environ.update(
                UV_OFFLINE="true", UV_NO_SYNC="true", UV_PYTHON_DOWNLOADS="never",
                UV_CACHE_DIR=str(scratch / "uv-cache"), WRANGLER_SEND_METRICS="false",
            )
            return pytest.main([*options, test_file + "::test_03_fastapi"])
        app = prepare_app(scratch, args.mode)
        with serve(app) as port:
            if args.check == "semantic":
                return check_meaning(port)

            sys.path.insert(0, str(test_dir))
            import conftest

            @contextmanager
            def local_server(directory, persist_to):
                assert directory == "03-fastapi"
                assert persist_to.is_dir()
                yield port

            # Keep the original fixture and test. Replace only the pywrangler launcher.
            conftest.pywrangler_dev_server = local_server
            return pytest.main([*options, "--noconftest", test_file + "::test_03_fastapi"],
                               plugins=[conftest])


if __name__ == "__main__":
    sys.exit(main())
