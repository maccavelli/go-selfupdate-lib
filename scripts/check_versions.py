#!/usr/bin/env python3
"""Check that the tree states one toolchain and one Go floor
(docs/decisions/0047-MADR-move-toolchain-to-go-1-27-5.md, state-table row 24).

Usage: python3 scripts/check_versions.py ROOT

It reads the floor F (the `go` line) and the toolchain T (the `toolchain`
line) from ROOT/go.mod, then checks that:

  * `ci.yml`'s `go126` job pins F, tests `go<F>` and names T in its comment;
  * every Go-version token in a non-Markdown file (`.go`, `.sh`, `.yml`,
    `go.mod`) is F or T, outside the named data allowlist;
  * the current-state prose of AGENTS.md, README.md, SECURITY.md,
    docs/architecture.md, the migration guide's section 1 and the newest
    CHANGELOG.md section states F and T.

It reads prose, so it is run by path and is never wired into CI, a make
gate or check_records.py. History (records, earlier changelog entries,
earlier guide sections) is not read. Exit 0 when the tree agrees, 1 when it
does not (one `FILE: message` line each), 2 on a usage or parse error.
Standard library only.
"""
import os
import re
import sys

# Files whose Go-version tokens are test data or examples, not pins
# (0047-MADR E7: "Test data that names a version as data ... stays").
DATA_FILES = frozenset({
    "buildinfo/buildinfo_test.go",
    "internal/cmd/selfupdate-release/gotool.go",
    "internal/cmd/selfupdate-release/stage_test.go",
    "selfupdate/githubupdater.go",
})

# Lines of current-state prose that name a release's floor and are known to
# lag until a named step edits them: (file, exact text). Phase 5 of
# docs/decisions/0047-PLAN-move-toolchain-to-go-1-27-5.md removes the guide
# entry in the pre-tag commit that edits the line (0047-MADR row 23).
STALE_ALLOWLIST = ()

GUIDE = "docs/guides/migrating-from-mcplib-selfupdate.md"
# Matches `1.27.4` and the `go1.27.4` form (GOTOOLCHAIN=, `toolchain go…`,
# GOVERSION); the group is the bare version. A `v1.26.3` library version is
# excluded by the lookbehind (`v` is a word character). A period after the
# token ends a sentence or starts an archive suffix (`go1.27.4.`,
# `go1.27.4.linux-amd64`) and still matches; a period then a digit would be
# a longer version and does not.
TOKEN = re.compile(r"(?<![\w.])(?:go)?(1\.2[67]\.\d+)(?!\w|\.\d)")
SCANNED = (".go", ".sh", ".yml", ".yaml")
SKIP_DIRS = {".git"}
SKIP_FILES = {"scripts/check_versions.py", "scripts/check_versions_test.py"}


class ParseError(Exception):
    pass


def read(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8") as fh:
            return fh.read()
    except OSError as err:
        raise ParseError(f"{rel}: {err.strerror}") from err


def flat(text):
    return " ".join(text.split())


def read_pins(root):
    gomod = read(root, "go.mod")
    floor = re.search(r"^go (\d+\.\d+\.\d+)$", gomod, re.M)
    tool = re.search(r"^toolchain go(\d+\.\d+\.\d+)$", gomod, re.M)
    if not floor or not tool:
        raise ParseError("go.mod: no `go X.Y.Z` line or no `toolchain goX.Y.Z` line")
    return floor.group(1), tool.group(1)


def expect(errors, rel, label, text, pattern, want, flags=0):
    """The first match of pattern in text must capture want."""
    m = re.search(pattern, text, flags)
    if not m:
        errors.append(f"{rel}: {label}: not found")
    elif m.group(1) != want:
        errors.append(f"{rel}: {label}: says {m.group(1)}, want {want}")


def check_ci(root, floor, tool, errors):
    rel = ".github/workflows/ci.yml"
    text = read(root, rel)
    m = re.search(r"^  go126:\n(.*?)(?=^  \S|\Z)", text, re.M | re.S)
    if not m:
        errors.append(f"{rel}: no go126 job")
        return
    job = m.group(1)
    expect(errors, rel, "go126 go-version", job, r"go-version: '(\d+\.\d+\.\d+)'", floor)
    expect(errors, rel, "go126 version test", job, r'= go(\d+\.\d+\.\d+)"?\s*$', floor, re.M)
    head = text[:m.start()]
    comment = head[head.rfind("\n\n") + 1:]
    expect(errors, rel, "go126 comment floor", comment, r"floor, go (\d+\.\d+\.\d+)", floor)
    expect(errors, rel, "go126 comment toolchain", comment, r"switching to (\d+\.\d+\.\d+)", tool)


def check_tokens(root, floor, tool, errors):
    allowed = {floor, tool}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if rel in DATA_FILES or rel in SKIP_FILES or rel.startswith("docs/"):
                continue
            if not (name.endswith(SCANNED) or name == "go.mod"):
                continue
            try:
                with open(path, encoding="utf-8") as fh:
                    lines = fh.read().splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            for n, line in enumerate(lines, 1):
                for tok in TOKEN.findall(line):
                    if tok not in allowed:
                        errors.append(f"{rel}:{n}: {tok} is neither the floor {floor} nor the toolchain {tool}")


def check_prose(root, floor, tool, errors):
    v = r"(\d+\.\d+\.\d+)"
    t = flat(read(root, "AGENTS.md"))
    expect(errors, "AGENTS.md", "floor", t, r"Requires Go " + v + ";", floor)
    expect(errors, "AGENTS.md", "toolchain", t, r"built and tested with Go " + v + ",", tool)
    expect(errors, "AGENTS.md", "go126 job", t, r"`go126` job builds and tests with " + v, floor)

    t = flat(read(root, "README.md"))
    expect(errors, "README.md", "floor", t, r"requires Go " + v + ";", floor)
    expect(errors, "README.md", "toolchain", t, r"built and tested with Go " + v + " \\(", tool)
    expect(errors, "README.md", "go126", t, r"CI also tests it with " + v + ";", floor)

    t = flat(read(root, "SECURITY.md"))
    expect(errors, "SECURITY.md", "toolchain", t, r"the Go " + v + r" toolchain the module builds with", tool)
    expect(errors, "SECURITY.md", "floor", t, r"on its " + v + " floor", floor)

    t = flat(read(root, "docs/architecture.md"))
    rel = "docs/architecture.md"
    expect(errors, rel, "floor", t, r"The module requires Go " + v + " and", floor)
    expect(errors, rel, "toolchain line", t, r"`toolchain go" + v + "` line", tool)
    expect(errors, rel, "toolchain build", t, r"release tools build with Go " + v + r"\.", tool)
    expect(errors, rel, "go line", t, r"The `go` line is " + v + ",", floor)
    expect(errors, rel, "go126 toolchain", t, r"`go126`,\*\* on Linux, the floor toolchain: Go " + v, floor)
    expect(errors, rel, "go126 test", t, r"to be `go" + v + "`;", floor)

    guide = read(root, GUIDE)
    m = re.search(r"^## 1\. .*?(?=^## 2\.)", guide, re.M | re.S)
    if not m:
        errors.append(f"{GUIDE}: section 1 not found")
    else:
        sec = flat(m.group(0))
        expect(errors, GUIDE, "section 1 heading", sec, r"^## 1\. Go " + v + " or later", floor)
        expect(errors, GUIDE, "section 1 floor", sec, r"requires `go " + v + "` from", floor)
        expect(errors, GUIDE, "section 1 toolchain", sec, r"Build and test with Go " + v + ", a `toolchain go", tool)
    for line in guide.splitlines():
        m = re.match(r"\*\*`go\.mod`\.\*\* Require go-selfupdate-lib `v[\d.]+`, with `go (\d+\.\d+\.\d+)`", line)
        if m and m.group(1) != floor and not any(
                rel_ == GUIDE and text in line for rel_, text in STALE_ALLOWLIST):
            errors.append(f"{GUIDE}: migration step says go {m.group(1)}, want {floor}")

    log = read(root, "CHANGELOG.md")
    m = re.search(r"^## .*?$(.*?)(?=^## |\Z)", log, re.M | re.S)
    if not m:
        errors.append("CHANGELOG.md: no release section")
    else:
        sec = flat(m.group(1))
        expect(errors, "CHANGELOG.md", "newest section floor", sec, r"requires Go " + v + ",", floor)
        expect(errors, "CHANGELOG.md", "newest section toolchain", sec, r"tested with Go " + v + ",", tool)


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    root = argv[1]
    errors = []
    try:
        floor, tool = read_pins(root)
        check_ci(root, floor, tool, errors)
        check_tokens(root, floor, tool, errors)
        check_prose(root, floor, tool, errors)
    except ParseError as err:
        print(f"check_versions: {err}", file=sys.stderr)
        return 2
    for line in errors:
        print(line)
    if errors:
        print(f"check_versions: {len(errors)} disagreement(s); floor {floor}, toolchain {tool}")
        return 1
    print(f"check_versions: ok; floor {floor}, toolchain {tool}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
