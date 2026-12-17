"""Safe directory plugin loader with version checks and lifecycle hooks."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path


def _version_tuple(text):
    parts = []
    for piece in str(text).split("."):
        digits = "".join(ch for ch in piece if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


def load_plugin_module(path):
    path = Path(path)
    spec = importlib.util.spec_from_file_location(f"plugin_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load plugin module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _check_version(plugin_version, requires):
    if requires is None:
        return True
    return _version_tuple(plugin_version) >= _version_tuple(requires)


class PluginLoader:
    def __init__(self, directory, host_version="1.0.0", strict=True):
        self.directory = Path(directory)
        self.host_version = str(host_version)
        self.strict = bool(strict)
        self.plugins = {}
        self.errors = []

    def discover(self):
        if not self.directory.exists():
            return []
        return sorted(self.directory.glob("*.py"))

    def load_all(self):
        loaded = {}
        for path in self.discover():
            manifest_path = path.with_suffix(".json")
            manifest = {}
            if manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            name = manifest.get("name", path.stem)
            requires = manifest.get("requires_host")
            try:
                module = load_plugin_module(path)
            except Exception as exc:
                self.errors.append({"plugin": path.stem, "error": str(exc)})
                if self.strict:
                    raise
                continue
            plugin_version = str(getattr(module, "VERSION", manifest.get("version", "0.1.0")))
            if not _check_version(plugin_version, requires):
                message = (
                    f"plugin {name} requires host >= {requires} (plugin version {plugin_version})"
                )
                self.errors.append({"plugin": name, "error": message})
                if self.strict:
                    raise RuntimeError(message)
                continue
            entry = {
                "name": name,
                "module": module,
                "manifest": manifest,
                "version": plugin_version,
                "path": str(path),
            }
            loaded[name] = entry
            self.plugins[name] = entry
            register = getattr(module, "register", None)
            if callable(register):
                register(self)
        return loaded

    def invoke(self, plugin_name, hook="run", *args, **kwargs):
        entry = self.plugins.get(plugin_name)
        if entry is None:
            raise KeyError(f"unknown plugin: {plugin_name}")
        fn = getattr(entry["module"], hook, None)
        if not callable(fn):
            raise AttributeError(f"plugin {plugin_name} has no hook: {hook}")
        return fn(*args, **kwargs)

    def names(self):
        return sorted(self.plugins)


def parse_version(text):
    return _version_tuple(text)
