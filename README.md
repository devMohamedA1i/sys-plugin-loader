# sys-plugin-loader

Safe entry-point/directory plugin loader with manifest version checks and `register` lifecycle hooks. Written in Python for systems utilities, schedulers, and process management, it runs locally and its test suite is fully testable offline.

## Problem

Plugins execute foreign code; loading must be deliberate. This loader discovers `.py` modules with JSON manifests, enforces host-version requirements, isolates failures, and runs register hooks.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo plugin load:

```bash
sys-plugin-loader --json
```

3. Custom plugin directory:

```bash
sys-plugin-loader --plugins ./plugins --json
```

## Architecture

Each `<name>.py` pairs with optional `<name>.json` manifest (`name`, `requires_host`). Incompatible or broken plugins record errors (strict mode raises). Loaded modules expose hooks via `invoke(name, hook, ...)`.

## Usage

```python
from sys_plugin_loader import PluginLoader

loader = PluginLoader("./plugins", host_version="1.5.0")
loader.load_all()
print(loader.invoke("greeter", "greet"))
```

CLI flags: `--plugins DIR` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
