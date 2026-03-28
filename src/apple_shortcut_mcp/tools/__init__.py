"""Apple Shortcut MCP Tools"""

from apple_shortcut_mcp.tools.create import create_shortcut_tool
from apple_shortcut_mcp.tools.duplicate import duplicate_shortcut_tool
from apple_shortcut_mcp.tools.list_shortcuts import list_shortcuts_tool
from apple_shortcut_mcp.tools.run import run_shortcut_tool

__all__ = [
    "create_shortcut_tool",
    "duplicate_shortcut_tool",
    "list_shortcuts_tool",
    "run_shortcut_tool",
]
