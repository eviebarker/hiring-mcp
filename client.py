"""
Terminal client for hiring-mcp.

Spins up server.py as a subprocess, connects to it over stdio, and
starts an interactive chat loop using the Claude API. Claude picks up
the MCP tools automatically — just ask questions in plain English.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python client.py
"""
import asyncio
import os
import sys
from pathlib import Path
import anthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

SERVER_SCRIPT = Path(__file__).parent / "server.py"
PYTHON = Path(__file__).parent / ".venv" / "bin" / "python"
MODEL = "claude-opus-4-6"
SYSTEM_PROMPT = """\
You are a helpful hiring assistant with access to a live candidate pipeline.
Use the available tools to answer questions accurately — don't guess at
candidate details when you can look them up. Be concise but informative.\
"""

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


async def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit("Error: ANTHROPIC_API_KEY environment variable is not set.")

    client = anthropic.AsyncAnthropic(api_key=api_key)

    server_params = StdioServerParameters(
        command=str(PYTHON),
        args=[str(SERVER_SCRIPT)],
    )

    print("Connecting to hiring-mcp server...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Discover tools from the MCP server
            tools_result = await session.list_tools()
            tools = [async_mcp_tool(t, session) for t in tools_result.tools]

            print(f"Connected. {len(tools)} tools available: "
                  f"{', '.join(t.name for t in tools_result.tools)}")
            print("\nType your question and press Enter. Type 'quit' to exit.\n")
            print("-" * 60)

            messages: list[dict] = []

            while True:
                # Read user input
                try:
                    user_input = input("\nYou: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nGoodbye!")
                    break

                if not user_input:
                    continue
                if user_input.lower() in {"quit", "exit", "q"}:
                    print("Goodbye!")
                    break

                messages.append({"role": "user", "content": user_input})

                # Run Claude with the MCP tools — tool runner handles the loop
                runner = client.beta.messages.tool_runner(
                    model=MODEL,
                    max_tokens=2048,
                    system=SYSTEM_PROMPT,
                    messages=messages,
                    tools=tools,
                )

                # Collect the final assistant message
                final_message = None
                async for msg in runner:
                    final_message = msg

                if final_message is None:
                    print("Claude: (no response)")
                    continue

                # Extract and print the text response
                reply_text = ""
                for block in final_message.content:
                    if hasattr(block, "text"):
                        reply_text += block.text

                print(f"\nClaude: {reply_text}")

                # Append the assistant turn for multi-turn context
                messages.append({"role": "assistant", "content": reply_text})


if __name__ == "__main__":
    asyncio.run(main())
