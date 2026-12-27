import os
import re
import unicodedata

from docx import Document
from docx.table import Table
from openpyxl import load_workbook
from pypdf import PdfReader

SUPPORTED = {".pdf", ".docx", ".xlsx"}


def _rows_to_text(rows):
    """يحوّل الجدول لأسطر "العنوان: القيمة" حتى يضل معنى كل رقم معه."""
    rows = [[("" if c is None else str(c).strip()) for c in row] for row in rows]
    rows = [r for r in rows if any(r)]
    header, lines = None, []
    for row in rows:
        filled = [c for c in row if c]
        if header is None:
            if len(filled) >= 2:
                header = row
            else:
                lines.append(" ".join(filled))
            continue
        lines.append(" | ".join(
            f"{header[i]}: {c}" if i < len(header) and header[i] else c
            for i, c in enumerate(row) if c))
    if header and not any("|" in l or ":" in l for l in lines):
        lines.append(" | ".join(c for c in header if c))
    return "\n".join(lines)


# حروف عربية بشكلها المرسوم (ﻣﺎﻛﺮو بدل ماكرو)، وبتطلع من بعض ملفات PDF
_DRAWN_ARABIC = re.compile("[\uFB50-\uFDFF\uFE70-\uFEFC]")
_LATIN_OR_NUMBER = re.compile(r"([A-Za-z0-9](?:[A-Za-z0-9 .,/%+@_-]*[A-Za-z0-9%])?)")


def _fix_arabic_line(line):
    """بيرجّع الحروف لشكلها الطبيعي، وبيصلّح ترتيب الأرقام والإنجليزي بنص السطر."""
    if not _DRAWN_ARABIC.search(line):
        return line
    line = unicodedata.normalize("NFKC", line)
    parts = [p.strip() for p in reversed(_LATIN_OR_NUMBER.split(line)) if p.strip()]
    return re.sub(r"\s+([.,:،؛؟])", r"\1", " ".join(parts))


def extract_text_pdf(path):
    pages = [(p.extract_text() or "") for p in PdfReader(path).pages]
    return "\n".join(_fix_arabic_line(l) for page in pages for l in page.splitlines())


def extract_text_docx(path):
    parts = []
    for block in Document(path).iter_inner_content():
        if isinstance(block, Table):
            parts.append(_rows_to_text([[c.text for c in r.cells] for r in block.rows]))
        elif block.text.strip():
            parts.append(block.text)
    return "\n".join(parts)


def extract_text_excel(path):
    book = load_workbook(path, data_only=True, read_only=True)
    try:
        return "\n\n".join(
            f"{s.title}\n{_rows_to_text(s.iter_rows(values_only=True))}" for s in book.worksheets)
    finally:
        book.close()


def extract_text(path):
    readers = {".pdf": extract_text_pdf, ".docx": extract_text_docx, ".xlsx": extract_text_excel}
    ext = os.path.splitext(path)[1].lower()
    if ext not in readers:
        raise ValueError(f"نوع الملف غير مدعوم: {ext}")
    return readers[ext](path).strip()
