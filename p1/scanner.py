
"""scanner.py - Find files that can be indexed."""

import codecs
import os
from pathlib import Path

IGNORED_DIRS = {
    "node_modules", ".git", "dist", "build",
    "venv", ".venv", "__pycache__"
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp", ".pdf",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".whl", ".jar",
    ".so", ".dll", ".dylib", ".exe", ".bin", ".o", ".a",
    ".pyc", ".pyo", ".class", ".woff", ".woff2", ".ttf", ".otf",
    ".mp3", ".mp4", ".mov", ".avi", ".sqlite", ".sqlite3", ".db"
}

MAX_FILE_BYTES = 512 * 1024


def is_binary(path):
    """Check if a file is binary."""

    if path.suffix.lower() in BINARY_EXTENSIONS:
        return True

    try:
        with open(path, "rb") as file:
            content = file.read(8192)

        if b"\x00" in content:
            return True

        codecs.getincrementaldecoder("utf-8")().decode(
            content, final=False
        )

        return False

    except (OSError, UnicodeDecodeError):
        return True


def is_ignored(path, excludes, max_bytes):
    """Check if a file should be ignored."""

    if path.name.startswith("."):
        return True

    if path.name.endswith(".ioc.tmp"):
        return True

    if path.is_symlink():
        return True

    if any(path == e or e in path.parents for e in excludes):
        return True

    if not path.exists():
        return True

    try:
        if path.stat().st_size > max_bytes:
            return True
    except OSError:
        return True

    return is_binary(path)

def scan_project(root, exclude=None, max_bytes=MAX_FILE_BYTES):
    """Scan a project and return a list of indexable files."""

    root = Path(root).resolve()

    if not root.is_dir():
        raise NotADirectoryError(f"Target is not a directory: {root}")

    excludes = [
        Path(e).resolve() for e in (exclude or [])
    ]

    files = []

    for dirpath, dirnames, filenames in os.walk(
        root, followlinks=False
    ):

        current = Path(dirpath)

        # Ignore unnecessary directories
        dirnames[:] = [
            name for name in dirnames
            if name not in IGNORED_DIRS
            and not name.startswith(".")
            and not (current / name).is_symlink()
            and not any(
                (current / name).resolve() == e
                or e in (current / name).resolve().parents
                for e in excludes
            )
        ]

        # Check files
        for name in sorted(filenames):
            path = current / name

            if not is_ignored(path, excludes, max_bytes):
                files.append(path)

    return sorted(files)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="List files that can be indexed."
    )

    parser.add_argument("target")
    parser.add_argument("--exclude", action="append", default=[])

    args = parser.parse_args()

    files = scan_project(args.target, exclude=args.exclude)

    for file in files:
        print(file.relative_to(Path(args.target).resolve()))

    print(f"-- {len(files)} file(s)")
