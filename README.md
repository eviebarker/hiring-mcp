# hiring-mcp

A small MCP server that lets Claude talk to a mock hiring pipeline. Built to get my head around how MCP actually works.

---

## What's this?

I kept reading about MCP and after taking Anthropic's intro to MCP I decided I wanted to build something myself to really get to grips. So I made this — a Python server that loads candidate data from a CSV and exposes it to Claude as tools. You can either run it with a terminal client I wrote (uses the Anthropic API) or wire it up to Claude Desktop.
Claude handles questions like "who's in the pipeline?" or "what stage is Dean Winchester at?" by calling the tools itself. The candidate data is all fake TV characters.

---

## Files

```
hiring-mcp/
├── server.py          # the MCP server — loads the CSV, defines the tools
├── client.py          # terminal chat client using the Anthropic API
├── candidates.csv     # mock candidates (12 TV characters)
├── requirements.txt   # dependencies
└── README.md
```

---

## Setup

Python 3.10+ required.

```bash
cd hiring-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Running it — Option 1: terminal client

The easiest way (how I tested it myself!). Set your API key and run:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
python client.py
```

It'll connect to the server, list the tools, and drop you into a chat:

```
Connecting to hiring-mcp server...
Connected. 5 tools available: get_all_candidates, get_candidate_by_name, ...

Type your question and press Enter. Type 'quit' to exit.
------------------------------------------------------------

You: who is currently interviewing?

Claude: There are 4 candidates in the interviewing stage...
```

`quit` or `Ctrl+C` to exit. It keeps context across turns so follow-up questions work fine.

---

## Running it — Option 2: Claude Desktop

Find the config file:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

Add this (use absolute paths, relative ones won't work):

```json
{
  "mcpServers": {
    "hiring-mcp": {
      "command": "/absolute/path/to/hiring-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/hiring-mcp/server.py"]
    }
  }
}
```

Fully quit and reopen Claude Desktop. If it doesn't connect, check settings > developer for the error logs.

---

## Tools

`get_all_candidates` — returns everyone
`get_candidate_by_name` — partial name search, case-insensitive
`filter_candidates_by_status` — one of `applied`, `interviewing`, `offer`, `rejected`
`filter_candidates_by_role` — partial role search, e.g. "engineer", "designer"
`get_candidate_profile` — full profile by ID
`summarise_pipeline` — count by status

---

## Things to ask

- "summarise the pipeline"
- "who's currently interviewing?"
- "show me Dean Winchester's profile"
- "has anyone got an offer?"
- "search for anyone called Lucy"

---

## Where to take it next

- swap the CSV for SQLite or Postgres
- add write tools (`add_candidate`, `update_status`)
- hook into a real ATS like Greenhouse or Lever
- try exposing the data as MCP resources instead of tools

---

MIT
