"""Minimal host adapters for running the pinned Python examples offline."""

import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


SOURCE = (
    Path(__file__).resolve().parents[3] / "sources" / "python-workers-examples"
)


class Entry:
    def __init__(self, ctx, env):
        self.ctx = ctx
        self.env = env


class Response:
    def __init__(self, body, status=200, headers=None, web_socket=None):
        self.body = body
        self.status = status
        self.headers = headers
        self.web_socket = web_socket


class Namespace:
    def __init__(self, make_object):
        self.make_object = make_object
        self.objects = {}

    def idFromName(self, name):
        return name

    def get(self, name):
        if name not in self.objects:
            self.objects[name] = self.make_object(name)
        return self.objects[name]


def load(example, js):
    ffi = SimpleNamespace(create_proxy=lambda callback: callback)
    modules = {
        "js": js,
        "workers": SimpleNamespace(
            DurableObject=Entry, WorkerEntrypoint=Entry, Response=Response
        ),
        "pyodide": SimpleNamespace(ffi=ffi),
        "pyodide.ffi": ffi,
    }
    with patch.dict(sys.modules, modules):
        exports = runpy.run_path(str(SOURCE / example / "src" / "entry.py"))
    return SimpleNamespace(**exports)
