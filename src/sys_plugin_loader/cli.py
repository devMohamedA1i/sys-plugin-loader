"""CLI for sys-plugin-loader."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import PluginLoader

DEMO_PLUGIN = """
VERSION = "1.2.0"

def register(loader):
    loader.registered_demo = True

def greet(name="world"):
    return f"hello {name} from plugin"
"""


def build_parser():
    p = argparse.ArgumentParser(prog="sys-plugin-loader", description="Plugin loader demo.")
    p.add_argument("--plugins", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.plugins:
        directory = Path(args.plugins)
    else:
        directory = Path(tempfile.mkdtemp(prefix="plugins-demo-"))
        (directory / "greeter.py").write_text(DEMO_PLUGIN, encoding="utf-8")
        (directory / "greeter.json").write_text(
            json.dumps({"name": "greeter", "requires_host": "1.0.0"}), encoding="utf-8"
        )
    loader = PluginLoader(directory, host_version="1.0.0", strict=False)
    loaded = loader.load_all()
    result = {"plugins": sorted(loaded), "errors": loader.errors}
    if "greeter" in loaded:
        result["greeting"] = loader.invoke("greeter", "greet", name="portfolio")
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
