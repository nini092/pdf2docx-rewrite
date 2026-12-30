import argparse
import sys
from pathlib import Path

import pdfplumber
from docx import Document
from docx.oxml.ns import qn

from .layout import extract


def build(source):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    found = False
    with pdfplumber.open(source) as pdf:
        for page in pdf.pages:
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


def convert(source, target):
    if target.suffix.lower() != ".docx":
        raise ValueError("expected .docx output")
    doc = build(source)
    with target.open("xb") as out:
        doc.save(out)


def main():
    parser = argparse.ArgumentParser(
        description="Convert a text-layer PDF into editable Word paragraphs"
    )
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        convert(args.source, args.target)
    except Exception as exc:
        print(f"conversion failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
