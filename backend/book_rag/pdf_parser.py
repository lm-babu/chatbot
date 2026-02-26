"""
PDF parsing for book/document: extract text and split into hierarchical chunks with metadata.

Detects section headers (SECTION N – Title), subsections (A., B., C.), and numbered clauses.
Each Chunk has text and metadata (section, subsection, clause, page) for ChromaDB and source citations.
Three strategies: parse_hierarchical (preferred), parse_simple_fallback, parse_fixed_size_fallback.
"""
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional

from pypdf import PdfReader


@dataclass
class Chunk:
    """One chunk of text plus metadata (section, subsection, clause, page) for indexing and citations."""
    id: str
    text: str
    metadata: dict  # section, subsection, clause, page


# --- Regex patterns for hierarchical structure ---
# Section header: "SECTION 7 – VACATION" or "SECTION 7 - VACATION"
SECTION_PATTERN = re.compile(r"^\s*SECTION\s+\d+\s*[–\-]\s*(.+)$", re.IGNORECASE)
# Subsection: "A. General", "B. Vacation Accrual"
SUBSECTION_PATTERN = re.compile(r"^\s*([A-Z])\.\s+(.+)$")
# Numbered clause: "1.", "2.", "a.", "b." at start of line
CLAUSE_PATTERN = re.compile(r"^\s*(\d+\.|[a-z]\.)\s+(.+)$", re.MULTILINE)


def extract_text_by_page(pdf_path: Path) -> List[tuple[int, str]]:
    """Extract text per page. Returns list of (page_number_1based, text)."""
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append((i, text))
    return pages


def detect_section(line: str) -> Optional[str]:
    """If line is SECTION N – Title, return title (e.g. 'Vacation')."""
    m = SECTION_PATTERN.match(line.strip())
    return m.group(1).strip() if m else None


def detect_subsection(line: str) -> Optional[tuple[str, str]]:
    """If line is 'A. Title', return ('A', 'Title')."""
    m = SUBSECTION_PATTERN.match(line.strip())
    if not m:
        return None
    letter, title = m.groups()
    return (letter.strip(), title.strip())


def parse_hierarchical(pdf_path: Path) -> List[Chunk]:
    """
    Parse PDF into hierarchical chunks.
    - Section = top level (e.g. Vacation)
    - Subsection = A., B., C. (e.g. Cancellation of Vacation)
    - Clause = 1., 2., a., b. (optional; we keep paragraph-level text)
    - Each chunk gets metadata: section, subsection, clause, page
    """
    pages = extract_text_by_page(pdf_path)
    chunks: List[Chunk] = []
    chunk_id = 0

    current_section = "Vacation"  # default for Section 7
    current_subsection = ""
    current_clause = ""

    for page_num, page_text in pages:
        # Split into lines but keep ability to rejoin paragraphs
        lines = page_text.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not stripped:
                i += 1
                continue

            # Section header
            sec = detect_section(line)
            if sec:
                current_section = sec
                i += 1
                continue

            # Subsection header (A., B., C.)
            sub = detect_subsection(line)
            if sub and len(stripped) < 80:  # short line likely a header
                current_subsection = sub[1]  # e.g. "General"
                i += 1
                continue

            # Clause or body text: collect until next header or empty line
            clause_lines = []
            if stripped:
                clause_lines.append(stripped)
            i += 1
            while i < len(lines):
                next_line = lines[i]
                next_stripped = next_line.strip()
                if not next_stripped:
                    i += 1
                    break
                if detect_section(next_line) or detect_subsection(next_line):
                    break
                clause_lines.append(next_stripped)
                i += 1

            if not clause_lines:
                continue

            text = "\n".join(clause_lines)
            # Optionally detect clause number from first line (1., a., etc.)
            first = clause_lines[0]
            clause_match = re.match(r"^(\d+\.|[a-z]\.)\s+", first)
            clause_label = clause_match.group(1).strip() if clause_match else ""

            chunk_id += 1
            chunks.append(
                Chunk(
                    id=f"chunk_{chunk_id}",
                    text=text,
                    metadata={
                        "section": current_section,
                        "subsection": current_subsection or "General",
                        "clause": clause_label or first[:50],
                        "page": page_num,
                    },
                )
            )

    return chunks


def parse_simple_fallback(pdf_path: Path) -> List[Chunk]:
    """
    Fallback: split by double newlines (or single) and assign section/subsection from context.
    Use when hierarchical parsing yields too few chunks.
    """
    pages = extract_text_by_page(pdf_path)
    chunks = []
    chunk_id = 0
    current_section = "Vacation"
    current_subsection = "General"
    for page_num, page_text in pages:
        # Try double-newline first, then single newline if no blocks
        blocks = re.split(r"\n\s*\n", page_text)
        if len(blocks) <= 1 and page_text.strip():
            blocks = [p.strip() for p in page_text.split("\n") if p.strip()]
        for block in blocks:
            block = block.strip()
            if len(block) < 15:
                continue
            first_line = block.split("\n")[0].strip() if block else ""
            sub = detect_subsection(first_line)
            if sub and len(first_line) < 80:
                current_subsection = sub[1]
            chunk_id += 1
            chunks.append(
                Chunk(
                    id=f"chunk_{chunk_id}",
                    text=block,
                    metadata={
                        "section": current_section,
                        "subsection": current_subsection,
                        "clause": first_line[:60] if first_line else "",
                        "page": page_num,
                    },
                )
            )
    return chunks


def parse_fixed_size_fallback(pdf_path: Path, chunk_size: int = 500, overlap: int = 80) -> List[Chunk]:
    """
    Last-resort fallback: extract text per page and split into fixed-size chunks with overlap.
    Ensures we get chunks whenever the PDF has any extractable text.
    """
    pages = extract_text_by_page(pdf_path)
    chunks = []
    chunk_id = 0
    for page_num, page_text in pages:
        text = page_text.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not text or len(text) < 20:
            continue
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()
            if len(chunk_text) < 10:
                start = end - overlap
                continue
            chunk_id += 1
            chunks.append(
                Chunk(
                    id=f"chunk_{chunk_id}",
                    text=chunk_text,
                    metadata={
                        "section": "Vacation",
                        "subsection": "General",
                        "clause": chunk_text[:60],
                        "page": page_num,
                    },
                )
            )
            start = end - overlap
            if start >= len(text):
                break
    return chunks
