from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    source: tuple[int, int]
    x: float
    top: float
    right: float
    bottom: float
    text: str
    size: float


def extract(page):
    lines = []
    for index, row in enumerate(page.extract_text_lines(x_tolerance_ratio=0.2)):
        chars = row["chars"]
        lines.append(
            Line(
                (page.page_number, index),
                row["x0"],
                row["top"],
                row["x1"],
                row["bottom"],
                row["text"],
                max(c["size"] for c in chars),
            )
        )
    return lines
