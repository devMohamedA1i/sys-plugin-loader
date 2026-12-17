import json

from sys_plugin_loader import PluginLoader
from sys_plugin_loader.cli import main

PLUGIN = """
VERSION = "1.2.0"

def register(loader):
    loader.registered = True

def greet(name="world"):
    return f"hello {name}"
"""


def write_plugin(directory, name="greeter", requires="1.0.0"):
    (directory / f"{name}.py").write_text(PLUGIN, encoding="utf-8")
    (directory / f"{name}.json").write_text(
        json.dumps({"name": name, "requires_host": requires}), encoding="utf-8"
    )


def test_load_and_invoke(tmp_path):
    write_plugin(tmp_path)
    loader = PluginLoader(tmp_path, host_version="1.5.0")
    loaded = loader.load_all()
    assert "greeter" in loaded
    assert loader.invoke("greeter", "greet", name="Ada") == "hello Ada"
    assert loader.registered is True


def test_version_mismatch_rejected(tmp_path):
    write_plugin(tmp_path, requires="9.9.9")
    loader = PluginLoader(tmp_path, host_version="1.5.0", strict=False)
    loaded = loader.load_all()
    assert loaded == {}
    assert loader.errors


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["greeting"] == "hello portfolio from plugin"
