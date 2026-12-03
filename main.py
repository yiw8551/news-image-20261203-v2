#!/usr/bin/env python3
"""news-image-20261203 v2 entrypoint: copy the pre-rendered entry.png to the
output path. Standard library only; no image work happens here."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    else:
        out = os.path.join("output", "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"), out)


if __name__ == "__main__":
    main()
