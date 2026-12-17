"""Optional MCP stdio adapter for external MCP-compatible clients.
Install requirements-mcp.txt before running. The web demo uses local calls,
not this adapter. No mutations are exposed.
"""
from mcp.server.fastmcp import FastMCP
from .core import get_billing, get_contract, get_closing, catalog

mcp = FastMCP('Finance Agents Lab — synthetic read-only tools')

@mcp.tool()
def customer_directory() -> dict:
    """List fictional customers and the fixture snapshot date."""
    return catalog()

@mcp.tool()
def customer_billing_information(customer_id: str) -> dict:
    """Retrieve invoice records for one fictional customer ID."""
    return get_billing(customer_id) or {'error':'Customer not found'}

@mcp.tool()
def contract_information(customer_id: str) -> dict:
    """Retrieve contractual payment terms for one fictional customer ID."""
    return get_contract(customer_id) or {'error':'Customer not found'}

@mcp.tool()
def closing_information(entity: str | None = None) -> list[dict]:
    """Retrieve synthetic closing records, optionally by legal entity."""
    return get_closing(entity)

if __name__=='__main__': mcp.run(transport='stdio')
