
from mcp.server.mcpserver import MCPServer

from openalex_mcp.tools.search import register_search_tools


mcp = MCPServer("openalex-mcp")

register_search_tools(mcp)


if __name__ == "__main__":
    mcp.run(transport="stdio")
