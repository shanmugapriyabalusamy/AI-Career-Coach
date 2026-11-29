"""Read text from PDF, DOCX or TXT resumes."""
from __future__ import annotations
import io
from typing import BinaryIO, Union


def parse_resume(file: Union[BinaryIO, bytes], filename: str) -> str:
    name = filename.lower()
    data = file if isinstance(file, (bytes, bytearray)) else file.read()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    if name.endswith(".docx"):
        import docx
        document = docx.Document(io.BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(parts).strip()
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore").strip()
    raise ValueError("Unsupported file type. Please upload PDF, DOCX or TXT.")
