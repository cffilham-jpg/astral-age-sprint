"""Hand the pilot's unmodified JPEG contact sheet to make.fun."""

import os
import shutil


def main():
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")
    shutil.copyfile(source, out)
    print(out)


if __name__ == "__main__":
    main()
