from pathlib import Path
from typing import Type

import pdfplumber
from pydantic import BaseModel, Field

from crewai.tools import BaseTool

# Project root: src/content_publisher/tools/ -> three levels up.
BOOK_PDF = Path(__file__).resolve().parents[3] / "inputs" / "alçadescampanars2.pdf"
MAX_CHARS = 20_000


class BookSectionInput(BaseModel):
    """Input schema for BookSectionTool."""

    pages: str = Field(
        ...,
        description="PDF page range to read, as 'start-end' (e.g. '23-24') or a single page (e.g. '23').",
    )


class BookSectionTool(BaseTool):
    name: str = "Book section reader"
    description: str = (
        "Reads the text of a page range of the book about the bell towers of Catalonia. "
        "Input is a PDF page range such as '23-24'. Returns the text of those pages."
    )
    args_schema: Type[BaseModel] = BookSectionInput

    def _run(self, pages: str) -> str:
        start, _, end = pages.strip().partition("-")
        first = int(start)
        last = int(end) if end else first
        if first < 1 or last < first:
            return f"Invalid page range '{pages}'. Use 'start-end' with start >= 1."

        with pdfplumber.open(BOOK_PDF) as pdf:
            if last > len(pdf.pages):
                return f"The book has {len(pdf.pages)} pages; '{pages}' is out of range."
            parts = []
            for number in range(first, last + 1):
                text = pdf.pages[number - 1].extract_text() or ""
                parts.append(f"--- PDF page {number} ---\n{text}")

        output = "\n\n".join(parts)
        if len(output) > MAX_CHARS:
            output = output[:MAX_CHARS] + "\n[truncated: request a smaller page range]"
        return output
