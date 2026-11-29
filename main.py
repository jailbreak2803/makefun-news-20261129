#!/usr/bin/env python3
"""Deliver the day's front page.

The artwork for this entry lives beside this script as ``entry.png``.
Running the program places a byte-identical copy of that picture into
the output directory named by the MAKEFUN_OUTPUT_DIR environment
variable (``/output`` when the variable is unset), keeping the fixed
name ``entry.png``. Nothing is decoded or re-encoded along the way,
so repeated runs always produce exactly the same file.
"""

import os
import shutil
from pathlib import Path

PICTURE_NAME = "entry.png"


def deliver() -> Path:
    source = Path(__file__).resolve().parent / PICTURE_NAME
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / PICTURE_NAME
    shutil.copyfile(source, target)
    return target


if __name__ == "__main__":
    deliver()
