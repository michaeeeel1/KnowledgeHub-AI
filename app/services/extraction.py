from io import BytesIO
from pathlib import Path
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("Supported file types: .txt, .md, .pdf")
    if suffix in {".txt", ".md"}:
        return content.decode("utf-8", errors="replace")

    reader = PdfReader(BytesIO(content))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)
