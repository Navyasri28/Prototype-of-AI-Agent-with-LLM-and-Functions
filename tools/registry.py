"""
Tool Registry – central hub for discovering, registering, and invoking
tool functions.

Each tool module exposes:
  TOOL_DEF  : dict   – JSON-schema-style declaration (name, description,
                        parameters)
  execute() : func   – the actual implementation
"""

import importlib
import pkgutil
import traceback
from pathlib import Path


class ToolRegistry:
    """Singleton-ish registry that holds all available tools."""

    def __init__(self):
        self._tools: dict[str, dict] = {}
        self._executors: dict[str, callable] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------
    def register(self, tool_def: dict, executor: callable):
        name = tool_def["name"]
        self._tools[name] = tool_def
        self._executors[name] = executor

    def auto_discover(self):
        """Import every sibling module in the tools/ package and register
        any that expose ``TOOL_DEF`` + ``execute``."""
        package_dir = Path(__file__).parent
        for _, module_name, _ in pkgutil.iter_modules([str(package_dir)]):
            if module_name in ("__init__", "registry"):
                continue
            try:
                mod = importlib.import_module(f"tools.{module_name}")
                if hasattr(mod, "TOOL_DEF") and hasattr(mod, "execute"):
                    self.register(mod.TOOL_DEF, mod.execute)
            except Exception as exc:
                print(f"[registry] Failed to load tool '{module_name}': {exc}")

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------
    def list_declarations(self) -> list[dict]:
        """Return a list of JSON-schema tool declarations (for the LLM)."""
        return list(self._tools.values())

    def list_names(self) -> list[str]:
        return list(self._tools.keys())

    def get_info(self, name: str) -> dict | None:
        return self._tools.get(name)

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------
    def invoke(self, name: str, arguments: dict) -> str:
        """Run a tool by name with the given arguments.  Returns a
        JSON-serialisable string result (or an error message)."""
        executor = self._executors.get(name)
        if executor is None:
            return f"Error: unknown tool '{name}'"
        try:
            result = executor(**arguments)
            return str(result)
        except Exception:
            return f"Error executing '{name}': {traceback.format_exc()}"


# Global singleton
registry = ToolRegistry()
