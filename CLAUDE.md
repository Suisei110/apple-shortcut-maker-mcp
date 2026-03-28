# Apple Shortcut Maker MCP - Development Notes

## Project Overview

This is an MCP (Model Context Protocol) server that allows AI assistants to create Apple Shortcuts programmatically using the Cherri programming language.

## Architecture

```
┌─────────────────────────────────────────┐
│   MCP Client (Claude/Cursor/etc)       │
└─────────────────────┬───────────────────┘
                      │ MCP Protocol
                      ▼
┌─────────────────────────────────────────┐
│   MCP Server (Python)                   │
│   - create_shortcut()                   │
│   - duplicate_shortcut()                │
│   - list_shortcuts()                    │
│   - run_shortcut()                      │
└───────┬───────────────────┬─────────────┘
        │                   │
        ▼                   ▼
┌───────────────┐   ┌──────────────────────┐
│ Cherri CLI    │   │ shortcuts CLI        │
│ (.cherri ->   │   │ (list, run, import)  │
│  .shortcut)   │   │                      │
└───────────────┘   └──────────────────────┘
```

## Key Files

| File | Description |
|------|-------------|
| `src/apple_shortcut_mcp/server.py` | Main MCP server implementation |
| `src/apple_shortcut_mcp/cherri_helper.py` | Wrapper for Cherri compiler |
| `src/apple_shortcut_mcp/tools/create.py` | Create shortcut tool |
| `src/apple_shortcut_mcp/tools/duplicate.py` | Duplicate shortcut tool |
| `src/apple_shortcut_mcp/tools/list_shortcuts.py` | List shortcuts tool |
| `src/apple_shortcut_mcp/tools/run.py` | Run shortcut tool |

## Development

### Running the Server

```bash
# Development mode
uv run apple-shortcut-mcp

# With debug output
DEBUG=1 uv run apple-shortcut-mcp
```

### Testing

```bash
# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov
```

## Cherri Code Reference

### Basic Syntax

```javascript
// Variable assignment - use @
@varName = "value"

// Built-in actions
alert("message", "title")
askText("prompt")
askNumber("prompt")
showResult("text")
calculate(math expression)

// Menu
menu "Title:" {
    item "Option 1":
        // action
    item "Option 2":
        // action
}

// Loops
repeat 3 {
    // actions
}

for @item in @list {
    // actions
}
```

### Metadata

```javascript
#define name "Shortcut Name"
#define color blue    // red, orange, yellow, green, blue, purple, gray
#define glyph star   // any SF Symbol name
```

## Important Notes

1. **macOS Only** - This server only works on macOS because it uses the `shortcuts` CLI and Cherri compiler
2. **Cherri Required** - Cherri must be installed: `brew install electrikmilk/cherri/cherri`
3. **Permissions** - Shortcuts needs automation permission in System Settings
4. **Signing** - Shortcuts are automatically signed when compiled with Cherri

## Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `cherri: command not found` | Cherri not in PATH | Add to PATH or use full path |
| `shortcuts: command not found` | Not on macOS | Server requires macOS |
| `Permission denied` | No automation permission | Enable in System Settings |

## Contributing

When contributing:
1. Follow PEP 8 style guide
2. Use type hints where possible
3. Add docstrings to all public functions
4. Include error handling for all CLI calls

## License

MIT - See LICENSE file for details.
