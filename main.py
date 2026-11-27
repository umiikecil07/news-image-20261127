"""Entrypoint: write the front page to /output/entry.png.

Draws the page with Pillow when it is available; otherwise copies the
shipped entry.png, which is the same image. Writes only to the output
directory given by MAKEFUN_OUTPUT_DIR (or /output, or ./out locally).
No network, no other input.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(HERE, "out")


def main():
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, "entry.png")
    try:
        from PIL import Image  # noqa: F401  (checked for availability)
    except Exception:
        shutil.copyfile(os.path.join(HERE, "entry.png"), target)
        return
    sys.path.insert(0, HERE)
    from frontpage import render

    image = render()
    image.save(target, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
