import pytest
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen.canvas import Canvas


@pytest.fixture
def sample(tmp_path):
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

    def make(*texts):
        path = tmp_path / "input.pdf"
        canvas = Canvas(str(path), pagesize=(600, 800), invariant=True)
        for text in texts:
            canvas.setFont("STSong-Light", 12)
            canvas.drawString(50, 720, text)
            canvas.showPage()
        canvas.save()
        return path

    return make
