import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pdfplumber
import pytest

from reflow.cli import convert
from reflow.layout import extract


def test_single_page(sample):
    source = sample("可编辑 PDF")
    output = source.with_suffix(".docx")
    convert(source, output)
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        root = ET.fromstring(archive.read("word/document.xml"))
        assert [t.text for t in root.findall(".//{*}p/{*}r/{*}t")] == ["可编辑 PDF"]


def test_page_identity(sample):
    source = sample("甲", "乙")
    with pdfplumber.open(source) as pdf:
        assert [extract(p)[0].source for p in pdf.pages] == [(1, 0), (2, 0)]
    output = source.with_suffix(".docx")
    convert(source, output)
    with ZipFile(output) as z:
        assert b'w:type="page"' in z.read("word/document.xml")


def test_existing_output(sample):
    source = sample("hello")
    output = source.with_suffix(".docx")
    output.write_bytes(b"existing")
    with pytest.raises(FileExistsError):
        convert(source, output)
    assert output.read_bytes() == b"existing"


def test_no_text(sample):
    source = sample("")
    output = source.with_suffix(".docx")
    with pytest.raises(ValueError, match="no extractable"):
        convert(source, output)
    assert not output.exists()
