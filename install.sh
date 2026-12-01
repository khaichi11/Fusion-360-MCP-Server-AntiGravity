#!/usr/bin/env bash
set -euo pipefail

ENDPOINT="${1:-http://127.0.0.1:27182/mcp}"
PLUGIN_DIR="${HOME}/.gemini/config/plugins/fusion-360"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "${PLUGIN_DIR}"
cp "${SCRIPT_DIR}/plugin.json" "${PLUGIN_DIR}/plugin.json"
cp "${SCRIPT_DIR}/README.md" "${PLUGIN_DIR}/README.md"

cat > "${PLUGIN_DIR}/mcp_config.json" <<EOF
{
  "mcpServers": {
    "fusion-360": {
      "url": "${ENDPOINT}"
    }
  }
}
EOF

echo ""
echo "[OK] Installed Fusion 360 MCP plugin to: ${PLUGIN_DIR}"
echo "     Endpoint: ${ENDPOINT}"
echo ""

echo "Checking Fusion 360 MCP server connectivity..."
if curl -sS --max-time 3 -X POST "${ENDPOINT}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"installer-check","version":"1.0.0"}}}' \
  | grep -q '"protocolVersion"'; then
  echo "[OK] Connected to Fusion 360 MCP server at ${ENDPOINT}"
else
  echo "[!] Could not reach ${ENDPOINT} right now."
  echo "    Make sure Autodesk Fusion 360 is open with the MCP Server enabled, then refresh MCP Servers in Antigravity."
fi

echo ""
echo "Next step: Open Antigravity -> Additional Options (...) -> MCP Servers (or start a new chat)."
