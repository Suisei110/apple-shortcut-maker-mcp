# Setup Guide - Apple Shortcut Maker MCP

This guide will help you set up the Apple Shortcut Maker MCP server on your Mac.

## Prerequisites

### macOS Requirements
- macOS Monterey (12.0) or later
- Command Line Tools for Xcode

### Required Software
1. **Python 3.10+** - Usually pre-installed on macOS
2. **Cherri Compiler** - For compiling Cherri code to .shortcut files
3. **uv** - Python package manager

## Installation Steps

### Step 1: Install Homebrew (if not installed)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Cherri

```bash
brew tap electrikmilk/cherri
brew install electrikmilk/cherri/cherri
```

Verify installation:
```bash
cherri --version
```

### Step 3: Install uv (Python package manager)

```bash
brew install uv
```

### Step 4: Clone and Install the MCP Server

```bash
# Clone the repository
git clone https://github.com/suisei110/apple-shortcut-maker-mcp.git
cd apple-shortcut-maker-mcp

# Install dependencies
uv sync
```

### Step 5: Configure Your MCP Client

#### For Claude Desktop

1. Open Claude Desktop
2. Go to Settings (⌘,)
3. Click on "Developer" 
4. Click "Edit Config"
5. Add the following to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "apple-shortcut-maker": {
      "command": "uv",
      "args": [
        "--directory",
        "/FULL/PATH/TO/apple-shortcut-maker-mcp",
        "run",
        "apple-shortcut-mcp"
      ]
    }
  }
}
```

#### For VS Code / Cursor

1. Open VS Code/Cursor
2. Go to Extensions > MCP Servers
3. Add new configuration:

```json
{
  "mcpServers": {
    "apple-shortcut-maker": {
      "command": "uv",
      "args": [
        "--directory",
        "/FULL/PATH/TO/apple-shortcut-maker-mcp",
        "run",
        "apple-shortcut-mcp"
      ]
    }
  }
}
```

### Step 6: Restart Your MCP Client

After configuring, restart Claude Desktop or VS Code/Cursor to load the new MCP server.

## Verification

### Test Cherri Installation

```bash
cherri --version
# Should output something like: Cherri v2.1.0
```

### Test MCP Server

```bash
cd apple-shortcut-maker-mcp
uv run apple-shortcut-mcp --help
```

### Test in Claude Desktop

Try using one of the tools:
```
List all available shortcuts on my Mac
```

## Common Issues

### Issue: "cherri: command not found"

**Solution:**
```bash
# Check where cherri is installed
which cherri

# If not found, add to PATH
echo 'export PATH="/opt/homebrew/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Issue: "shortcuts: command not found"

**Solution:**
The `shortcuts` CLI is built into macOS. Make sure you're on macOS Monterey+. Check:
```bash
which shortcuts
shortcuts --help
```

### Issue: Permission Denied

**Solution:**
Go to **System Settings > Privacy & Security > Automation** and enable automation for:
- Terminal (or your terminal app)
- Shortcuts

## Updating

To update the MCP server:

```bash
cd apple-shortcut-maker-mcp
git pull origin main
uv sync
```

Restart your MCP client after updating.

## Uninstallation

### Remove from Claude Desktop

Remove the "apple-shortcut-maker" entry from your `claude_desktop_config.json`.

### Remove the repository

```bash
cd ..
rm -rf apple-shortcut-maker-mcp
```

## Support

If you encounter issues:
1. Check the [GitHub Issues](https://github.com/suisei110/apple-shortcut-maker-mcp/issues)
2. Make sure all prerequisites are installed
3. Verify Cherri works: `cherri --version`

---

**Note:** This MCP server only works on macOS as it requires the `shortcuts` CLI and Cherri compiler.
