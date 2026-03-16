"""Load and extract text from PDF and DOCX documents."""

import os
import re
from pathlib import Path
from typing import Optional


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using PyPDF2."""
    try:
        import PyPDF2

        text_parts = []
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"[Page {page_num}]\n{page_text}")
        return "\n\n".join(text_parts)
    except Exception as e:
        return f"[Error reading PDF: {e}]"


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    try:
        from docx import Document

        doc = Document(file_path)
        parts = []

        for para in doc.paragraphs:
            if para.text.strip():
                if para.style.name.startswith("Heading"):
                    parts.append(f"\n## {para.text}\n")
                else:
                    parts.append(para.text)

        for table in doc.tables:
            table_rows = []
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                table_rows.append(" | ".join(cells))
            if table_rows:
                parts.append("\n[Table]\n" + "\n".join(table_rows) + "\n")

        return "\n".join(parts)
    except Exception as e:
        return f"[Error reading DOCX: {e}]"


def load_document(file_path: str) -> dict:
    """Load a document and return its metadata and content."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        content = extract_text_from_pdf(file_path)
        doc_type = "PDF"
    elif ext in (".docx", ".doc"):
        content = extract_text_from_docx(file_path)
        doc_type = "DOCX"
    else:
        return {"error": f"Unsupported file type: {ext}"}

    return {
        "name": path.name,
        "path": str(path),
        "type": doc_type,
        "size_bytes": path.stat().st_size,
        "content": content,
        "word_count": len(content.split()),
    }


def list_documents(docs_dir: str) -> list[dict]:
    """List all PDF and DOCX files in the documents directory."""
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        return []

    documents = []
    for ext in ("*.pdf", "*.docx", "*.doc"):
        for file_path in sorted(docs_path.glob(ext)):
            stat = file_path.stat()
            documents.append(
                {
                    "name": file_path.name,
                    "path": str(file_path),
                    "type": "PDF" if file_path.suffix.lower() == ".pdf" else "DOCX",
                    "size_bytes": stat.st_size,
                }
            )
    return documents


def search_in_text(text: str, query: str, context_chars: int = 300) -> list[str]:
    """Find query occurrences in text and return surrounding context snippets."""
    snippets = []
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    for match in pattern.finditer(text):
        start = max(0, match.start() - context_chars)
        end = min(len(text), match.end() + context_chars)
        snippet = text[start:end].strip()
        # Add ellipsis if truncated
        if start > 0:
            snippet = "..." + snippet
        if end < len(text):
            snippet = snippet + "..."
        snippets.append(snippet)
    return snippets


def search_documents(docs_dir: str, query: str, context_chars: int = 300) -> list[dict]:
    """Search for a query across all documents, returning matching excerpts."""
    results = []
    for doc_info in list_documents(docs_dir):
        doc = load_document(doc_info["path"])
        if "error" in doc:
            continue
        snippets = search_in_text(doc["content"], query, context_chars)
        if snippets:
            results.append(
                {
                    "document": doc_info["name"],
                    "type": doc_info["type"],
                    "match_count": len(snippets),
                    "excerpts": snippets[:5],  # max 5 excerpts per doc
                }
            )
    return results
