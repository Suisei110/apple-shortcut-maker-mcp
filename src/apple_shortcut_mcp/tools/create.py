"""Tool for creating Apple Shortcuts from Cherri code"""

from mcp.types import Tool


create_shortcut_tool = Tool(
    name="create_shortcut",
    description="Create a new Apple Shortcut from Cherri code. Use this to create new shortcuts programmatically.",
    inputSchema={
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "Cherri source code for the shortcut. Must include #define name for the shortcut name."
            },
            "name": {
                "type": "string",
                "description": "Name for the shortcut (should match #define name in code)"
            }
        },
        "required": ["code", "name"]
    }
)


async def execute_create_shortcut(
    code: str,
    name: str
) -> tuple[bool, str]:
    """
    Execute create shortcut operation.
    
    Args:
        code: Cherri source code
        name: Name for the shortcut
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    from apple_shortcut_mcp.cherri_helper import create_and_import_shortcut
    
    if not code:
        return False, "Error: No Cherri code provided"
    
    if not name:
        return False, "Error: No shortcut name provided"
    
    # Validate that name is in the code
    if f'#define name "{name}"' not in code and f"#define name {name}" not in code:
        # Add the name define if not present
        code = f'#define name "{name}"\n{code}'
    
    # Compile and import the shortcut
    return create_and_import_shortcut(code, name, skip_sign=True)


# Synchronous version for compatibility
def sync_execute_create_shortcut(code: str, name: str) -> tuple[bool, str]:
    """Synchronous version of execute_create_shortcut."""
    import asyncio
    
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is running, we can't use this sync version
            return False, "Error: This operation requires async execution"
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(execute_create_shortcut(code, name))
