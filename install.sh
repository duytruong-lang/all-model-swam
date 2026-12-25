#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="$HOME/.gemini/config/plugins/pal-orchestra"

echo "Installing PAL Orchestra plugin into: $TARGET_DIR"

# Locate uvx
UVX_BIN="$(command -v uvx || true)"
if [ -z "$UVX_BIN" ]; then
  for candidate in "$HOME/.local/bin/uvx" "/opt/homebrew/bin/uvx" "/usr/local/bin/uvx"; do
    if [ -x "$candidate" ]; then
      UVX_BIN="$candidate"
      break
    fi
  done
fi

if [ -z "$UVX_BIN" ]; then
  echo "Error: uvx not found. Install uv first: curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"

# Copy plugin assets (exclude git metadata and installer)
for item in plugin.json mcp_config.json orchestra.yaml rules scripts skills; do
  rm -rf "$TARGET_DIR/$item"
  cp -R "$SCRIPT_DIR/$item" "$TARGET_DIR/$item"
done

chmod +x "$TARGET_DIR/scripts/sync-catalog.py"

# Resolve absolute uvx path and user PATH in installed mcp_config.json
python3 - "$TARGET_DIR/mcp_config.json" "$UVX_BIN" "$HOME" <<'PY'
import json, pathlib, sys
cfg_path = pathlib.Path(sys.argv[1])
uvx_bin = sys.argv[2]
home = sys.argv[3]

data = json.loads(cfg_path.read_text(encoding="utf-8"))
pal = data["mcpServers"]["pal"]
pal["command"] = uvx_bin
pal["env"]["PATH"] = f"{home}/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
cfg_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY

# Sync local Codex & Claude catalog into ~/.pal/
python3 "$TARGET_DIR/scripts/sync-catalog.py"

echo ""
echo "Done! Next steps:"
echo "  1. Reload Antigravity App (or refresh Plugins / MCP Servers)."
echo "  2. Verify 'PAL Orchestra' is enabled in Plugins Manager and 'clink' is listed under pal-orchestra_pal."
echo "  3. Type /pal in chat to open the Master Menu Picker."
