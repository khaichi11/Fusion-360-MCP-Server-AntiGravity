# Fusion 360 MCP Server Plugin for Antigravity

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Spec](https://img.shields.io/badge/MCP-2025--03--26%20Streamable%20HTTP-2ea44f.svg)](https://modelcontextprotocol.io/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-lightgrey.svg)](#quick-start)

Connect **Autodesk Fusion 360** to **Antigravity** over the Model Context Protocol (**Streamable HTTP**) so you can generate parametric 3D models, inspect assemblies, run CAD interference checks, capture viewport screenshots, and export ready-to-print STL files directly from chat.

```mermaid
flowchart LR
    A["Antigravity"] <-->|"MCP Streamable HTTP<br/>http://127.0.0.1:27182/mcp"| B["Fusion 360 MCP Adapter"]
    B <-->|"Fusion Python API<br/>(adsk.core / adsk.fusion)"| C["Active Fusion 360 Design"]
```

---

## Why Use This Plugin?

- **1-Minute Setup** — One-command installers for Windows (`install.ps1`) and macOS/Linux (`install.sh`) configure Antigravity's global plugin directory automatically.
- **Parametric CAD from Natural Language** — Build sketches, extrusions, modeled ISO/trapezoidal threads, multi-component assemblies, and 3D-printable build plates without clicking through dozens of dialogs.
- **Automated Verification** — Run timeline health checks, CAD solid interference analysis (`analyzeInterference`), and capture top/isometric viewport screenshots directly through MCP.
- **Zero-Dependency CLI Included** — Comes with [`scripts/fusion_mcp_client.py`](scripts/fusion_mcp_client.py) (Python standard library only) for testing connectivity, listing tools, executing Fusion API scripts, or grabbing screenshots from any terminal.
- **Clean Toggle Control** — Installed as an isolated Antigravity plugin (`~/.gemini/config/plugins/fusion-360`), so you can enable, disable, or uninstall it cleanly from Antigravity's Customizations page.

---

## Prerequisites

1. **Autodesk Fusion 360** installed with a valid license and its local MCP Server running (default endpoint: `http://127.0.0.1:27182/mcp`).
2. **Antigravity** installed on Windows or macOS.
3. *(Optional)* **Python 3.10+** if you want to use the standalone CLI helper in `scripts/`.

---

## Quick Start

### Windows (PowerShell)

```powershell
git clone https://github.com/khaichi11/Fusion-360-MCP-Server-AntiGravity.git
cd Fusion-360-MCP-Server-AntiGravity
.\install.ps1
```

Using a custom port or host?

```powershell
.\install.ps1 -Endpoint "http://127.0.0.1:27182/mcp"
```

### macOS / Linux

```bash
git clone https://github.com/khaichi11/Fusion-360-MCP-Server-AntiGravity.git
cd Fusion-360-MCP-Server-AntiGravity
chmod +x install.sh
./install.sh
```

### Manual Installation (Antigravity)

Copy `plugin.json`, `mcp_config.json`, and `README.md` into:

```text
~/.gemini/config/plugins/fusion-360/
├── plugin.json
├── mcp_config.json
└── README.md
```

Then open Antigravity, start a new chat (or refresh under **Additional Options (...) > MCP Servers**), and make sure Fusion 360 is running.

---

## Use with Other MCP-Compatible AI Clients

Because Fusion 360 exposes a standard **MCP Streamable HTTP** endpoint (`http://127.0.0.1:27182/mcp`), you can also connect it to other AI tools in seconds:

### Claude Code

```bash
claude mcp add --transport http fusion-360 http://127.0.0.1:27182/mcp
```

### Cursor (`~/.cursor/mcp.json` or `.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "fusion-360": {
      "url": "http://127.0.0.1:27182/mcp"
    }
  }
}
```

### VS Code (`.vscode/mcp.json`)

```json
{
  "servers": {
    "fusion-360": {
      "type": "http",
      "url": "http://127.0.0.1:27182/mcp"
    }
  }
}
```

### Windsurf / Gemini CLI / Other MCP Clients

Add the following entry to your client's `mcp_config.json` or `settings.json`:

```json
{
  "mcpServers": {
    "fusion-360": {
      "url": "http://127.0.0.1:27182/mcp"
    }
  }
}
```

---

## Example Prompts to Try in Antigravity

- *"Inspect the active Fusion 360 document and report any timeline warnings or errors."*
- *"Create a parametric 3D-printable L-bracket (60 × 40 × 5 mm) with chamfered edges and M4 countersunk holes, then export it as an STL."*
- *"Design a folding 3D-printable gauge with modeled TR8x1.5 threads, run a CAD interference check, and lay out the parts on a 180 × 180 mm build plate."*
- *"Take a top and isometric screenshot of the current assembly so I can verify clearances."*

---

## Standalone CLI Helper

Use [`scripts/fusion_mcp_client.py`](scripts/fusion_mcp_client.py) to test or automate your Fusion 360 MCP server directly from the terminal (zero third-party pip packages required):

```bash
# 1. Verify connection and protocol version
python scripts/fusion_mcp_client.py ping

# 2. List all MCP tools exposed by Fusion 360
python scripts/fusion_mcp_client.py list-tools

# 3. Run the included read-only document & timeline health checker
python scripts/fusion_mcp_client.py script examples/check_document.py --read-only

# 4. Capture a 1600x1000 isometric viewport screenshot
python scripts/fusion_mcp_client.py screenshot preview.png --direction iso-top-right
```

Set `FUSION_MCP_URL` (or pass `--url`) if your server listens on a different address.

---

## Repository Layout

```text
.
├── plugin.json                 # Antigravity plugin manifest
├── mcp_config.json             # Streamable HTTP MCP server configuration
├── install.ps1                 # Windows installer + live connectivity check
├── install.sh                  # macOS / Linux installer + live connectivity check
├── scripts/
│   └── fusion_mcp_client.py    # Zero-dependency Streamable HTTP CLI client
├── examples/
│   └── check_document.py       # Read-only Fusion API timeline & document checker
├── LICENSE                     # MIT License
└── README.md
```

---

## Troubleshooting

| Issue | Fix |
| :--- | :--- |
| **Connection refused on `127.0.0.1:27182`** | Launch Autodesk Fusion 360 and verify that the MCP server/add-in is running and listening on port `27182`. |
| **Tools do not appear in Antigravity** | Start a fresh conversation or refresh **Additional Options (...) > MCP Servers**, and confirm the `fusion-360` plugin is enabled under **Customizations**. |
| **Script fails while a Fusion dialog is open** | Close any open modal dialog in Fusion 360 before running design-modifying scripts (read-only scripts work while dialogs are open). |

---

## Disclaimer & License

This is an independent open-source community integration and is **not** affiliated with, sponsored by, or endorsed by Autodesk, Inc. or Google LLC. *Autodesk* and *Fusion 360* are registered trademarks of Autodesk, Inc. No proprietary Autodesk binaries or SDK files are distributed in this repository; users must provide their own validly licensed copy of Autodesk Fusion.

Released under the [MIT License](LICENSE).
