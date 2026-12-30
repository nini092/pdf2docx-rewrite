import math
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def convert(
    source: Path,
    target: Path,
    *,
    overwrite=False,
    max_bytes=50_000_000,
    max_pages=200,
    max_elements=50_000,
    timeout=60,
):
    if target.suffix.lower() != ".docx":
        raise ValueError("expected .docx output")
    if (
        not math.isfinite(timeout)
        or timeout <= 0
        or min(max_bytes, max_pages, max_elements) < 1
    ):
        raise ValueError("limits must be positive and finite")
    if not source.is_file() or source.stat().st_size > max_bytes:
        raise ValueError("input missing or exceeds byte limit")
    lock = target.with_name(f".{target.name}.lock")
    lock.touch(exist_ok=False)
    try:
        if target.exists():
            if source.samefile(target):
                raise ValueError("input and output refer to the same file")
            if not overwrite:
                raise FileExistsError(target)
        with TemporaryDirectory(dir=target.parent, prefix=".reflow-") as work:
            result = Path(work) / "result.docx"
            error = Path(work) / "error.txt"
            command = [
                sys.executable,
                "-I",
                "-m",
                "reflow.worker",
                str(source.resolve()),
                str(result.resolve()),
                str(max_pages),
                str(max_elements),
            ]
            try:
                status = subprocess.run(command, cwd=work, timeout=timeout, check=False)
            except subprocess.TimeoutExpired as exc:
                raise TimeoutError(f"conversion exceeded {timeout}s") from exc
            if status.returncode:
                raise ValueError(
                    error.read_text(encoding="utf8")
                    if error.exists()
                    else f"worker exited {status.returncode}"
                )
            if overwrite:
                os.replace(result, target)
            else:
                # link is an atomic create-if-absent on the destination filesystem.
                os.link(result, target)
    finally:
        lock.unlink(missing_ok=True)
