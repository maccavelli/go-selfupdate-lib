#!/usr/bin/env python3
"""Cases for scripts/release_notes.py
(docs/decisions/0048-MADR-accept-release-notes-in-the-publish-workflow.md,
rows N6 to N14).

Usage: release_notes_test.py [SCRIPT]

Each case builds a temporary checkout, runs the script as the workflow does,
and compares its exit status and its one refusal line. A failed case prints
`FAIL <case>: <want>, got <got>` and the run goes on to the next case. Exit 0
when every case passes, 1 otherwise. Python 3.12, standard library only.
"""

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "release_notes.py")
PREFIX = "publish-selfupdate-release: release notes file "
GOOD = b"# Notes\n\nA breaking change.\n"

failures = []
total = 0


def put(root, rel, data=GOOD):
    """Write a file under root, making its directories."""
    full = os.path.join(root, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(data)


def run_script(root, path, out, gho):
    return subprocess.run(
        [sys.executable, "-I", SCRIPT, "--root", root, "--path", path, "--out", out, "--github-output", gho],
        capture_output=True,
    )


def guarded(check):
    """Run a case; an exception in it is a FAIL line and the run goes on."""

    def wrapper(case, *args):
        try:
            check(case, *args)
        except Exception as exc:  # report it, never stop the harness
            failures.append(case)
            print("FAIL %s: raised %s: %s" % (case, type(exc).__name__, exc))

    return wrapper


@guarded
def refusal(case, setup, path, reason):
    """A case the script must refuse: exit 1, one line, and no output file."""
    global total
    total += 1
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "root")
        os.makedirs(root)
        setup(root, tmp)
        out, gho = os.path.join(tmp, "o", "notes.md"), os.path.join(tmp, "gho")
        r = run_script(root, path, out, gho)
        err = r.stderr.decode("utf-8", "replace")
        want_prefix = PREFIX
        problems = []
        if r.returncode != 1:
            problems.append("exit 1, got exit %d" % r.returncode)
        if len(err.splitlines()) != 1 or not err.startswith(want_prefix) or reason not in err:
            problems.append("one line holding %r, got %r" % (reason, err))
        if os.path.exists(out) or os.path.exists(gho):
            problems.append("no output written, but the output exists")
        if problems:
            failures.append(case)
            print("FAIL %s: %s" % (case, "; ".join(problems)))


@guarded
def acceptance(case, setup, path, want_bytes):
    """A case the script must accept: exit 0, a byte-exact copy, one output line."""
    global total
    total += 1
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "root")
        os.makedirs(root)
        setup(root, tmp)
        out, gho = os.path.join(tmp, "o", "notes.md"), os.path.join(tmp, "gho")
        r = run_script(root, path, out, gho)
        problems = []
        if r.returncode != 0:
            problems.append("exit 0, got exit %d (%r)" % (r.returncode, r.stderr))
        got = open(out, "rb").read() if os.path.exists(out) else None
        if got != want_bytes:
            problems.append("a byte-exact copy, got %r" % (got,))
        line = open(gho, "rb").read() if os.path.exists(gho) else None
        if line != ("path=%s\n" % out).encode():
            problems.append("output line path=%s, got %r" % (out, line))
        if problems:
            failures.append(case)
            print("FAIL %s: %s" % (case, "; ".join(problems)))


def with_file(rel, data=GOOD):
    return lambda root, tmp: put(root, rel, data)


def nothing(root, tmp):
    pass


# N6: the path's syntax. The dotdot case has a real file outside the root, so
# a script that follows `..` accepts it.
def outside(root, tmp):
    put(tmp, "outside.md")


refusal("absolute", with_file("n.md"), "/etc/passwd", "the path is absolute")
refusal("dotdot", outside, "../outside.md", "'..' component")
refusal("dot_component", with_file("n.md"), "./n.md", "'.' component")
refusal("empty_component", with_file("a/n.md"), "a//n.md", "empty component")
refusal("backslash", nothing, "a\\n.md", "backslash")
refusal("charset", nothing, "notes md", "character outside")
refusal("charset_newline", nothing, "n.md\n::error::x", "character outside")
refusal("too_long", nothing, "a" * 256, "longer than 255 bytes")


# N7: a symbolic link on the path.
def link_file(root, tmp):
    put(tmp, "target.md")
    os.symlink(os.path.join(tmp, "target.md"), os.path.join(root, "n.md"))


def link_parent(root, tmp):
    put(tmp, "dir/n.md")
    os.symlink(os.path.join(tmp, "dir"), os.path.join(root, "linked"))


refusal("symlink_file", link_file, "n.md", "symbolic link")
refusal("symlink_parent", link_parent, "linked/n.md", "symbolic link")

# N8: missing, or not a regular file.
refusal("missing", nothing, "n.md", "missing")
# A path that runs through a regular file is a refusal, not a traceback.
refusal("parent_is_file", with_file("n.md"), "n.md/x.md", "missing")
refusal("directory", lambda root, tmp: os.makedirs(os.path.join(root, "n.md")), "n.md", "not a regular file")

# N9: empty, or only whitespace.
refusal("empty", with_file("n.md", b""), "n.md", "empty or holds only whitespace")
refusal("blank", with_file("n.md", b" \n\t\r\n"), "n.md", "empty or holds only whitespace")

# N10: the cap is 65,536 bytes, inclusive.
refusal("over_limit", with_file("n.md", b"a" * 65537), "n.md", "larger than 65536 bytes")
acceptance("at_limit", with_file("n.md", b"a" * 65536), "n.md", b"a" * 65536)

# N11: not UTF-8, or a NUL byte.
refusal("not_utf8", with_file("n.md", b"ok \xff\xfe bad"), "n.md", "not valid UTF-8")
refusal("nul", with_file("n.md", b"ok\x00bad"), "n.md", "NUL byte")

# N12: a byte order mark.
refusal("bom", with_file("n.md", b"\xef\xbb\xbf# Notes\n"), "n.md", "byte order mark")

# N13: a Git LFS pointer.
LFS = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"0" * 64 + b"\nsize 12\n"
refusal("lfs_pointer", with_file("n.md", LFS), "n.md", "Git LFS pointer")

# N14: ordinary text is copied byte for byte, CRLF and non-ASCII kept.
acceptance("copy_exact", with_file("docs/n.md", "Caf\u00e9 \u2713\n".encode()), "docs/n.md", "Caf\u00e9 \u2713\n".encode())
acceptance("crlf_kept", with_file("n.md", b"one\r\ntwo\r\n"), "n.md", b"one\r\ntwo\r\n")


def output_line(root, tmp):
    put(root, "n.md")


acceptance("output_line", output_line, "n.md", GOOD)

if failures:
    print("release_notes_test: %d of %d cases failed" % (len(failures), total))
    sys.exit(1)
print("release_notes_test: all %d cases pass" % total)
