"""MCP Server for Apple Shortcut Maker using FastMCP"""

from mcp.server.fastmcp import FastMCP
import subprocess
import shutil
import os
from pathlib import Path
from typing import Optional

# Initialize FastMCP server
MCP_SERVER_NAME = "apple-shortcut-maker"
mcp = FastMCP(MCP_SERVER_NAME)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def find_cherri_path() -> str:
    """Find the Cherri compiler binary path."""
    common_paths = [
        "/opt/homebrew/bin/cherri",
        "/usr/local/bin/cherri",
        os.path.expanduser("~/.local/bin/cherri"),
    ]
    
    for path in common_paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    
    try:
        result = subprocess.run(
            ["which", "cherri"],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    
    return "cherri"


def find_shortcut_file(name: str) -> Optional[str]:
    """Find the .shortcut file for a given shortcut name."""
    shortcuts_folder = Path.home() / "Library" / "Shortcuts"
    
    if not shortcuts_folder.exists():
        return None
    
    for file in shortcuts_folder.glob("*.shortcut"):
        if name.lower() in file.stem.lower():
            return str(file)
    
    return None


# ============================================================================
# MCP TOOLS
# ============================================================================

@mcp.tool()
def create_shortcut(code: str, name: str) -> str:
    """
    Create a new Apple Shortcut from Cherri code.
    
    Args:
        code: Cherri source code for the shortcut
        name: Name for the shortcut
    
    Returns:
        Success or error message
    """
    import tempfile
    
    if not code:
        return "Error: No Cherri code provided"
    
    if not name:
        return "Error: No shortcut name provided"
    
    cherri_path = find_cherri_path()
    
    # Validate name is in code
    if f'#define name "{name}"' not in code and f"#define name {name}" not in code:
        code = f'#define name "{name}"\n{code}'
    
    # Create temp file
    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.cherri',
        delete=False,
        encoding='utf-8'
    ) as temp_file:
        temp_file.write(code)
        temp_file_path = temp_file.name
    
    try:
        # Compile
        cmd = [cherri_path, temp_file_path, "--skip-sign"]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode != 0:
            return f"Compilation failed: {result.stderr or result.stdout}"
        
        # Find compiled shortcut
        shortcut_files = list(Path(".").glob("*.shortcut"))
        if shortcut_files:
            latest = max(shortcut_files, key=os.path.getmtime)
            
            # Copy to Shortcuts folder
            dest = Path.home() / "Library" / "Shortcuts" / f"{name}.shortcut"
            shutil.copy2(latest, dest)
            
            return f"Successfully created shortcut '{name}'! It is now available in your Shortcuts folder."
        
        return "Shortcut compiled but file not found"
    
    except subprocess.TimeoutExpired:
        return "Error: Compilation timed out after 60 seconds"
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        try:
            os.unlink(temp_file_path)
        except Exception:
            pass


@mcp.tool()
def duplicate_shortcut(source_name: str, new_name: str) -> str:
    """
    Duplicate an existing Apple Shortcut with a new name.
    
    Args:
        source_name: Name of the existing shortcut
        new_name: Name for the new shortcut
    
    Returns:
        Success or error message
    """
    if not source_name:
        return "Error: No source shortcut name provided"
    
    if not new_name:
        return "Error: No new shortcut name provided"
    
    # Find source shortcut
    source_file = find_shortcut_file(source_name)
    
    if not source_file:
        # Try using shortcuts CLI
        result = subprocess.run(
            ["shortcuts", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            all_shortcuts = result.stdout
            if source_name.lower() not in all_shortcuts.lower():
                return f"Shortcut '{source_name}' not found. Available shortcuts:\n{all_shortcuts}"
        
        return f"Shortcut '{source_name}' not found"
    
    # Copy the shortcut
    shortcuts_folder = Path.home() / "Library" / "Shortcuts"
    dest_file = shortcuts_folder / f"{new_name}.shortcut"
    
    try:
        source_path = Path(source_file).resolve()
        shutil.copy2(source_path, dest_file)
        return f"Successfully duplicated '{source_name}' as '{new_name}'"
    except PermissionError:
        return "Error: Permission denied. Check folder access."
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def list_shortcuts(folder: Optional[str] = None) -> str:
    """
    List all available Apple Shortcuts on your Mac.
    
    Args:
        folder: Optional folder name to filter shortcuts
    
    Returns:
        List of shortcuts
    """
    try:
        result = subprocess.run(
            ["shortcuts", "list"],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if result.returncode != 0:
            return f"Error: {result.stderr}"
        
        output = result.stdout.strip()
        
        if not output:
            return "No shortcuts found on this Mac."
        
        shortcuts = [s.strip() for s in output.split('\n') if s.strip()]
        
        if folder:
            shortcuts = [s for s in shortcuts if folder.lower() in s.lower()]
        
        if len(shortcuts) == 1:
            return f"Found 1 shortcut:\n\n- {shortcuts[0]}"
        
        shortcuts_list = "\n- ".join(shortcuts)
        return f"Found {len(shortcuts)} shortcuts:\n\n- {shortcuts_list}"
    
    except subprocess.TimeoutExpired:
        return "Error: Command timed out"
    except FileNotFoundError:
        return "Error: 'shortcuts' command not found. This requires macOS Monterey+."
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool()
def run_shortcut(name: str, input: Optional[str] = None) -> str:
    """
    Run an existing Apple Shortcut.
    
    Args:
        name: Name of the shortcut to run
        input: Optional input text to pass to the shortcut
    
    Returns:
        Success message or output from the shortcut
    """
    if not name:
        return "Error: No shortcut name provided"
    
    try:
        cmd = ["shortcuts", "run", name]
        
        if input:
            cmd.append(input)
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode != 0:
            if "not found" in (result.stderr + result.stdout).lower():
                return f"Shortcut '{name}' not found. Use list_shortcuts to see available shortcuts."
            return f"Error: {result.stderr or result.stdout}"
        
        output = result.stdout.strip() if result.stdout else result.stderr.strip()
        
        if output:
            return f"Shortcut '{name}' executed:\n\n{output}"
        else:
            return f"Shortcut '{name}' executed successfully (no output)."
    
    except subprocess.TimeoutExpired:
        return "Error: Shortcut timed out after 120 seconds"
    except FileNotFoundError:
        return "Error: 'shortcuts' command not found. This requires macOS Monterey+."
    except Exception as e:
        return f"Error: {str(e)}"


def main():
    """Main entry point."""
    import sys
    try:
        # Use stdio transport for MCP
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
