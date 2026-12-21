"""Official MCP SDK stdio server. stdout is reserved for protocol messages."""
import os
from pathlib import Path
from threading import RLock
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from core import Lookup, InputError
from qa_snapshot import lookup_status

mcp = FastMCP('nightcap-eqemu')
lookup = Lookup(os.environ.get('NIGHTCAP_WORKSPACE', Path(__file__).resolve().parents[2]))
lock = RLock()
read_only = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)


def run(operation, *args):
    try:
        with lock:
            return operation(*args)
    except InputError as error:
        return {'error': str(error), 'available': False}
    except Exception:
        return {'error': 'Lookup unavailable. Check profile configuration, database connectivity and workspace paths privately.', 'available': False}


@mcp.tool(annotations=read_only)
def lookup_spell(query: str, environment: str, detail: bool = False, limit: int = 5, refresh_sources: bool = False) -> dict:
    """Spell ID/literal name: effects, class gates, components, item sources and recourse. Environment: local/production."""
    return run(lookup.content, 'spell', query, environment, detail, limit, refresh_sources)


@mcp.tool(annotations=read_only)
def lookup_item(query: str, environment: str, detail: bool = False, limit: int = 5) -> dict:
    """Item ID/literal name: restrictions, stats, effects, vendors and loot-source candidates."""
    return run(lookup.content, 'item', query, environment, detail, limit)


@mcp.tool(annotations=read_only)
def lookup_npc(query: str, environment: str, detail: bool = False, limit: int = 5) -> dict:
    """NPC ID/literal name: appearance, spawn zones/versions, loot, merchants and quest file candidates."""
    return run(lookup.content, 'npc', query, environment, detail, limit)


@mcp.tool(annotations=read_only)
def lookup_aa(query: str, environment: str, detail: bool = False, limit: int = 5) -> dict:
    """AA ability ID/literal name: distinct rank IDs, rank chain, effects and prerequisites; no player data."""
    return run(lookup.content, 'aa', query, environment, detail, limit)


@mcp.tool(annotations=read_only)
def lookup_quest_api(method: str, language: str = 'perl', limit: int = 5) -> dict:
    """Find exact exported Perl/Lua bindings and source locations instead of assuming C++ names."""
    return run(lookup.quest_api, method, language, limit)


@mcp.tool(annotations=read_only)
def lookup_reload(changed: str, environment: str) -> dict:
    """Cache/reload guidance with separate local/OVH supervision. Executes nothing."""
    return run(lookup.reload, changed, environment)


@mcp.tool(annotations=read_only)
def search_eqemu(query: str, scope: str = 'docs', limit: int = 5) -> dict:
    """Indexed documentation words or literal source/quests: bounded excerpts, paths, lines and freshness."""
    return run(lookup.search, query, scope, limit)


@mcp.tool(annotations=read_only)
def lookup_qa(criterion: str) -> dict:
    """Check a local Nightcap QA criterion such as DS-01. No player notes, paths or runtime access."""
    return run(lookup_status, lookup.root, criterion)


if __name__ == '__main__':
    mcp.run(transport='stdio')
