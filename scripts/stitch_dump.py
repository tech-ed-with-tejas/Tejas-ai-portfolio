#!/usr/bin/env python3
"""Dump Stitch MCP screen artifacts.

Uses MCP Streamable HTTP transport against https://stitch.googleapis.com/mcp
and downloads images + screen code (if provided by the tool results).

Output:
  - assets/images/stitch/*.png (or whatever URLs provide)
  - stitch_exports/<screen_id>.json (raw tool output)

NOTE:
- This script assumes `mcp` is installed in the active venv.
- Auth token is read from ~/.hermes/.env (MCP_GOOGLE_STITCH_API_KEY).
"""

import asyncio
import json
import os
import re
from pathlib import Path

import httpx


STITCH_MCP_URL = "https://stitch.googleapis.com/mcp"
PROJECT_ID = "3712659806395278940"

SCREEN_IDS = [
    "asset-stub-assets-0b7c05ffba494bffa2b79fddfbe7c39a-1779638821618",
    "c399c54fd7254a3da73ff3cdc8e5bb8f",
    "74492cc8fb194a198e98c317305bca29",
    "f61d7eb81f6e48d5a207eadb86ceee36",
    "db9d61bc237748a7b208bf4e8eb585e5",
    "8efbba36b6894e68b22066e4fb1e4ef6",
    "a33c3aabc9f2402fa9bd4cd2c29eab36",
    "47b0496eb1c04134a2d31944b449a7aa",
    "fbe2122627014fddbf72f856c739ae68",
    "1c32c9b511cf44beb9248f675faed501",
]


def read_stitch_key() -> str:
    env_path = Path("/home/tejas/.hermes/.env")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("MCP_GOOGLE_STITCH_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("MCP_GOOGLE_STITCH_API_KEY not found in ~/.hermes/.env")


def sanitize_filename(s: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9._-]+", "-", s).strip("-")
    return s or "asset"


async def main():
    # Lazy import so the script is readable even without mcp installed.
    from mcp.client.streamable_http import streamable_http_client
    from mcp import ClientSession

    token = read_stitch_key()

    out_dir = Path("stitch_exports")
    img_dir = Path("assets/images/stitch")
    out_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    headers = {"Authorization": f"Bearer {token}"}

    http_client = httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=60)

    # Connect
    async with streamable_http_client(STITCH_MCP_URL, http_client=http_client) as (read, write, _meta):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Basic discovery
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            print("tools:", ", ".join(tool_names))

            async def call(tool_name: str, args: dict):
                res = await session.call_tool(tool_name, args)
                return res

            # Try project fetch (optional, but good sanity)
            try:
                proj = await call("get_project", {"project_id": PROJECT_ID})
                (out_dir / "project.json").write_text(json.dumps(proj.model_dump(), indent=2), encoding="utf-8")
            except Exception as e:
                (out_dir / "project_error.txt").write_text(str(e), encoding="utf-8")

            # Pull each screen
            for sid in SCREEN_IDS:
                print("fetching screen", sid)
                try:
                    screen = await call("get_screen", {"screen_id": sid, "project_id": PROJECT_ID})
                    (out_dir / f"{sanitize_filename(sid)}.json").write_text(
                        json.dumps(screen.model_dump(), indent=2), encoding="utf-8"
                    )

                    # Heuristic: look for URLs in returned content
                    dump = json.dumps(screen.model_dump())
                    urls = sorted(set(re.findall(r"https?://[^\s\"']+", dump)))
                    if urls:
                        (out_dir / f"{sanitize_filename(sid)}.urls.txt").write_text("\n".join(urls) + "\n", encoding="utf-8")

                    # Download any obvious image assets
                    for u in urls:
                        if any(u.lower().split('?',1)[0].endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg"]):
                            name = sanitize_filename(Path(u.split("?",1)[0]).name)
                            dest = img_dir / f"{sanitize_filename(sid)}__{name}"
                            if dest.exists():
                                continue
                            try:
                                async with httpx.AsyncClient(follow_redirects=True, timeout=60) as client:
                                    r = await client.get(u)
                                    r.raise_for_status()
                                    dest.write_bytes(r.content)
                            except Exception as de:
                                # append-style to avoid overwriting previous errors
                                p = out_dir / f"{sanitize_filename(sid)}.download_errors.txt"
                                prev = p.read_text(encoding='utf-8') if p.exists() else ''
                                p.write_text(prev + f"{u}\n{de}\n\n", encoding="utf-8")

                except Exception as e:
                    (out_dir / f"{sanitize_filename(sid)}.error.txt").write_text(str(e), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
