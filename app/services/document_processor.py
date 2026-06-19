"""
╔══════════════════════════════════════════════════════════════╗
║       AI COMPLIANCE CHECKER - DOCUMENT PROCESSOR             ║
║    Handles PDF, DOCX, and plain text document parsing        ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
from typing import Optional


class DocumentProcessor:
    """
    Processes various document types and extracts text content.
    Supports: .txt, .pdf, .docx, plain text input.
    """

    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from a file based on its extension.
        
        Args:
            file_path: Path to the file.
            
        Returns:
            Extracted text content.
        """
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".txt":
            return DocumentProcessor._read_text_file(file_path)
        elif ext == ".pdf":
            return DocumentProcessor._read_pdf(file_path)
        elif ext in (".docx", ".doc"):
            return DocumentProcessor._read_docx(file_path)
        else:
            # Try reading as plain text
            return DocumentProcessor._read_text_file(file_path)

    @staticmethod
    def _read_text_file(file_path: str) -> str:
        """Read plain text file."""
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def _read_pdf(file_path: str) -> str:
        """Extract text from PDF using PyPDF2."""
        try:
            import PyPDF2
            text = ""
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
            return text.strip()
        except ImportError:
            raise ImportError("PyPDF2 is required for PDF processing. Install with: pip install PyPDF2")

    @staticmethod
    def _read_docx(file_path: str) -> str:
        """Extract text from DOCX using python-docx."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()
        except ImportError:
            raise ImportError("python-docx is required for DOCX processing. Install with: pip install python-docx")