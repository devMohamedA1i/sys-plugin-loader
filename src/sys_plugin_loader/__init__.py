"""Safe plugin loading with version checks."""

from .core import PluginLoader, load_plugin_module, parse_version

__version__ = "0.1.0"
__all__ = ["PluginLoader", "load_plugin_module", "parse_version"]
