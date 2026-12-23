"""Appelle un des serveurs MCP du projet (voir .mcp.json) depuis la ligne de commande.

Exemples (python = celui de D:/Programmes/blender_mcp/mcp/.venv) :
  python mcp_call.py blender                         liste les outils
  python mcp_call.py unreal list_toolsets            appelle un outil sans argument
  python mcp_call.py blender execute_blender_code @fichier.json
"""
import asyncio
import base64
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamablehttp_client

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


async def talk(session, tool, args):
    info = await session.initialize()
    print("serveur :", info.serverInfo.name, info.serverInfo.version)
    if not tool:
        for t in (await session.list_tools()).tools:
            print(" -", t.name, ":", (t.description or "").strip().split("\n")[0][:110])
        return 0
    r = await session.call_tool(tool, args)
    for i, c in enumerate(r.content):
        if c.type == "text":
            print(c.text[:12000])
        elif c.type == "image":
            p = os.path.join(ROOT, "Saved", "mcp_%s_%d.png" % (tool, i))
            with open(p, "wb") as f:
                f.write(base64.b64decode(c.data))
            print("image :", p)
    return 1 if r.isError else 0


async def main():
    with open(os.path.join(ROOT, ".mcp.json"), encoding="utf-8-sig") as f:
        cfg = json.load(f)["mcpServers"][sys.argv[1]]
    tool = sys.argv[2] if len(sys.argv) > 2 else None
    raw = sys.argv[3] if len(sys.argv) > 3 else "{}"
    if raw.startswith("@"):
        with open(raw[1:], encoding="utf-8-sig") as f:
            raw = f.read()
    args = json.loads(raw)
    if "url" in cfg:
        async with streamablehttp_client(cfg["url"]) as (r, w, _):
            async with ClientSession(r, w) as s:
                return await talk(s, tool, args)
    p = StdioServerParameters(command=cfg["command"], args=cfg["args"], env={**os.environ, **cfg.get("env", {})})
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            return await talk(s, tool, args)


sys.exit(asyncio.run(main()))
