"""Entry point for the AcmeCorp company knowledge-base MCP server."""

import asyncio
from mcp_company_server.server import main

if __name__ == "__main__":
    asyncio.run(main())
