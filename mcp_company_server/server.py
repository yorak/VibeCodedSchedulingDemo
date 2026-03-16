"""
MCP Server — Company Knowledge Base

Exposes company documents (PDF / DOCX) as a set of MCP tools so that any
MCP-compatible AI assistant can query them.

Tools
-----
list_documents        – list all available documents in the docs folder
get_document_content  – return the full extracted text of one document
search_documents      – keyword search across all documents with excerpts
"""

import os
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

from .document_loader import (
    list_documents,
    load_document,
    search_documents,
)

# Resolve docs directory relative to this file's location by default,
# but allow override via COMPANY_DOCS_DIR environment variable.
_DEFAULT_DOCS_DIR = str(Path(__file__).parent.parent / "docs")
DOCS_DIR = os.environ.get("COMPANY_DOCS_DIR", _DEFAULT_DOCS_DIR)

server = Server("company-knowledge-base")


# ---------------------------------------------------------------------------
# Tool: list_documents
# ---------------------------------------------------------------------------

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="list_documents",
            description=(
                "List all company documents available in the knowledge base. "
                "Returns file names, types (PDF/DOCX), and sizes."
            ),
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        types.Tool(
            name="get_document_content",
            description=(
                "Retrieve the full extracted text content of a specific company document. "
                "Use list_documents first to get valid document names."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "document_name": {
                        "type": "string",
                        "description": "The file name of the document (e.g. 'annual_report_2024.pdf').",
                    }
                },
                "required": ["document_name"],
            },
        ),
        types.Tool(
            name="search_documents",
            description=(
                "Search for a keyword or phrase across all company documents. "
                "Returns matching excerpts with surrounding context from each document."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The keyword or phrase to search for.",
                    },
                    "context_chars": {
                        "type": "integer",
                        "description": (
                            "Number of characters of context to include around each match "
                            "(default: 300)."
                        ),
                        "default": 300,
                    },
                },
                "required": ["query"],
            },
        ),
    ]


# ---------------------------------------------------------------------------
# Tool call handler
# ---------------------------------------------------------------------------

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict
) -> list[types.TextContent]:

    if name == "list_documents":
        docs = list_documents(DOCS_DIR)
        if not docs:
            text = (
                f"No documents found in the knowledge base directory: {DOCS_DIR}\n"
                "Add PDF or DOCX files to that directory and restart the server."
            )
        else:
            lines = [f"Found {len(docs)} document(s) in the knowledge base:\n"]
            for d in docs:
                size_kb = d["size_bytes"] / 1024
                lines.append(f"  • {d['name']}  [{d['type']}]  {size_kb:.1f} KB")
            text = "\n".join(lines)
        return [types.TextContent(type="text", text=text)]

    elif name == "get_document_content":
        doc_name = arguments.get("document_name", "").strip()
        if not doc_name:
            return [types.TextContent(type="text", text="Error: document_name is required.")]

        # Resolve the full path safely (prevent path traversal)
        docs_path = Path(DOCS_DIR).resolve()
        target = (docs_path / doc_name).resolve()
        if not str(target).startswith(str(docs_path)):
            return [types.TextContent(type="text", text="Error: invalid document path.")]

        if not target.exists():
            available = [d["name"] for d in list_documents(DOCS_DIR)]
            hint = ", ".join(available) if available else "(none)"
            return [types.TextContent(
                type="text",
                text=f"Document '{doc_name}' not found.\nAvailable documents: {hint}",
            )]

        doc = load_document(str(target))
        if "error" in doc:
            return [types.TextContent(type="text", text=f"Error loading document: {doc['error']}")]

        header = (
            f"Document: {doc['name']}\n"
            f"Type: {doc['type']}\n"
            f"Words: {doc['word_count']}\n"
            f"{'─' * 60}\n\n"
        )
        return [types.TextContent(type="text", text=header + doc["content"])]

    elif name == "search_documents":
        query = arguments.get("query", "").strip()
        if not query:
            return [types.TextContent(type="text", text="Error: query is required.")]

        context_chars = int(arguments.get("context_chars", 300))
        results = search_documents(DOCS_DIR, query, context_chars)

        if not results:
            return [types.TextContent(
                type="text",
                text=f"No matches found for '{query}' across the knowledge base.",
            )]

        lines = [f"Search results for '{query}':\n"]
        for r in results:
            lines.append(f"\n📄 {r['document']} ({r['match_count']} match(es))")
            lines.append("─" * 50)
            for i, excerpt in enumerate(r["excerpts"], 1):
                lines.append(f"\n[Excerpt {i}]\n{excerpt}")
        return [types.TextContent(type="text", text="\n".join(lines))]

    else:
        return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
