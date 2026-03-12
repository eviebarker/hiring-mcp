"""
hiring-mcp — MCP server for a mock hiring pipeline.

Reads candidate data from candidates.csv on startup and exposes it via
6 tools. Can be used with the included terminal client (client.py) or
connected to Claude Desktop — both use stdio transport.
"""

import csv
from pathlib import Path
from collections import Counter
from mcp.server.fastmcp import FastMCP

# ---------------------------------------------------------------------------
# Server initialisation
# ---------------------------------------------------------------------------

mcp = FastMCP(
    name="hiring-mcp",
    instructions=(
        "You have access to a hiring pipeline database. "
        "Use the available tools to look up candidates, filter by status, "
        "retrieve full profiles, and summarise the pipeline."
    ),
)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
CSV_PATH = Path(__file__).parent / "candidates.csv"


def _load_candidates() -> list[dict]:
    """Read candidates.csv and return a list of row dicts with stripped keys/values."""
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [
            {k.strip(): v.strip() for k, v in row.items()}
            for row in reader
        ]


# Load once at startup and keep in memory.
CANDIDATES: list[dict] = _load_candidates()

# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def get_all_candidates() -> list[dict]:
    """Return every candidate in the pipeline as a list of objects."""
    return CANDIDATES

@mcp.tool()
def get_candidate_by_name(name: str) -> list[dict]:
    """
    Search for candidates whose name contains the given string (case-insensitive).

    Args:
        name: Full or partial candidate name to search for.

    Returns:
        A list of matching candidate objects, or an empty list if none found.
    """
    query = name.strip().lower()
    matches = [c for c in CANDIDATES if query in c["name"].lower()]
    return matches


@mcp.tool()
def filter_candidates_by_status(status: str) -> list[dict]:
    """
    Return all candidates with a given pipeline status.

    Args:
        status: One of "applied", "interviewing", "offer", or "rejected".

    Returns:
        A list of matching candidate objects, or an empty list if none found.
    """
    query = status.strip().lower()
    valid_statuses = {"applied", "interviewing", "offer", "rejected"}

    if query not in valid_statuses:
        # Return a descriptive error dict so the LLM can relay the problem.
        return [
            {
                "error": f"Unknown status '{status}'. "
                f"Valid options are: {', '.join(sorted(valid_statuses))}."
            }
        ]

    return [c for c in CANDIDATES if c["status"].lower() == query]


@mcp.tool()
def get_candidate_profile(candidate_id: str) -> dict:
    """
    Retrieve the full profile for a specific candidate by their ID.

    Args:
        candidate_id: The numeric ID of the candidate (as a string).

    Returns:
        The candidate object, or an error dict if the ID is not found.
    """
    target_id = candidate_id.strip()
    for candidate in CANDIDATES:
        if candidate["id"] == target_id:
            return candidate

    return {"error": f"No candidate found with ID '{candidate_id}'."}


@mcp.tool()
def filter_candidates_by_role(role: str) -> list[dict]:
    """
    Return all candidates applying for a given role (case-insensitive, partial match).

    Args:
        role: Role to search for, e.g. "engineer", "designer", "product manager".

    Returns:
        A list of matching candidate objects, or an empty list if none found.
    """
    query = role.strip().lower()
    return [c for c in CANDIDATES if query in c["role"].lower()]


@mcp.tool()
def summarise_pipeline() -> dict:
    """
    Return a summary of the hiring pipeline: total candidates and a count
    breakdown by status.

    Returns:
        A dict with 'total' and 'by_status' keys.
    """
    status_counts = Counter(c["status"].lower() for c in CANDIDATES)
    return {
        "total": len(CANDIDATES),
        "by_status": dict(status_counts),
    }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Run using stdio transport — required for Claude Desktop integration.
    mcp.run(transport="stdio")
