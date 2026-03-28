"""Tool for duplicating existing Apple Shortcuts"""

from mcp.types import Tool
import subprocess
import shutil
import os
from pathlib import Path


duplicate_shortcut_tool = Tool(
    name="duplicate_shortcut",
    description="Duplicate an existing Apple Shortcut with a new name. Use this to copy an existing shortcut.",
    inputSchema={
        "type": "object",
        "properties": {
            "source_name": {
                "type": "string",
                "description": "Name of the existing shortcut to duplicate"
            },
            "new_name": {
                "type": "string",
                "description": "Name for the new duplicated shortcut"
            }
        },
        "required": ["source_name", "new_name"]
    }
)


def find_shortcut_file(name: str) -> str | None:
    """Find the .shortcut file for a given shortcut name."""
    shortcuts_folder = Path.home() / "Library" / "Shortcuts"
    
    if not shortcuts_folder.exists():
        return None
    
    # Look for the shortcut file
    for file in shortcuts_folder.glob("*.shortcut"):
        # The filename without extension should match or contain the name
        if name.lower() in file.stem.lower():
            return str(file)
    
    return None


async def execute_duplicate_shortcut(
    source_name: str,
    new_name: str
) -> tuple[bool, str]:
    """
    Execute duplicate shortcut operation.
    
    Args:
        source_name: Name of the shortcut to duplicate
        new_name: Name for the new shortcut
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    if not source_name:
        return False, "Error: No source shortcut name provided"
    
    if not new_name:
        return False, "Error: No new shortcut name provided"
    
    # Find the source shortcut
    source_file = find_shortcut_file(source_name)
    
    if not source_file:
        # Try using shortcuts CLI to find it
        try:
            result = subprocess.run(
                ["shortcuts", "list"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                all_shortcuts = result.stdout
                if source_name.lower() not in all_shortcuts.lower():
                    return False, f"Shortcut '{source_name}' not found. Available shortcuts: {all_shortcuts}"
        
        except Exception as e:
            return False, f"Error finding shortcut: {str(e)}"
        
        return False, f"Shortcut '{source_name}' not found"
    
    # Create the new shortcut file
    shortcuts_folder = Path.home() / "Library" / "Shortcuts"
    dest_file = shortcuts_folder / f"{new_name}.shortcut"
    
    try:
        # Get the canonical source path (resolve any symlinks)
        source_path = Path(source_file).resolve()
        
        # Copy the shortcut file
        shutil.copy2(source_path, dest_file)
        
        # Also update the name inside the shortcut if possible
        # For now, just return success
        return True, f"Successfully duplicated '{source_name}' as '{new_name}'. The shortcut is available in your Shortcuts folder."
    
    except PermissionError:
        return False, "Error: Permission denied. Make sure you have access to the Shortcuts folder."
    except Exception as e:
        return False, f"Error duplicating shortcut: {str(e)}"
