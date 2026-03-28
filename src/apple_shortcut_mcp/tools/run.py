"""Tool for running Apple Shortcuts"""

from mcp.types import Tool
import subprocess


run_shortcut_tool = Tool(
    name="run_shortcut",
    description="Run an existing Apple Shortcut. Use this to execute a shortcut with optional input.",
    inputSchema={
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Name of the shortcut to run"
            },
            "input": {
                "type": "string",
                "description": "Optional input text to pass to the shortcut"
            }
        },
        "required": ["name"]
    }
)


async def execute_run_shortcut(
    name: str,
    input_text: str | None = None
) -> tuple[bool, str]:
    """
    Execute run shortcut operation.
    
    Args:
        name: Name of the shortcut to run
        input_text: Optional input to pass to the shortcut
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    if not name:
        return False, "Error: No shortcut name provided"
    
    try:
        # Build the command
        cmd = ["shortcuts", "run", name]
        
        # Add input if provided
        if input_text:
            cmd.append(input_text)
        
        # Run the shortcut
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120  # Shortcuts can take a while to run
        )
        
        # Check the result
        if result.returncode != 0:
            # Check if it's a "not found" error
            if "not found" in result.stderr.lower() or "not found" in result.stdout.lower():
                return False, f"Shortcut '{name}' not found. Use list_shortcuts to see available shortcuts."
            
            return False, f"Error running shortcut: {result.stderr or result.stdout}"
        
        # Get output
        output = result.stdout.strip() if result.stdout else result.stderr.strip()
        
        if output:
            return True, f"Shortcut '{name}' executed successfully.\n\nOutput:\n{output}"
        else:
            return True, f"Shortcut '{name}' executed successfully (no output)."
    
    except subprocess.TimeoutExpired:
        return False, "Error: Shortcut timed out after 120 seconds"
    except FileNotFoundError:
        return False, "Error: 'shortcuts' command not found. This server requires macOS Monterey or later."
    except Exception as e:
        return False, f"Error running shortcut: {str(e)}"
