"""Block 2, first half: call the memory tools over MCP. TODO 6.

    python mcp_server.py &          # in one terminal
    PORT=8001 python mcp_server.py & # and a second instance
    python 01_mcp_client.py

Three things happen here and the third is the one to watch.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from mcp.client import Client

SUBJECT = "A. Muller"


def text_of(result) -> str:
    content = getattr(result, "content", result)
    if isinstance(content, list) and content:
        return getattr(content[0], "text", str(content[0]))
    return str(content)


async def call(port: int, tool: str, **args):
    async with Client(f"http://127.0.0.1:{port}/mcp") as client:
        return await client.call_tool(tool, args)


async def main() -> int:
    """TODO 6. Three steps, and the third has a warning attached.

    1. Connect to :8000 and print the tool catalog. Seeing it arrive over
       HTTP is what makes the boundary real: these tools are not in this
       process.

    2. Call open_case and then remember on :8000. Watch
       artifacts/memory_store.json change while it runs.

    3. Redeem the SAME handle on :8001, the second instance, and recall from
       it.

    The warning: step 3 on its own does not prove the protocol is stateless.
    It would work under the old session-based protocol too, because each
    call opens its own connection and the state is on disk. It shows that a
    file is a file. 02_stateless.py is the demonstration that actually
    distinguishes the two, and it is the next thing you run.
    """
    store = Path(__file__).resolve().parents[3] / "artifacts" / "memory_store.json"

    def facts_on_disk() -> int:
        if not store.exists():
            return 0
        return len(json.loads(store.read_text(encoding="utf-8"))["facts"])

    # 1. The catalog, discovered over HTTP (revision 2026-07-28: no
    #    initialize handshake; the Client sends self-describing requests).
    async with Client("http://127.0.0.1:8000/mcp") as client:
        listed = await client.list_tools()
    tools = getattr(listed, "tools", listed)
    print("Catalog on :8000")
    for tool in tools:
        first = (tool.description or "").strip().splitlines()[0]
        print(f"  {tool.name:<13} {first}")

    # 2. Mint a handle and write a fact on :8000, and watch the file change.
    before = facts_on_disk()
    handle = text_of(await call(8000, "open_case", subject=SUBJECT))
    fact = text_of(await call(8000, "remember", subject=SUBJECT, kind="repair",
                              fact="Reported the heater in flat 3B is broken."))
    after = facts_on_disk()
    print(f"\n:8000 open_case  -> {handle}")
    print(f":8000 remember   -> {fact}")
    print(f"facts in {store.name}: {before} -> {after}")

    # 3. Redeem the SAME handle on the second instance, :8001.
    subject = text_of(await call(8001, "case_subject", handle=handle))
    recalled = await call(8001, "recall", subject=subject, query="heater", k=3)
    print(f"\n:8001 case_subject({handle}) -> {subject}")
    print(f":8001 recall(heater) -> {text_of(recalled)}")

    # The warning from the docstring: this works under session mode too.
    ok = after == before + 1 and subject == SUBJECT
    print(f"\nhandle resolved on a second instance: {ok}")
    print("(not a proof of statelessness: state is on disk and each call "
          "opens its own connection; see 02_stateless.py)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
