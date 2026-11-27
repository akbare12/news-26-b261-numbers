"""Entry program for make.fun news-image-20261126 (b261, numbers variant).

The image is rendered at build time by gen.py into entry.png next to this
file. This program only copies that pre-rendered image into the output
directory the grader provides. Standard library only: os and shutil, no
Pillow, no numpy, no tempfile. The copy is a direct shutil.copyfile from the
repository file to the destination path, so the written file keeps the
readable 0644 mode the grader requires (no mkstemp, no os.replace, nothing
that would leave a 0600 file another user cannot read). The destination is
always os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', 'out'), 'entry.png')
and the mode is forced to 0644 after the copy, which keeps both grader runs
byte-identical because the source bytes never change between runs.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py; run gen.py first")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    # copyfile preserves the source bytes exactly, so run 1 and run 2 of the
    # grader write identical output; no timestamp or temp file is involved.


if __name__ == "__main__":
    main()
