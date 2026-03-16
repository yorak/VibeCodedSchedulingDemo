# VibeCodedSchedulingDemo

For course demonstration purposes, let's vibe code an optimization solver.

---

## Company Knowledge-Base MCP Server

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that
lets any MCP-compatible AI assistant query a pile of company documents (PDF and
DOCX files) using three simple tools.

### Project layout

```
.
├── mcp_company_server/
│   ├── __init__.py
│   ├── server.py          # MCP server (tools definition + handlers)
│   └── document_loader.py # PDF / DOCX text extraction and search
├── docs/                  # Drop your company documents here
│   ├── company_overview.docx
│   ├── product_catalogue.docx
│   ├── employee_handbook.pdf
│   └── annual_report_2024.pdf
├── create_sample_docs.py  # Generates the sample documents above
├── main.py                # Entry point
├── requirements.txt
└── README.md
```

### Quick start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) regenerate sample documents
python create_sample_docs.py

# 3. Add your own documents to the docs/ folder
#    Supported: .pdf, .docx

# 4. Run the MCP server (stdio transport)
python main.py
```

The server reads documents from `./docs/` by default. Override with an env var:

```bash
COMPANY_DOCS_DIR=/path/to/your/docs python main.py
```

### MCP tools exposed

| Tool | Description |
|------|-------------|
| `list_documents` | List all PDF/DOCX files in the knowledge base |
| `get_document_content` | Return the full extracted text of one document |
| `search_documents` | Keyword search across all documents with context excerpts |

### Connecting to Claude Desktop

Add the following to your Claude Desktop config
(`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS,
`%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "company-knowledge-base": {
      "command": "python",
      "args": ["/absolute/path/to/VibeCodedSchedulingDemo/main.py"],
      "env": {
        "COMPANY_DOCS_DIR": "/absolute/path/to/VibeCodedSchedulingDemo/docs"
      }
    }
  }
}
```

### Connecting to Claude Code (CLI)

```bash
claude mcp add company-knowledge-base python /absolute/path/to/main.py
```

### Example interactions

Once connected, you can ask:

- *"What products does the company sell and how are they priced?"*
- *"What is the company's ARR and growth rate?"*
- *"What is the parental leave policy?"*
- *"Who is the CEO and what is her background?"*
- *"Search the documents for information about vehicle routing."*

The AI assistant will call `search_documents` or `get_document_content` behind
the scenes and synthesize the answer from the raw document text.

### Adding your own documents

Simply drop `.pdf` or `.docx` files into the `docs/` directory and restart the
server. No indexing or database required — documents are read on every request.

> **Tip:** For large document collections (100+ files), consider adding a
> vector-search layer (e.g., ChromaDB or Qdrant) on top of the document loader
> for faster semantic search.
