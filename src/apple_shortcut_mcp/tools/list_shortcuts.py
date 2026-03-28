"""Tool for listing available Apple Shortcuts"""

from mcp.types import Tool
import subprocess
import json


list_shortcuts_tool = Tool(
    name="list_shortcuts",
    description="List all available Apple Shortcuts on your Mac. Use this to see what shortcuts exist.",
    inputSchema={
        "type": "object",
        "properties": {
            "folder": {
                "type": "string",
                "description": "Optional folder name to filter shortcuts"
            }
        },
        "required": []
    }
)


async def execute_list_shortcuts(
    folder: str | None = None
) -> tuple[bool, str]:
    """
    Execute list shortcuts operation.
    
    Args:
        folder: Optional folder name to filter by
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Run shortcuts list command
        result = subprocess.run(
            ["shortcuts", "list"],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if result.returncode != 0:
            return False, f"Error listing shortcuts: {result.stderr}"
        
        output = result.stdout.strip()
        
        if not output:
            return True, "No shortcuts found on this Mac."
        
        # Parse the output (one shortcut name per line)
        shortcuts = [s.strip() for s in output.split('\n') if s.strip()]
        
        # Filter by folder if specified
        if folder:
            filtered = [s for s in shortcuts if folder.lower() in s.lower()]
            shortcuts = filtered if filtered else shortcuts
        
        # Format the output
        if len(shortcuts) == 1:
            return True, f"Found 1 shortcut:\n\n- {shortcuts[0]}"
        
        shortcuts_list = "\n- ".join(shortcuts)
        return True, f"Found {len(shortcuts)} shortcuts:\n\n- {shortcuts_list}"
    
    except subprocess.TimeoutExpired:
        return False, "Error: Command timed out after 15 seconds"
    except FileNotFoundError:
        return False, "Error: 'shortcuts' command not found. This server requires macOS Monterey or later."
    except Exception as e:
        return False, f"Error listing shortcuts: {str(e)}"
