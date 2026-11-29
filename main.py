#!/usr/bin/env python3
"""Deliver the day's front page, atomically.

The artwork for this entry lives beside this script as ``entry.png``.
Running the program places a byte-identical copy of that picture into
the output directory named by the MAKEFUN_OUTPUT_DIR environment
variable (``/output`` when the variable is unset), under the fixed name
``entry.png``.

Delivery is atomic: the bytes are first written to a temporary file
inside the output directory and then moved onto the final name with
``os.replace``. A reader of the output directory therefore only ever
sees either the previous complete file or the new complete file —
never a half-written one. Nothing is decoded or re-encoded along the
way, so repeated runs always produce exactly the same file.

After the swap, the delivered file is verified against the source:
its size and SHA-256 digest must match exactly. If they do not, the
delivered file is removed and the program exits non-zero rather than
leaving a corrupt picture behind.
"""

import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

PICTURE_NAME = "entry.png"


def deliver() -> Path:
    source = Path(__file__).resolve().parent / PICTURE_NAME
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / PICTURE_NAME

    # Write to a scratch file in the same directory, then swap it into
    # place. os.replace() is atomic on the same filesystem, so the
    # final name never points at partial content.
    fd, tmp_name = tempfile.mkstemp(
        dir=target_dir, prefix=".entry-", suffix=".tmp"
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as tmp_file, source.open("rb") as src:
            shutil.copyfileobj(src, tmp_file)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise

    os.chmod(target, 0o644)
    verify(source, target)
    return target


def digest_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(source: Path, target: Path) -> None:
    """Fail loudly unless the delivered file matches the source."""
    expected_size = source.stat().st_size
    actual_size = target.stat().st_size
    if actual_size != expected_size:
        target.unlink(missing_ok=True)
        print(
            f"error: delivered {target} has size {actual_size}, "
            f"expected {expected_size}; file removed",
            file=sys.stderr,
        )
        raise SystemExit(1)
    if digest_of(target) != digest_of(source):
        target.unlink(missing_ok=True)
        print(
            f"error: delivered {target} failed SHA-256 verification "
            "against the source picture; file removed",
            file=sys.stderr,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    deliver()
