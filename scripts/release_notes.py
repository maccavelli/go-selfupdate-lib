#!/usr/bin/env python3
"""Check a release notes file and copy it for `gh release create --notes-file`.

Usage: release_notes.py --root DIR --path REL --out FILE --github-output FILE

DIR is a checkout of the calling repository at the tagged commit, and REL is
the caller's `release-notes-file` input, relative to DIR. The rules run in
this order (docs/decisions/0048-MADR-accept-release-notes-in-the-publish-workflow.md,
rows N6 to N14):

  N6   the path's syntax
  N7   no symbolic link on the path
  N8   a regular file that exists
  N9   not empty, not only whitespace
  N10  at most 65,536 bytes
  N11  valid UTF-8, no NUL byte
  N12  no byte order mark
  N13  not a Git LFS pointer
  N14  accepted text is copied byte for byte

On success the file is copied to FILE, `path=FILE` is appended to the
GitHub output file, and the exit status is 0. On a refusal one line,
`publish-selfupdate-release: release notes file <path>: <reason>`, goes to
standard error and the exit status is 1. A usage error exits 2. Python 3.12,
standard library only.
"""

import argparse
import os
import re
import stat
import sys

MAX_PATH_BYTES = 255
MAX_FILE_BYTES = 65536
ALLOWED = re.compile(r"[A-Za-z0-9._/-]")
BLANK = b" \t\n\r\f\v"
BOM = b"\xef\xbb\xbf"
LFS_FIRST_LINE = b"version https://git-lfs.github.com/spec/v1"


class Refusal(Exception):
    """A rule refused the file; the text is the reason."""


def check_syntax(path: str) -> None:
    """N6: the path's syntax."""
    if path.startswith("/"):
        raise Refusal("the path is absolute")
    if len(path.encode("utf-8", "surrogateescape")) > MAX_PATH_BYTES:
        raise Refusal("the path is longer than %d bytes" % MAX_PATH_BYTES)
    if "\\" in path:
        raise Refusal("the path has a backslash")
    if any(ALLOWED.fullmatch(c) is None for c in path):
        raise Refusal("the path has a character outside A-Z a-z 0-9 . _ / -")
    parts = path.split("/")
    if ".." in parts:
        raise Refusal("the path has a '..' component")
    if "." in parts:
        raise Refusal("the path has a '.' component")
    if "" in parts:
        raise Refusal("the path has an empty component")


def check_file(root: str, path: str) -> str:
    """N7 and N8: no link on the path; a regular file. Returns its location."""
    here = root
    for part in path.split("/"):
        here = os.path.join(here, part)
        try:
            mode = os.lstat(here).st_mode
        except (FileNotFoundError, NotADirectoryError):
            raise Refusal("the file is missing at the tagged commit") from None
        if stat.S_ISLNK(mode):
            raise Refusal("the path is or passes through a symbolic link")
    if not stat.S_ISREG(mode):
        raise Refusal("the path is not a regular file")
    return here


def check_content(location: str) -> bytes:
    """N9 to N13: the bytes of the file, or a refusal."""
    size = os.lstat(location).st_size
    if size > MAX_FILE_BYTES:
        raise Refusal("the file is larger than %d bytes" % MAX_FILE_BYTES)
    with open(location, "rb") as f:
        data = f.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise Refusal("the file is larger than %d bytes" % MAX_FILE_BYTES)
    if data.strip(BLANK) == b"":
        raise Refusal("the file is empty or holds only whitespace")
    if b"\x00" in data:
        raise Refusal("the file holds a NUL byte")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refusal("the file is not valid UTF-8") from None
    if data.startswith(BOM):
        raise Refusal("the file starts with a UTF-8 byte order mark")
    first = data.split(b"\n", 1)[0].rstrip(b"\r")
    if first == LFS_FIRST_LINE:
        raise Refusal("the file is a Git LFS pointer, not the notes text")
    return data


def shown(path: str) -> str:
    """The path as one safe log line: anything outside the allowed set is '?'."""
    return "".join(c if ALLOWED.fullmatch(c) else "?" for c in path)[:MAX_PATH_BYTES]


def run(root: str, path: str, out: str, github_output: str) -> int:
    try:
        check_syntax(path)
        data = check_content(check_file(root, path))
    except Refusal as why:
        print("publish-selfupdate-release: release notes file %s: %s" % (shown(path), why), file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    with open(github_output, "a", encoding="utf-8", newline="\n") as f:
        f.write("path=%s\n" % out)
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    for name in ("root", "path", "out", "github-output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)  # a usage error exits 2
    return run(args.root, args.path, args.out, args.github_output)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
