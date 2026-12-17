# AGENTS.md

Instructions for AI coding agents working in this repository. All agents read
this file. A repository-local `CLAUDE.md` / `.claude/rules/` / `.grok/rules/` /
`.opencode/rules.md` wins only where it is more specific than this file.

`go-selfupdate-lib` is the fleet's self-update library
(`github.com/maccavelli/go-selfupdate-lib`). It was `go-core-lib` up to `v1.4.1`
(`docs/decisions/0009-MADR-rename-to-go-selfupdate-lib.md`). Its scope is
self-update only: `selfupdate`; its `cli` and `selfupdatetest`
subpackages; `selfupdate/service` and its `systemd`, `launchd` and `scm`
backends (`docs/decisions/0011-MADR-reference-service-lifecycles.md`), and
its `taskscheduler` backend
(`docs/decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md`),
and its `servicetest` package, the conformance checks for a `Lifecycle`
and a `Runner`
(`docs/decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md`
D2-A);
`selfupdate/archive` and `selfupdate/codesign`
(`docs/decisions/0012-MADR-archive-assets-and-macos-codesign.md`);
`selfupdate/releasespec`, the release spec a program embeds and the build
workflow reads
(`docs/decisions/0013-MADR-build-and-stage-release-workflow.md`);
`selfupdate/verify/ghattest`, an opt-in provenance check
(`docs/decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md`);
`selfupdate/verify/signednote`, an opt-in check of a signed release
statement (`docs/decisions/0025-MADR-align-with-go-sdk-design-practices.md`
D10); and
`buildinfo`, which stamps the identity `selfupdate` decides on. A package
that does not serve self-update belongs in another module. It is a library
only: no packaged binary. Commands under `internal/cmd/` are build and
release tools that the workflows run from source; they are never released.
`buildinfo` and `selfupdate` are top-level
directories, and each `selfupdate` subpackage lives in a directory under
`selfupdate/`, named after it, or under `selfupdate/verify/` for a
verifier; there is no root package. Unexported helpers
shared between packages live under `internal/`: `internal/winproc` builds
every process a package under `selfupdate/` starts
(`docs/decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md`
D7), walks the process tree (`Descends`), and on Windows reads whether a
process still runs (`Alive`;
`docs/decisions/0022-MADR-documentation-pass-after-v1-14-0.md` Amendment
A2); `internal/procfs` reads a Linux process's parent, start time, state
and binary for `service.Supervised`
(`docs/decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md`
D13-C); `internal/redact` hides an environment's values, and stands in
for what a formatter does not print, for the formatters of
`service.Command`, `service.HandOff`, `service.ExecOptions` and
`ghattest.Options`
(`docs/decisions/0040-MADR-close-four-open-items-after-v1-23-1.md` D2-A);
`internal/errprefix` composes a wrapped error's prefix, so the line
names the package once
(`docs/decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md`
D2-A);
`internal/testproc` is test support that only `_test.go` files
import (`docs/decisions/0023-MADR-robust-test-fixtures-and-process-waits.md`).
Requires Go 1.26.12; built
and tested with Go 1.27.5, the `toolchain` line in `go.mod`
(`docs/decisions/0018-MADR-move-toolchain-to-go-1-27-2.md`;
`docs/decisions/0025-MADR-align-with-go-sdk-design-practices.md` D8;
`docs/decisions/0029-MADR-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md`;
`docs/decisions/0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md`;
`docs/decisions/0047-MADR-move-toolchain-to-go-1-27-5.md`). CI's
`go126` job builds and tests with 1.26.12.

## Dependencies

No module may be required without a MADR in this repository that names it.
Never import `github.com/maccavelli/mcplib`, the MCP go-sdk
(`github.com/modelcontextprotocol/go-sdk`) or
`github.com/maccavelli/go-llmprovider-sdk`: this module sits below them in the
dependency graph, and callers use it to avoid them. Charm
(`charm.land/…`, `github.com/charmbracelet/…`) stays out too; it lives in
go-tui-lib.

`depguard` in `.golangci.yml` enforces these rules, so `make lint`, the
pre-add check and CI fail on a breach
(`docs/decisions/0008-MADR-enforce-import-rules-with-depguard.md`):

- `banned` refuses the modules above, in every file, with the reason;
- `module` allows only the standard library, this module and the
  required modules, in every file;
- `buildinfo`, `selfupdate`, `selfupdate-cli`, `selfupdatetest`,
  `service`, `service-launchd`, `service-scm`, `service-systemd`,
  `service-servicetest`,
  `service-taskscheduler`,
  `selfupdate-archive`, `selfupdate-codesign`, `selfupdate-releasespec`,
  `selfupdate-verify-ghattest`, `selfupdate-verify-signednote`,
  `internal-cmd-selfupdate-note`, `internal-winproc`, `internal-procfs`,
  `internal-redact`, `internal-errprefix` and `internal-testproc` allow each package, outside its tests, only the
  imports its record names;
- `other-packages` allows any other package, an `internal/` helper with
  no rule of its own included (`internal/cmd/selfupdate-release` today),
  only the standard library and this module
  (`docs/decisions/0010-MADR-remediate-second-debugging-pass-findings.md`
  D13).

A record that adds a module or a package amends those rules in the same
commit. A new package gets its own rule, and is excluded from
`other-packages`. A new rule's name must sort after `banned`.

`go.mod` and `go.sum` change with the code that needs them: a requirement is
added in the commit that adds its first import, and removed in the commit that
removes its last. `go mod tidy -diff` is clean at every commit.

## MADR and PLAN before mutating work

**Whenever the user asks for an MADR and a plan, load the
`madr-and-plan-writing` skill first** and follow it for authoring, naming and
review. This applies both to writing a fresh pair and to amending an existing
one.

The name is exact — it is the `name:` field of the skill. A mistyped call
returns `Unknown skill`, and an agent that proceeds without the skill writes
something shaped like a MADR while missing the required headings and the
directory rule below. Verify against the filesystem rather than memory:

```bash
ls -d ~/.claude/skills/*madr* && grep '^name:' ~/.claude/skills/*madr*/SKILL.md
```

**Read-only investigation is allowed with no pair.** Reading, searching,
`git log` / `git show` / `git diff`, and existing tests or diagnostics that
do not write the tree do not need a MADR.

**Mutating work is not.** Before the first write, name the
`docs/decisions/NNNN-MADR-*` / `docs/decisions/NNNN-PLAN-*` pair being
executed, or stop and write one.

Mutating means: creating, editing, or deleting files; staging or committing
(except the bootstrap exception below); dependency or lockfile changes;
CI / config / hook changes; builds or installers that write the tree,
`$HOME`, or a live service; generating committed artifacts.

Order:

1. Investigate (read-only).
2. Write or amend the MADR (`status: proposed` unless the owner already
   decided). Present it. Do not implement.
3. Write or amend the PLAN. Present it.
4. Mutate **only after** the owner explicitly approves execution
   (`proceed`, `execute the plan`, `do phase N`). Stay inside that PLAN.
5. Anything discovered mid-execution that is out of scope waits: amend the
   pair, re-approve, then continue. Completing a phase is not permission to
   invent the next unwritten one.

Follow-up vs greenfield:

- **Same topic** (debug, leftover phase, bug found in that plan's live
  run): amend that number. Add a PLAN phase or an amendment in the MADR. Do
  not silently rewrite historical rationale.
- **Greenfield**: next unused `NNNN`, new MADR, new PLAN, same slug. No
  mutation until that PLAN is approved.

Bootstrap exception: authoring `docs/decisions/NNNN-MADR-*`,
`docs/decisions/NNNN-PLAN-*`, this file, and the per-agent pointers
(`.claude/rules/`, `.grok/rules/`, `.opencode/rules.md`) does not require a
*prior* pair. Putting source, tests, CI, or product config in that same commit
is a violation.

Commits and pushes on a protected branch follow `sysadmin-git-branch-gates`:
per-turn authorization, or a session grant from the owner's own message in this
conversation, within its words. Each tag needs the owner's word in that turn.
Each push that triggers a release or deployment needs the owner's word in that
turn; no session grant covers either. A push to an unprotected branch still
needs the owner's word in that turn.

## Records

```text
docs/decisions/NNNN-MADR-short-slug.md
docs/decisions/NNNN-PLAN-short-slug.md
docs/reports/NNNN-REPORT-short-slug.md
docs/reports/NNNN-GATES-short-slug.md
```

- `NNNN` is a zero-padded 4-digit number, one sequence across
  `docs/decisions/` and `docs/reports/`. A MADR and its PLAN share the same
  number and the same slug.
- **Next number** is the highest `NNNN` among all four kinds anywhere under
  `docs/`, plus one; `python3 scripts/check_records.py --next` prints it.
  Never reuse a number, never renumber an existing record, never leave a
  gap deliberately. `make check-records` checks these rules and the index.
- Cite records by full filename, never by number alone. Cite another
  repository's record by repository and filename; a relative link cannot reach
  it.
- A Go comment cannot link, so it may cite `NNNN-MADR <anchor>` where that
  number has one MADR. It names the full filename for a PLAN whose number
  has more than one PLAN, and for a report; every anchor names its record,
  unless the file's header comment names it; and a fact from another
  repository is restated and cited to this repository's record
  (`docs/decisions/0024-MADR-documentation-pass-after-v1-15-1.md` D2-A).
- `docs/README.md` indexes every record. Update it in the same change.

## Pre-add checks

Before staging Go files, run:

```bash
make pre-add-check                 # every tracked Go file
make pre-add-check FILES="a.go b.go"
```

It runs `scripts/go-precheck.sh`: `gofmt` on the files;
`golangci-lint run -c .golangci.yml ./...` once each for `GOOS=linux`,
`darwin` and `windows` with `CGO_ENABLED=0`, the same runs as `make lint` and
CI (`docs/decisions/0002-MADR-rehome-selfupdate-from-mcplib.md` §5);
`go vet` and `go test` on the packages the files belong to; and
`govulncheck ./...` (`GO_PRECHECK_SKIP_VULN=1` skips it offline;
`GOLANGCI_LINT=<path>` names the golangci-lint binary, as for `make lint`).
The `selfupdate` tests include `TestManifestDifferential`, which needs
`python3` and skips without it, and `selfupdate/releasespec`'s parity test
needs `python3` and `sh` the same way; set `SELFUPDATE_REQUIRE_PYTHON=1` to
make both mandatory, as CI does on Linux and macOS. The live tests,
against a real service manager, `codesign`, `gh attestation` or an
installer, skip unless their switch is set (`SELFUPDATE_REQUIRE_*`, and
`SELFUPDATE_INSTALL_REQUIRE_SHELLS` for the installers);
`docs/architecture.md`'s CI section names each, and where CI sets it.
`golint` is not used: its checks are `revive`'s `exported`, `package-comments` and
`var-naming` rules in `.golangci.yml`. A file that fails is not committed.

The machine-wide agent gate runs the same script before every agent
`git commit` that stages Go files, and denies the commit when it fails. There
is no `git add` hook on every host; do not rely on one.

`make lint` and `make vuln` must be clean before a release-shaped change.

`make gate` (`scripts/gate.sh`) runs every check a commit needs, one line
per step: gofmt, lint, vet, race, shuffle, tidy, apicheck, fuzz, vuln, the
script tests, shellcheck, cross-target vet, the link check, the
architecture table check and the identifier check. It ends `overall=0` when every step passed.
It does not run `make markdownlint`, `make check-records`, `actionlint` on a
changed workflow, or the stray-`.git` run below, which CI runs; run those by
hand when they apply.

Four `make` targets are the documentation checks, and full CI and
`.github/workflows/docs.yml` both run them, so every run shares one command
and one pin
(`docs/decisions/0036-MADR-align-docs-ci-and-disclosure-gates.md`):

- `make markdownlint`: `markdownlint-cli2`, pinned in the `Makefile`;
- `make check-records`: `scripts/check_records.py`, after its tests, on
  the records' names, MADR/PLAN pairs, statuses and the `docs/README.md`
  index;
- `make docs-check`: `scripts/check-docs.sh`'s tests, then its link check
  over every tracked Markdown file and its architecture table check;
- `make disclosure-check`: `scripts/check-docs.sh --ids --ids-optional`
  over every tracked file, which in CI checks home directory paths alone.

A change to Markdown alone does not run full CI: `docs.yml` runs the four
targets for it, and every tag runs CI in full
(`docs/decisions/0028-MADR-skip-full-ci-for-docs-only-pushes.md`). CI may
skip only paths whose every reader runs in `docs.yml`, today `**.md`; a
change that touches anything else runs full CI. `scripts/workflow-shape_test.sh`
fails when the two workflows' paths, triggers, targets or pins drift
apart, and a new path to skip is audited, then added to its `DOCS_SAFE`
set. Each step's
output is kept in `GATE_OUT` (a new temporary directory by default);
`GATE_SKIP=fuzz,vuln` skips named steps, and a record must say so. The
identifier step runs `scripts/check-docs.sh --ids` on the changed and
untracked files,
with the pre-push guard's deny list (`DISCLOSURE_DENY`, or
`~/.config/git/disclosure-deny`). The architecture table step runs
`scripts/check-docs.sh --arch docs/architecture.md`: a change that adds or
removes a `.go` file updates that page's package table in the same commit
(`docs/decisions/0022-MADR-documentation-pass-after-v1-14-0.md` D2), and a
directory that `go`'s `./...` builds needs a row
(`docs/decisions/0040-MADR-close-four-open-items-after-v1-23-1.md` D5-A). To see
a new test fail without dirtying
the tree, `scripts/plant-copy.sh FILE OLD NEW` makes a scratch copy with one
planted break
(`docs/decisions/0015-PLAN-remediate-third-debugging-pass-findings.md` R1).
OLD and NEW are Python string literals, such as `"'if err != nil {'"`;
FILE must hold OLD once; and the copy has no `.git`, so `make apicheck`
cannot run in it (the script's header).

A test that builds a Go fixture, or starts a helper process and waits for
it, uses `internal/testproc`: `GoBuild` builds with `-buildvcs=false`, so a
`.git` above a temporary directory cannot fail it, and `Start` waits until
the test's deadline and reports a helper that exits first at once
(`docs/decisions/0023-MADR-robust-test-fixtures-and-process-waits.md`).
`TestNoDirectFixtureBuild` refuses a direct `go build` in a test file.
A test that writes a file with an execute bit writes it with
`testproc.WriteExecutable`, which holds `syscall.ForkLock` so that no
process started meanwhile inherits the open file and makes Linux refuse
to run it ("text file busy"). `TestExecutableWritesUseWriteExecutable`
refuses an `os.WriteFile` or `os.OpenFile` of such a file outside a
godoc example's body
(`docs/decisions/0044-MADR-write-test-executables-under-the-fork-lock.md`).

An error message a program's user can meet at run time, one whose cause
is on the host, names no Go identifier (`pkg.Name`, `Type.Field`) and
cites no record: it states the fact, and the remedy for the program's
author goes in godoc, with a sentinel the program can match. A
configuration message, which only the author meets, may name the option
at fault. No error message cites a record; a comment beside it does.
`TestRunTimeMessagesNameNoGoIdentifier` in `internal/testproc` holds this
for every `fmt.Errorf` and `errors.New`, with an allowlist of the
configuration messages
(`docs/decisions/0042-MADR-keep-go-identifiers-out-of-run-time-messages.md`).

A wrap whose text is a literal prefix before one error, the format
`"selfupdate: …: %w"` with no other verb, is
`errprefix.Wrap("selfupdate: …", err)`. It drops the wrapped error's own
leading `selfupdate:` prefix, so the line names the package once.
`TestLiteralPrefixWrapsUseWrap` in `internal/testproc` refuses the
`fmt.Errorf` form everywhere the 0042 scan reads but `internal/procfs`,
whose wraps carry no prefix
(`docs/decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md`).

`testproc.CheckNoLeak` is the leak check the tests of `selfupdate`,
`selfupdate/cli`, `selfupdate/service` and its four backends share: a
test calls it first, and it fails the test when a goroutine that started
after the call still runs, comparing goroutine IDs rather than a count
(`docs/decisions/0025-MADR-align-with-go-sdk-design-practices.md` D4 and
Amendment A6). CI's
Linux job runs the fixture-building packages under a stray `.git`; to do
the same by hand:

```bash
d=$(mktemp -d) && mkdir "$d/.git" &&
  TMPDIR="$d" go test -count=1 ./selfupdate/... ./buildinfo/ ./internal/...
```

Cross-target commands set `CGO_ENABLED=0` explicitly: a host `go env` may
set `CGO_ENABLED=1`, and cgo cannot cross-compile to another OS here.

## Identifiers

Nothing committed carries a hostname, account name, org-internal path, or a
real-machine absolute path. Use placeholders (`<user>`, `/home/<user>/...`).

- When recording an identifier scan in a record or a commit, describe what was
  scanned for ("the local account name", "the hostname domain"); never quote
  it.
- CI holds no private deny list. `make disclosure-check` there rejects a
  macOS, Linux or Windows home directory path in any tracked file, except
  the `<user>` placeholder and, in a Windows path, the `user` redaction an
  XML fixture needs
  (`docs/decisions/0036-PLAN-align-docs-ci-and-disclosure-gates.md` D1).
  Everything else is caught locally: `make gate`'s identifier step and
  `make disclosure-check` apply the deny list where it is present, and the
  pre-push guard below.
- Pushes to GitHub pass through a global pre-push disclosure guard. Before
  asking the owner to push, run the guard itself over the outgoing commits:

  ```bash
  echo "refs/heads/main $(git rev-parse HEAD) refs/heads/main $(git rev-parse origin/main)" |
    python3 ~/.global-git-hooks/github-disclosure.py pre-push origin "$(git remote get-url origin)"
  ```

- Never bypass it with `--no-verify`.

## Commits

`git commit --no-edit`. Never pass `-m` / `--message` / `-F`. The global
`prepare-commit-msg` hook writes the message from the staged diff. This
repository sets a local `user.name` / `user.email`; do not override it.
