#!/usr/bin/env python3
"""
Lightweight zero-dependency Streamable HTTP client for Autodesk Fusion 360 MCP Server.

Usage:
    python scripts/fusion_mcp_client.py ping
    python scripts/fusion_mcp_client.py list-tools
    python scripts/fusion_mcp_client.py script examples/check_document.py
    python scripts/fusion_mcp_client.py screenshot out.png --direction iso-top-right
    python scripts/fusion_mcp_client.py call fusion_mcp_read '{"queryType":"document","operation":"recent"}'
"""

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_MCP_URL = os.environ.get("FUSION_MCP_URL", "http://127.0.0.1:27182/mcp")


def post_rpc(url: str, payload: dict, session_id: str | None = None, timeout: int = 120):
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session_id:
        headers["MCP-Session-Id"] = session_id

    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        sid = resp.headers.get("MCP-Session-Id") or session_id
        body = resp.read().decode("utf-8", errors="replace").strip()
        if not body:
            return None, sid
        if body.startswith("event:") or body.startswith("data:"):
            lines = [line[5:].strip() for line in body.splitlines() if line.startswith("data:")]
            return (json.loads(lines[-1]) if lines else None), sid
        return json.loads(body), sid


def init_session(url: str):
    res, sid = post_rpc(
        url,
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "fusion-360-mcp-cli", "version": "1.0.0"},
            },
        },
        timeout=10,
    )
    try:
        post_rpc(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid, timeout=10)
    except Exception:
        pass
    return res, sid


def main():
    parser = argparse.ArgumentParser(description="CLI helper for Autodesk Fusion 360 MCP Server")
    parser.add_argument("--url", default=DEFAULT_MCP_URL, help=f"MCP endpoint (default: {DEFAULT_MCP_URL})")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ping", help="Check connection and server metadata")
    sub.add_parser("list-tools", help="List available MCP tools exposed by Fusion 360")

    p_script = sub.add_parser("script", help="Execute a Fusion 360 Python API script file")
    p_script.add_argument("path", help="Path to Python script containing def run(_context: str)")
    p_script.add_argument("--read-only", action="store_true", help="Run in read-only mode")

    p_shot = sub.add_parser("screenshot", help="Capture a viewport screenshot from Fusion 360")
    p_shot.add_argument("output", help="Output PNG path")
    p_shot.add_argument("--direction", default="iso-top-right", help="Camera view direction (top, front, iso-top-right, etc.)")
    p_shot.add_argument("--width", type=int, default=1600)
    p_shot.add_argument("--height", type=int, default=1000)

    p_call = sub.add_parser("call", help="Invoke any MCP tool directly with JSON arguments")
    p_call.add_argument("tool_name", help="MCP tool name")
    p_call.add_argument("arguments", nargs="?", default="{}", help="JSON object string or @file.json")

    args = parser.parse_args()

    try:
        init_res, sid = init_session(args.url)
    except urllib.error.URLError as exc:
        print(f"[ERROR] Failed to connect to {args.url}: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.cmd == "ping":
        print(json.dumps(init_res, indent=2))
        return

    if args.cmd == "list-tools":
        res, _ = post_rpc(args.url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}, sid)
        tools = (res or {}).get("result", {}).get("tools", [])
        for tool in tools:
            props = list(tool.get("inputSchema", {}).get("properties", {}).keys())
            print(f"- {tool['name']} ({', '.join(props)})")
        return

    if args.cmd == "script":
        with open(args.path, "r", encoding="utf-8") as f:
            src = f.read()
        obj = {"script": src}
        if args.read_only:
            obj["readOnly"] = True
        res, _ = post_rpc(
            args.url,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "fusion_mcp_execute",
                    "arguments": {"featureType": "script", "object": obj},
                },
            },
            sid,
        )
        for item in (res or {}).get("result", {}).get("content", []):
            if item.get("type") == "text":
                print(item["text"])
        return

    if args.cmd == "screenshot":
        res, _ = post_rpc(
            args.url,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "fusion_mcp_read",
                    "arguments": {
                        "queryType": "screenshot",
                        "direction": args.direction,
                        "width": args.width,
                        "height": args.height,
                        "transparentBackground": False,
                    },
                },
            },
            sid,
        )
        for item in (res or {}).get("result", {}).get("content", []):
            if item.get("type") == "image":
                with open(args.output, "wb") as f:
                    f.write(base64.b64decode(item["data"]))
                print(f"Saved screenshot to {args.output}")
                return
        print(json.dumps(res, indent=2))
        return

    if args.cmd == "call":
        raw = args.arguments
        if raw.startswith("@"):
            with open(raw[1:], "r", encoding="utf-8") as f:
                tool_args = json.load(f)
        else:
            tool_args = json.loads(raw)
        res, _ = post_rpc(
            args.url,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": args.tool_name, "arguments": tool_args},
            },
            sid,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
