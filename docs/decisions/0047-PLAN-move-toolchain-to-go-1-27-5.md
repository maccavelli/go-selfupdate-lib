---
status: complete
date: 2026-12-11
associated-madr: "0047-MADR-move-toolchain-to-go-1-27-5.md"
---
# Implement Go 1.27.5 as the toolchain and settle the floor

Associated MADR: [0047-MADR-move-toolchain-to-go-1-27-5.md](0047-MADR-move-toolchain-to-go-1-27-5.md)

**Owner rulings, 2026-12-11.** Floor: "raise the floor to 1.26.12 anywhere
relevant" (MADR row 2: `go 1.26.12`). Publish-workflow pins: "Sequence it
(Recommended)": the owner tags `v1.26.4` first, then gobble-cli and
magic-cli-remote move their workflow pins to it before their own tags.
Scripts: "Accept all eight (Recommended)", item 7: the verification script
is a committed Python script under `scripts/`, with its plants as tests; no
bash.

**Order in the program.** This repository builds first, and `v1.26.4` is the
first tag of the program. gobble-cli 0088 and magic-cli-remote 0258 depend on
it; this plan depends on no other repository's work.

Nothing runs until the MADR is `accepted`, this plan approved, and the owner
says `proceed`.

## Goal

* `go.mod` says `toolchain go1.27.5` and `go 1.26.12`; every current
  statement and fixture agrees, checked by a committed script.
* `govulncheck ./...` is clean under go1.27.5 and the floor, and none of
  GO-2026-7037, -7038, -7039, -7049, -7051, -7052 appears.
* A patch release (`v1.26.4`) is ready to tag. The owner tags it, first in
  the program, before gobble-cli and magic-cli-remote move their workflow
  pins to it.

## Scope

In scope: `go.mod`; `.github/workflows/ci.yml` (`go126` comment, version
and test); the ten fixtures; the current-state docs of MADR E7, including
the guide's `:242`; `CHANGELOG.md`; the guide's new section for the release;
the new `scripts/check_versions.py` and `scripts/check_versions_test.py`,
run by path only. The owner's answer to QA, 2026-12-11: "Gates check pins
only (Recommended)"; the script reads prose, so it is never wired into CI, a
make gate or `check-records`, and `Makefile` is not edited. Out of
scope: the callers' workflow pins and `go.mod`s (gobble-cli,
magic-cli-remote); the `govulncheck` v1.8.0 pin; `golang.org/x/net` and
`x/crypto` (not in this module's graph); `selfupdate/githubupdater.go:104`;
history; 0046's closure; the tag and the push, which are the owner's.

## Rules

* One heavy run per host at a time: `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- <cmd>`
  on this Mac, `run-on-host --need <os> [--race] -- <cmd>` elsewhere after
  `pick-host`. `-race` never on WSL; every `-race` run carries `--race` and
  an explicit `-timeout`.
* Edits are by Python script run by path, each asserting its old string's
  count; the result is read back. No shell scripting, no bash, no
  `shell=True`. A script worth running twice is committed under `scripts/`.
* Stage by path. A file the owner has modified is staged hunk-wise from
  `git show :<path>` (MADR row 22). `git commit --no-edit` only, after
  `make check-records` and `make markdownlint`. No push, no tag.
* Nothing committed names a host, account or real absolute path; hosts by
  role.

## Implementation Steps

### Phase 0: re-ground

1. Re-read at HEAD every line the MADR cites: `go.mod:3`, `:5`, `:10-12`;
   `ci.yml:48`, `:322-340`, `:370`, `:423`; both workflows' `go-version-file`
   and `GOTOOLCHAIN` lines; every E7 line including the guide's `:242` and
   every `v1.26.3` pointer of row 23 (re-run the search for `1.27.4`,
   `1.26.11` and `v1.26.3` outside `docs/decisions/` and `docs/reports/`).
   Any difference is a deviation.
2. Re-run the red from the module cache, `GOPROXY=off`:
   `govulncheck ./...` exits 3 under `go1.26.11`, 0 under `go1.27.5` and
   `go1.26.12`. Run go1.27.4 as `GOTOOLCHAIN=local` with the cached binary at
   `<GOMODCACHE>/golang.org/toolchain@v0.0.1-go1.27.4.darwin-arm64/bin/go`
   (`GOMODCACHE` from `go env GOMODCACHE`), first on `PATH` for
   `govulncheck`; do not use `GOTOOLCHAIN=go1.27.4`, which fails "not
   downloaded" for the wrapper reason in MADR E4. Save the output to the
   scratchpad. Record the database's update time.
3. E10 is not re-read: cite go-tui-lib 0033-MADR's E2 and go-llmprovider-sdk
   0101-MADR's F7.
4. `go mod tidy -diff` exits 0 before any edit; `go list -m all` shows no
   `x/net` or `x/crypto`.
5. Exit: every cited line matches or is recorded as a deviation; the red
   reproduces.

### Phase 1: the pins, the fixtures, the docs, the changelog (one commit)

| File | Change |
| :--- | :--- |
| `go.mod:5` | `toolchain go1.27.5` |
| `go.mod:3` | `go 1.26.12` |
| `ci.yml:322-326` | comment names the floor and 1.27.5, cites 0047-MADR |
| `ci.yml:338`, `:340` | `go-version: '1.26.12'`; `= go1.26.12` |
| the ten fixtures | `go 1.26.12`; the two live pins (`buildinfo/stamp_test.go:41`, the stand-in `go.mod:3`) are required |
| `AGENTS.md:57-63`, `README.md:26-31`, `SECURITY.md:41-44`, `docs/architecture.md:17-28`, `:1018-1020`, guide section 1 (`:14-26`) | the current toolchain and floor; cite 0047-MADR; history sentences extended, not rewritten. The guide's `:242` is not edited here; it moves in Phase 5's pre-tag commit (MADR row 23) |
| `CHANGELOG.md` | new `## Unreleased` with a `### Security` entry: the toolchain, the floor, the advisories, that the publish workflow builds a caller's release tools with 1.27.5 only when it pins the new release, and the consumer minimum |

Steps: edit by script; `go mod tidy -diff` exit 0 and `go.sum` unchanged;
`git diff --stat` names only the files above; `docs/README.md` gains the
0047 rows, and the 0045 rows are left. The guide's heading anchor is
`git grep`-checked before it is renamed.

Exit: no blocker; every state-table row 1, 2, 4, 5, 8, 10, 11, 12, 15
has its edit; the diff matches the table.

### Phase 2: the version-agreement check, committed and seen to fail

Build `scripts/check_versions.py ROOT` (Python 3.12, standard library only,
no bash): it reads the floor `F` and toolchain `T` from `go.mod` and compares
`ci.yml`'s `go126` pin, test and comment, each fixture's `go` line, the E7
docs, and sweeps every `1.26.y` / `1.27.y` outside the records, earlier
changelog entries and a named allowlist. The allowlist holds the guide's
`:242` line until Phase 5's pre-tag commit removes that entry and edits the
line (MADR row 23). Its tests, `scripts/check_versions_test.py` (unittest, the
convention of `scripts/check_records_test.py`; run by path, not wired into
`Makefile`, CI or `check-records`; QA, "Gates check pins only (Recommended)"), copy the tree into a temporary directory, apply one plant
with OLD required to occur once, run the checker, and report each failed case
as a FAIL line. Plants: `toolchain go1.27.5` to `go1.27.4`; `go F` to the old
floor; a stray `= go1.26.11` in `ci.yml`. Each must exit non-zero and name its
file; the clean tree exits 0. The handoff says the experiment ran and what each
failure looked like.

Exit: `python3 scripts/check_versions.py .` exits 0 on the tree,
`python3 scripts/check_versions_test.py` exits 0 and shows all three plants
caught (rows 1, 2, 8, 10, 24).

### Phase 3: gates

1. This Mac: `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- make
   gate` with `SELFUPDATE_REQUIRE_PYTHON=1` ends `overall=0` with `vuln
   rc=0`. The gate includes `go test -race` (`scripts/gate.sh:167`), so it is
   a race-bearing heavy run.
2. The `go126` steps under the cached floor toolchain (verified present:
   `<GOMODCACHE>/golang.org/toolchain@v0.0.1-go1.26.12.darwin-arm64`, `GOMODCACHE`
   from `go env GOMODCACHE`; no download), as `GOTOOLCHAIN=local GOPROXY=off
   <GOMODCACHE>/golang.org/toolchain@v0.0.1-go1.26.12.darwin-arm64/bin/go`:
   version test, `go build ./...`, `go vet` for linux, windows, darwin with
   `CGO_ENABLED=0`, `govulncheck ./...`, and the full-module `go test -count=1
   -timeout 20m ./...`, which is a heavy run and goes through
   `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- env GOTOOLCHAIN=local
   GOPROXY=off <that go> test -count=1 -timeout 20m ./...`.
3. `govulncheck ./...` exit 0 under `go1.27.5` and the floor; none of the six
   GO ids in the output (row 18).
4. Linux machine, after `pick-host`: `run-on-host --need linux --race --
   make gate` (once; it includes the race run, so no separate `go test -race`).
   Windows laptop: `run-on-host --need windows -- go
   test -count=1 -timeout 20m ./...`. One run per host at a time.
5. Build `internal/cmd/selfupdate-release` once with `go build` and show
   `go version -m <binary>` printing `go1.27.5` (row 19); the binary is built
   to a scratch path and not run.
6. `actionlint`, `scripts/check-workflows.sh` (its tests), `make
   check-records`, `make markdownlint`, `make docs-check`, `make
   disclosure-check`, `python3 scripts/check_versions_test.py`; each exit
   status before any filter.

Exit: no blocker; every decided row checked; plants caught.

### Phase 4: stage and hand to the owner

Pre-add checks on the changed `.go` files (`make pre-add-check
FILES="..."` through `run-heavy`); stage by path; show `git diff --cached
--stat`. The owner commits and pushes. **CI on the owner's push is the final
check:** `validate` on Linux, macOS and Windows, `installer-containers` and
`release-rehearsal-check` print `go1.27.5` in `setup-go`; `go126` prints the
floor; both `govulncheck` steps print "No vulnerabilities found."; the two
rehearsal `build` jobs print the stand-in's `go` line. **If CI picks a
different Go,** stop: read the `setup-go` input and the `toolchain` line in
that run's checkout, record a deviation, and do not retry or loosen a
check.

### Phase 5: the release (on the owner's word only)

`v1.26.4` is the first tag of the program: gobble-cli 0088 and
magic-cli-remote 0258 move their workflow pins to it only after the owner
tags it, and before their own tags.

1. **Pre-tag commit** (MADR row 23): `## Unreleased` becomes `## v1.26.4 -
   <date>`; the guide gains `### From v1.26.3 to v1.26.4` (no exported API
   change; `make apicheck` compatible with `v1.26.3`; the floor, the
   toolchain, the advisories; a caller moves its workflow pins to the new
   commit); the guide's `:242` becomes "Require go-selfupdate-lib `v1.26.4`,
   with `go 1.26.12`", and its allowlist entry in `scripts/check_versions.py`
   is removed in the same commit. `make gate` `overall=0` (as Phase 3 step 1).
   `scripts/check-release-tag.sh v1.26.4` exit 0.
2. The owner tags. If the tag is made on a date other than 2026-12-11, the
   `## v1.26.4` heading's date in `CHANGELOG.md` changes to the tag's date in
   the same commit.
3. **Post-tag pin commit** (MADR row 23), with the tag's commit SHA from `git
   ls-remote ... 'refs/tags/v1.26.4^{}'`: the `v1.26.3` pointers that name
   the current release or its commit, re-grounded at HEAD, in `README.md`,
   `docs/architecture.md`, `docs/guides/building-releases.md` and the guide
   move to `v1.26.4`; history stays. Exit: the `git grep` for `v1.26.3`
   finds only history; `python3 scripts/check_versions.py .`, `make
   docs-check`, `make check-records` and `make markdownlint` exit 0.
4. The tag's CI, and the proxy check: the proxy's `go.mod` for the tag says
   the new `go` and `toolchain` lines.

## Verification

* **V1 (red):** exit 3 under `go1.26.11`; 0 under `go1.27.5` and `go1.26.12`.
* **V2 (agreement):** `scripts/check_versions.py` exits 0 and its committed
  tests fail on three plants.
* **V3 (local):** `make gate` `overall=0`; race and Windows tests pass; no
  advisory of MADR row 18; `go version -m` shows `go1.27.5`.
* **V4 (CI):** every job on the toolchains Phase 4 names.
* **V5 (release):** open until the owner's word; `v1.26.4` is the program's
  first tag, and the callers' pin moves follow it.
* **V6 (docs):** `git grep` for `1.27.4`, the old floor and, after Phase 5, `v1.26.3`
  outside records, earlier changelog entries, earlier guide sections, 0045
  rows and `githubupdater.go:104` finds nothing but history; records, links, identifiers and
  markdownlint are clean.

## Rollout and Rollback

Before the tag, revert by new commit. After it, fix in a further patch
release. A consumer is affected only when it takes the release, and only if it
builds with exactly the old floor and `GOTOOLCHAIN=local`. No host changes.

## Execution Record

Pass 1, 2026-12-11. The MADR is `accepted` and this plan `in-progress` on the
owner's approval of all eight plans in waves (2026-12-11). Build stops before
the owner's tag; the owner commits, pushes and tags. Two deviations, recorded
in pass 2 (below).

* **Phase 0.** HEAD `43d33c7`. Every cited line matched (`go.mod:3`, `:5`;
  `ci.yml:322-340`; the ten fixtures; AGENTS.md, README.md, SECURITY.md,
  architecture.md, guide section 1 and `:242`). `go mod tidy -diff` exit 0;
  `go list -m all` lists no `x/net` or `x/crypto`. `govulncheck` v1.9.0, database
  updated 2026-12-11 21:51 UTC, `GOPROXY=off`: go1.26.11 exit 3 (GO-2026-7049,
  -7051, -7052); go1.27.4 exit 3 (from the cached binary, `GOTOOLCHAIN=local`;
  GO-2026-7038, -7049, -7051, -7052 reached); go1.26.12 exit 0 "No
  vulnerabilities found."; go1.27.5 exit 0.
* **Phase 1.** Edited `go.mod` (`go 1.26.12`, `toolchain go1.27.5`), `ci.yml`
  (`go126` comment, `go-version`, version test), the ten fixtures, AGENTS.md,
  README.md, SECURITY.md, `docs/architecture.md`, guide section 1 (heading
  renamed; `git grep` found no link to the old anchor), a `CHANGELOG.md`
  `## Unreleased` entry, and the two 0047 index rows. `go mod tidy -diff` exit 0,
  `go.sum` unchanged. README.md's status paragraph says "The next release,
  `v1.26.4`" until the post-tag commit (Phase 5 step 3) rewrites it.
* **Phase 2.** `scripts/check_versions.py` and `scripts/check_versions_test.py`
  (standard library, run by path, not wired anywhere). The sweep reads
  every `1.26.y`/`1.27.y` token in `.go`, `.sh`, `.yml` files and `go.mod`
  files outside `docs/` and a four-file data allowlist (`buildinfo_test.go`,
  `gotool.go`, `stage_test.go`, `githubupdater.go`), and requires each to be
  the floor or the toolchain; the current-state prose of the five docs and the
  newest changelog section is checked by pattern, so history is never read.
  Seen failing: `SCRIPT=<no-op checker that exits 0>` made 5 of 7 cases print
  `AssertionError: 0 == 0 : FAIL plant in <file> not caught: exit 0`. With the
  real checker: clean tree exit 0; plants `toolchain go1.27.4` (names
  `ci.yml`, `AGENTS.md`), `go 1.26.11` in `go.mod` (names `ci.yml`,
  `stamp_test.go`), stray `= go1.26.11` in `ci.yml` (`ci.yml: go126 version
  test: says 1.26.11, want 1.26.12`, exit 1), a fixture pin, stale README
  prose, and, after the pre-tag edit, the stale guide step, each exit
  non-zero naming its file. A plant whose OLD text is absent fails the case.
  Final: `Ran 8 tests ... OK`.
* **Phase 3.** All exits captured before any filter.
  * `make gate`, this macOS machine, `run-heavy`, `SELFUPDATE_REQUIRE_PYTHON=1`:
    `overall=0`, `vuln rc=0 No vulnerabilities found.`, `apicheck rc=0
    compatible with v1.26.3`.
  * `make gate`, the Linux machine, `run-on-host --need linux --race`:
    `overall=0`, `vuln rc=0`.
  * `go test -count=1 -timeout 20m ./...`, the Windows laptop: exit 0, 22 `ok`
    lines, no `FAIL`.
  * `go126` steps under the cached go1.26.12 (`GOTOOLCHAIN=local`,
    `GOPROXY=off`): `GOVERSION` go1.26.12; `go build`, `go vet` for host,
    windows, darwin (`CGO_ENABLED=0`) exit 0; `govulncheck` exit 0; full
    `go test -count=1 -timeout 20m ./...` through `run-heavy` exit 0, 22 `ok`.
  * `govulncheck ./...` exit 0 under go1.27.5 and go1.26.12; none of the six
    GO ids appears.
  * `internal/cmd/selfupdate-release` built to a scratch path:
    `go version -m` prints `go1.27.5`.
  * `actionlint`, `check-workflows.sh --rule pins`, `check-workflows_test.sh`,
    `make check-records`, `make markdownlint`, `make docs-check`, `make
    disclosure-check`: each exit 0.
* **Phase 4.** `make pre-add-check` over the eight changed `.go` files through
  `run-heavy`: "8 file(s) clean (gofmt, golangci-lint, go vet, go test,
  govulncheck)". Staged by path; the owner commits. CI on the owner's push is
  the final check (see Phase 4).
* **Phase 5 step 1 (pre-tag edits, on the owner's ruling of 2026-12-11, see
  Deviation A).** `## Unreleased`
  renamed `## v1.26.4 - 2026-12-11` and its guide link added; the guide gained
  `### From v1.26.3 to v1.26.4`; the guide's migration step now reads "Require
  go-selfupdate-lib `v1.26.4`, with `go 1.26.12`"; the stale-line allowlist in
  `scripts/check_versions.py` is emptied. `scripts/check-release-tag.sh
  v1.26.4` exit 0; `check_versions.py` exit 0; a second `make gate` on this
  macOS machine ends `overall=0`, `vuln rc=0`. Steps 2 to 4 (tag, post-tag pin commit, tag CI and
  proxy check) are the owner's and a later pass's.

Pass 2, 2026-12-11 (fixes of the code review's findings; no Go file changed).

* **Deviation A (2026-12-11).** Phase 5 step 1's pre-tag edits ride the same
  staged change as Phase 1, where the PLAN had them as a separate pre-tag
  commit. The owner ruled on 2026-12-11: "One commit is fine (Recommended)".
  The pin change and the release edits land as one commit, which the owner
  tags `v1.26.4`.
* **Deviation B (2026-12-11).** Phase 2's sweep reads `.go`, `.sh`, `.yml`,
  `.yaml` and `go.mod`, skips all Markdown and `docs/`, and its allowlist of
  stale lines is empty; the PLAN said "every 1.26.y / 1.27.y outside the
  records, earlier changelog entries and a named allowlist". The current-state
  prose is checked by pattern instead (row 24), and row 10's `git grep` covers
  the rest of the Markdown. The code review judged this a correct reading of
  row 24.
* **Sweep pattern.** `TOKEN` in `scripts/check_versions.py` now also matches
  the `go1.27.4` form (`toolchain go…`, `GOTOOLCHAIN=`, `GOVERSION`) and still
  excludes `v1.26.x` library versions. All four `DATA_FILES` entries still
  hit the new pattern (probe with the allowlist emptied: `githubupdater.go:104`,
  `gotool.go:58`, `stage_test.go:305,315,340`, `buildinfo_test.go:62,76`), so
  the allowlist stands. New plants, outside the `go126` job so only the sweep
  sees them: a stray `GOTOOLCHAIN=go1.27.4`, an extra `= go1.26.11` line; and
  a case that `v1.26.3` and `v1.27.4` library versions stay clean. Red first:
  the pass-1 script (from the index) under the new tests failed both new
  plants with "not caught: exit 0" (11 tests, 2 failures); the fixed script
  passes all 11.
* **Docs.** `README.md` status reads "From `v1.26.4` the module requires Go
  1.26.12"; the MADR's stale "stays `proposed`" sentence now records the
  acceptance; `docs/architecture.md` lists `check_versions.py` and
  `check_versions_test.py`; the CHANGELOG heading date rule is in Phase 5
  step 2.
* **actionlint.** `actionlint` on the workflows: exit 0, empty output.

Pass 3, 2026-12-11 (Phase 5 steps 3 and 4, after the owner's tag).

* **Tag.** The owner tagged `v1.26.4`: annotated, tag object
  `9d09f5fd525c6ff87ace933a2dcd89c44131050e`, peeled to
  `70358cb2fdef26c66c2e7fb1d16d0829f44c409b` (`git ls-remote --tags origin
  'refs/tags/v1.26.4^{}'`). `git for-each-ref refs/tags/v1.26.4
  --format='%(creatordate:short)'` prints `2026-12-11`, the CHANGELOG
  heading's date, so step 2 needs no edit.
* **Step 3, the post-tag pin commit (staged, not committed).** The pointers
  that name the current release or its commit moved to `v1.26.4` and
  `70358cb2fdef26c66c2e7fb1d16d0829f44c409b`: `README.md` (current release,
  `go get`, the workflow pin; the "From `v1.26.4`" status paragraph already
  spoke of the release as the floor's start and needed no edit),
  `docs/architecture.md` (current release and commit),
  `docs/guides/building-releases.md` (the intro, three workflow pins, the
  `ls-remote` line) and the migration guide (every `go get ...@v1.26.4`, the
  "gives `v1.26.4`" Check lines including the new section's, the current-release
  sentence, the section 3 diff pin, the `ls-remote` line, "from `v1.26.4`
  with 1.27.5", "`v1.17.2` to `v1.26.4` nothing"; a `v1.26.4` sentence and
  link added beside the `v1.26.3` one). `git grep` for `v1.26.3` outside
  `docs/decisions` and `docs/reports` now finds only history: the CHANGELOG
  `v1.26.3` entry and its mention in the `v1.26.4` entry, README.md's floor
  history, the 0045 index row, the guide's floor history, its `v1.26.3`
  section and the `from v1.26.3 with 1.27.4` clause, and the checker and its
  test's `v1.26.3` examples. `python3 scripts/check_versions.py .` exit 0
  ("ok; floor 1.26.12, toolchain 1.27.5"); `make docs-check` exit 0 (1056
  links in 123 files, 0 broken); `make check-records` exit 0 (110 records, 0
  findings); `make markdownlint` exit 0 (0 issues).
* **Deviation C (2026-12-11, MADR row 24; found by acp-go-sdk2's review of a
  sibling checker).** `TOKEN`'s lookahead `(?![\w.])` missed a version token
  followed by a period (`go1.27.4.` at a sentence end, `go1.27.4.linux-amd64`).
  It is now `(?!\w|\.\d)`: a period then a digit still means a longer
  version, and `v1.26.x` library versions stay unmatched (the lookbehind is
  unchanged). Red first: the committed checker (from `git show HEAD:`) under
  the two new plants, `# stray: built with go1.27.4.` and `# stray:
  go1.27.4.linux-amd64.tar.gz` in `ci.yml`, failed both with
  `AssertionError: 0 == 0 : FAIL plant in .github/workflows/ci.yml not
  caught: exit 0` (13 tests, 2 failures, exit 1). With the fix, `python3
  scripts/check_versions_test.py` ends `Ran 13 tests ... OK` and each plant
  exits non-zero naming `ci.yml:2: 1.27.4 is neither`. The `DATA_FILES`
  allowlist is re-checked against the new pattern: each of the four files
  still holds hits (`buildinfo_test.go` 2, `gotool.go` 1, `stage_test.go` 3,
  `githubupdater.go` 1; versions 1.27.1, 1.26.6, 1.27.3), and the tree sweep
  finds no new hit outside them, so the allowlist stands.
* **Step 4, tag CI and proxy.** Run 48911120264 (`CI`, push, head
  `70358cb2fdef`): completed `success`, 18 of 18 jobs `success`. `setup-go`
  printed go1.27.5 in `validate` (ubuntu-24.04, macos-15, windows-2025),
  `installer-containers` and `release-rehearsal-check`, and go1.26.12 in
  `go126`; both `govulncheck` steps (`go126`, `validate (ubuntu-24.04)`)
  printed "No vulnerabilities found."; the two rehearsal `build` jobs printed
  go1.26.12, the stand-in's `go` line; the identity legs report `v1.26.4
  (release) 70358cb2fdef`. The proxy's `v1.26.4.mod` says `go 1.26.12` and
  `toolchain go1.27.5`; its `.info` names ref `refs/tags/v1.26.4`, hash
  `70358cb2fdef26c66c2e7fb1d16d0829f44c409b`.
* **Status.** The PLAN stays `in-progress`: the pin commit and the checker
  fix above are staged and wait for the owner's commit; V6's final `git grep`
  is run against that commit. The callers' pin moves (gobble-cli 0088,
  magic-cli-remote 0258) are their own plans.

### Post-tag commit landed (2026-12-11)

The owner committed the pin commit and checker fix as `01e20a6` and pushed
it. CI run 48921158538 on `01e20a6` ended `success`, 18 of 18 jobs; the Docs
run 48921158554 ended `success`. V6's final `git grep -n 'v1\.26\.3'` outside
`docs/decisions` and `docs/reports`, on that commit, finds only history: the
`v1.26.3` CHANGELOG section and the `v1.26.4` entry's comparison, README's
"`v1.26.3` requires 1.26.11" comparison, the guide's earlier migration
sections and toolchain list, and the checker's comment and test data. The
callers: gobble-cli moved its pins to `v1.26.4` and released `v0.13.0`
(its 0088 PLAN is complete); magic-cli-remote's 0258 build is in progress.
This PLAN stays `in-progress` until magic-cli-remote's pin move lands, its
last open dependency.

### Close (2026-12-12)

magic-cli-remote's 0258 build, with its go-selfupdate-lib workflow pins and
requirement at `v1.26.4`, was committed as `e5bbbae` and pushed; its CI run
48994713505 ended `success` (9 of 9 jobs, Go 1.27.5). Both callers are on
`v1.26.4`. Every Completion criterion is met; this PLAN is `complete`.
