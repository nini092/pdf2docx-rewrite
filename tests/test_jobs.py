import pytest
from docx import Document

from reflow.jobs import convert


@pytest.mark.parametrize(
    ("options", "message"),
    [
        (dict(max_bytes=20), "byte limit"),
        (dict(max_pages=1), "page limit"),
        (dict(max_elements=1), "element limit"),
        (dict(timeout=0.001), "exceeded"),
        (dict(timeout=float("nan")), "positive"),
        (dict(max_pages=0), "positive"),
    ],
)
def test_failed_job_preserves_files(sample, options, message):
    source = sample("text", "more")
    before = source.read_bytes()
    target = source.with_suffix(".docx")
    target.write_bytes(b"keep")
    with pytest.raises((ValueError, TimeoutError), match=message):
        convert(source, target, overwrite=True, **options)
    assert source.read_bytes() == before
    assert target.read_bytes() == b"keep"
    assert set(target.parent.iterdir()) == {source, target}


def test_lock_and_retry(sample):
    source = sample("恢复")
    target = source.with_suffix(".docx")
    lock = target.with_name(f".{target.name}.lock")
    lock.write_text("busy")
    with pytest.raises(FileExistsError):
        convert(source, target, overwrite=True)
    assert lock.read_text() == "busy"
    lock.unlink()
    target.write_bytes(b"old")
    convert(source, target, overwrite=True)
    assert Document(target).paragraphs[0].text == "恢复"


def test_alias(sample):
    source = sample("old")
    target = source.with_suffix(".docx")
    target.hardlink_to(source)
    with pytest.raises(ValueError, match="same file"):
        convert(source, target, overwrite=True)
    assert source.samefile(target)


def test_broken_input(sample):
    source = sample("abc")
    source.write_bytes(b"%PDF-")
    target = source.with_suffix(".docx")
    with pytest.raises(ValueError):
        convert(source, target)
    assert list(source.parent.iterdir()) == [source]


def test_competing_cli_processes(sample):
    import subprocess
    import sys

    source = sample("并发测试")
    target = source.with_suffix(".docx")
    command = [sys.executable, "-m", "reflow.cli", str(source), str(target)]
    with subprocess.Popen(command) as first, subprocess.Popen(command) as second:
        assert sorted([first.wait(timeout=30), second.wait(timeout=30)]) == [0, 1]
    assert Document(target).paragraphs[0].text == "并发测试"
    assert set(target.parent.iterdir()) == {source, target}
