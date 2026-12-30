import sys
from pathlib import Path

import pdfplumber
from docx import Document
from docx.oxml.ns import qn

from .layout import extract


def build(source, max_pages, max_elements):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    found = False
    with pdfplumber.open(source) as pdf:
        if len(pdf.pages) > max_pages:
            raise ValueError("page limit exceeded")
        for page in pdf.pages:
            if sum(map(len, page.objects.values())) > max_elements:
                raise ValueError(f"page {page.page_number}: element limit exceeded")
            if page.page_number > 1:
                doc.add_page_break()
            lines = extract(page)
            if not lines:
                print(f"page {page.page_number}: no text layer", file=sys.stderr)
            for line in lines:
                doc.add_paragraph(line.text)
                found = True
            page.close()
    if not found:
        raise ValueError("no extractable text")
    return doc


if __name__ == "__main__":
    source, output, pages, elements = sys.argv[1:]
    try:
        build(source, int(pages), int(elements)).save(output)
    except Exception as exc:
        Path(output).with_name("error.txt").write_text(str(exc)[:1000], encoding="utf8")
        sys.exit(1)
