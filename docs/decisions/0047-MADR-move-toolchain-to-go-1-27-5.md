---
status: accepted
date: 2026-12-11
decision-makers: owner
consulted: "govulncheck v1.9.0 run on this repository under go1.27.5, go1.26.11 and go1.26.12, 2026-12-11; go.dev's download list (`?mode=json&include=all`), read 2026-12-11; the two sibling repositories that call this module's workflows, read-only"
informed: the fleet's programs, which require this module and call its workflows
---
# Build and test with Go 1.27.5 through the `toolchain` line, and settle the floor against the same advisories

## Context and Problem Statement

The owner's statement of 2026-12-11, relayed by the coordinator: "i had to
update the go version and toolkits to 1.27.5 due to a CVE vulnerability that
just came out. i want the environment assessed, documentation updated, and
stable before we resume real coding work." The coordinator measured that a
Go security release landed that day and that `govulncheck -mode=binary` on
installed fleet binaries built with go1.27.4 reached GO-2026-7037, -7038,
-7039, -7049, -7051 and -7052 (standard library `net/http`,
`net/http/httputil`, `net/http/internal/http2`, `mime/multipart`,
`encoding/json`, `encoding/json/v2`), each fixed in go1.27.5. The owner ruled
that installed binaries are fixed by patch releases after the pins land;
tags and releases are the owner's.

`go.mod` says `go 1.26.11` and `toolchain go1.27.4` (`go.mod:3`, `:5`). The
question: how should this repository's builds, the release tools it hands
to callers, and its declared floor follow?

**Owner rulings, 2026-12-11.** Floor: "raise the floor to 1.26.12 anywhere
relevant" (this record's row 2: option A, `go 1.26.12`, the floor CI job at
exactly 1.26.12). Publish-workflow pins: "Sequence it (Recommended)": the
owner tags go-selfupdate-lib `v1.26.4` first, and gobble-cli and
magic-cli-remote then move their workflow pins to it before their own tags.
Scripts and releases: "Accept all eight (Recommended)", whose item 7 makes
the one-off verification scripts committed Python under `scripts/`, with
their plants as tests, and whose item 2 keeps this repository's release
decided ("go-selfupdate-lib's v1.26.4 stays decided").

**Evidence index.** Read or observed on 2026-12-11 at HEAD `43d33c7`, clean
tree, unless it says otherwise.

* **E1, the pins [read].** `go.mod:3` `go 1.26.11`, `go.mod:5`
  `toolchain go1.27.4`. The only other `go.mod` is the release rehearsal's
  stand-in caller, `internal/cmd/selfupdate-release/testdata/fixture/go.mod:3`
  (`go 1.26.11`, no `toolchain` line). There is no `go.work`. This module is
  a published library; its consumers inherit its `go` line and not its
  `toolchain` line (E10).
* **E2, how each CI job chooses Go [read].**

  | Job | Source | Lines |
  | :--- | :--- | :--- |
  | `validate` (three OSes), `installer-containers`, `release-rehearsal-check` | `setup-go` `go-version-file: go.mod`, so the `toolchain` line | `ci.yml:48`, `:370`, `:423` |
  | `go126` (the floor job) | `go-version: '1.26.11'`, `GOTOOLCHAIN: local`, a version test `= go1.26.11`, and a comment naming 1.27.4 | `ci.yml:322-340` |
  | the two rehearsal `build` jobs | the reusable build workflow, reading the stand-in's `go.mod` (`go 1.26.11`, so Go 1.26.11) | E3, E1 |
  | `docs.yml` | no `setup-go` | (`go-version` absent, read) |

  `actions/setup-go` v7.0.0's README, quoted in 0018-MADR's evidence: "If the
  `toolchain` directive is present, its version is used; otherwise, the
  action falls back to the `go` directive."
* **E3, the reusable workflows [read]. This record owns the publish
  workflow's Go; the caller owns the build workflow's.**
  * `build-selfupdate-release.yml:104-109` sets up Go with
    `go-version-file: src/${{ inputs.module-dir }}/go.mod`, the **caller's**
    `go.mod`; `:114` and `:240` set `GOTOOLCHAIN: local`. The caller's
    `toolchain` line, or, with none, its `go` line, decides the build. At
    this date gobble-cli and magic-cli-remote each say `go 1.27.4` and no
    `toolchain` line (`go.mod:3`), so a build through this workflow is on
    1.27.4 until each caller moves its own line. That move is the callers'
    records, not this one.
  * `publish-selfupdate-release.yml:135` and `:310` set up Go with
    `go-version-file: .core-lib-release-tools/go.mod`, this module's
    `go.mod` at the **pinned release** (`:89` checks it out to that path);
    `:151` and `:320` set `GOTOOLCHAIN: local`. So a caller's signer and
    archive check are built with the `toolchain` line of the release it
    pins. The callers pin the commit of `v1.26.3`
    (`1dffdc9dee24a7534513dc51c9039408be37c09b`, in gobble-cli's
    `ci.yml:193`, `:205`). **A fix reaches them only in a new release**
    (0029-MADR's last Decision Driver, as 0045-MADR E9 repeats).
* **E4, `govulncheck ./...` at HEAD [observed].** govulncheck v1.9.0, run
  from this Mac, each with `GOTOOLCHAIN=<version> GOFLAGS=-mod=mod`; output
  in the session scratchpad (`vuln-<version>.txt`):

  | Toolchain | Exit | Result |
  | :--- | :--- | :--- |
  | `go1.27.5` (this Mac's default) | 0 | "No vulnerabilities found." |
  | `go1.26.12` | 0 | "No vulnerabilities found." |
  | `go1.26.11` (**the declared floor**) | 3 | GO-2026-7052, GO-2026-7051, GO-2026-7049, each "Found in: net/http@go1.26.11", "Fixed in: net/http@go1.26.12" |
  | `go1.27.4` | not run here; the PLAN's phase 0 runs it | the toolchain is in this Mac's module cache and runs as `GOTOOLCHAIN=local <GOMODCACHE>/golang.org/toolchain@v0.0.1-go1.27.4.darwin-arm64/bin/go` (`GOMODCACHE` from `go env GOMODCACHE`). `GOTOOLCHAIN=go1.27.4` fails "not downloaded" only because an empty `golang.org/dl` wrapper at `~/go/bin/go1.27.4` shadows it. The coordinator measured the same advisories under 1.27.4 |

  **So the `go126` job's `govulncheck` step, run on the floor, goes red on
  its next run, exactly as 0045-MADR E4 found for 1.26.10.** go1.26.12
  exists and is stable on go.dev's list (E8).
* **E5, the hosts [coordinator's measurement; this Mac re-read].** Every
  dev host runs go1.27.5 with `GOTOOLCHAIN=go1.27.5`; `go version` here
  prints `go1.27.5 darwin/arm64`. So a local run ignores the `toolchain`
  line, and only CI shows it taking effect.
* **E6, `golang.org/x/net` and `x/crypto` [observed].** `go list -m all`
  lists neither, and `go mod why -m golang.org/x/net golang.org/x/crypto`
  says "main module does not need module" for both. The requirements are
  `x/mod v0.42.0`, `x/sys v0.49.0`, `x/term v0.47.0` (`go.mod:10-12`). The
  `x/net` and `x/crypto` advisories (GO-2026-7051/7052 in `x/net` below
  v0.64.0, GO-2026-5932) cannot apply to this module's own graph. Not
  shown: a consumer that pulls them in itself, which is that consumer's.
* **E7, mentions of 1.27.4 and 1.26.11 outside records [read, `grep`,
  2026-12-11]; classified.**

  | File | Lines | Class |
  | :--- | :--- | :--- |
  | `go.mod` | 5 | current state: becomes `go1.27.5` |
  | `.github/workflows/ci.yml` | 323 (comment) | current state |
  | `AGENTS.md` | 58 | current state |
  | `README.md` | 28 (and the dated no-advisory sentence at 29-31) | current state |
  | `SECURITY.md` | 41 | current state (see Decision 5) |
  | `docs/architecture.md` | 21-22, 26 | current state at 21-22; 26 extends the toolchain history by one clause |
  | `docs/guides/migrating-from-mcplib-selfupdate.md` | 21, 2188, 2194-2195, 2201 | current state at 21; the rest describe `v1.26.3`: history, stays |
  | the same guide | 242 ("Require go-selfupdate-lib `v1.26.3`, with `go 1.26.11`") | current state: becomes `v1.26.4` and `go 1.26.12` (Decision 6; row 23) |
  | the same guide | 111, 183 | history, stays (they say what `v1.26.3` did) |
  | `CHANGELOG.md` | 20, 25 | history (the `v1.26.3` entry), stays |
  | `docs/README.md` | 115-116 | history (0045's index rows), stays |

  The floor `1.26.11` appears in `go.mod:3`, `ci.yml:322`, `:338`, `:340`,
  `AGENTS.md:57`, `:63`, `README.md:26`, `:29`, `SECURITY.md:42`,
  `docs/architecture.md:17`, `:28`, `:1018`, `:1020`, the guide's section 1
  (`:14`, `:16`, and the migration step at `:242`) and ten test fixtures: the two live pins
  `buildinfo/stamp_test.go:41` and the stand-in's `go.mod:3`, and eight data
  fixtures (0045-PLAN's P1 table lists them; each is a `go 1.26.11` line,
  `installer_ps_test.go:574`, `plan_test.go:214`,
  `testproc_test.go:209`, `go-fuzz_test.sh:30`, `archive/main_test.go:79`,
  `codesign/live_darwin_test.go:49`, `e2e_running_test.go:71`,
  `imageverify_test.go:85`). Test data that names a version as data
  (`stage_test.go`, `buildinfo_test.go`) and
  `selfupdate/githubupdater.go:104` ("Go 1.27.3's" `DefaultTransport`) are
  not pins and stay (0045-MADR E7).
* **E8, go.dev's list [read].** `https://go.dev/dl/?mode=json&include=all`,
  2026-12-11: `go1.27.5` is first; `go1.26.12` and `go1.26.11` are both
  `stable`.
* **E9, who consumes this [read-only].** gobble-cli and magic-cli-remote
  (`go 1.27.4`) pin both workflows to the `v1.26.3` commit (gobble-cli
  `ci.yml:193`, `:205`; magic-cli-remote `ci.yml:797`, `:818`, as the review
  read them; each caller's record re-grounds its lines). Other consumers and the 0045 table are not
  re-read; 0045-MADR E8 stands for the rest.
* **E10, what a consumer inherits [read; partly documented].** The SDK
  here carries no `doc/toolchain.md`, and `go help toolchain` is not a
  topic. The installed `go doc cmd/go` text for `go mod edit -toolchain`
  and `go get toolchain@...` (`alldocs.go:1264`, `:1965`) describes the
  directive as the module's own setting; `cmd/go/internal/modload/init.go`
  uses `withToolchainRoot` for the main module's roots only (`:1477`). That
  a dependency's `toolchain` line is never applied, and its `go` line is
  the minimum a consumer must meet, is the repository's long-standing
  premise (0018-MADR, 0029-MADR, 0045-MADR) and is **not re-proved here**;
  the PLAN does not re-prove it. The proofs exist and are cited, not
  re-read: go-tui-lib 0033-MADR's E2 (the Go documentation, quoted) and
  go-llmprovider-sdk 0101-MADR's F7 (an experiment: a dependency's
  `toolchain go1.99.0` is ignored and its `go 1.99.0` is refused).
* **E11, the changelog and release convention [read].** `CHANGELOG.md` is
  newest first, one `## vX.Y.Z - date` section per release (`:11`), a
  `### Security` entry for 0045, links to the guide section and the
  records; 0045-PLAN used a `## Unreleased` section before the tag. The
  newest tag is `v1.26.3`.
* **E12, the gate [read].** `make gate` runs `scripts/gate.sh`
  (`Makefile:96`), which includes `go test -race -count=1 ./...`
  (`gate.sh:167`), `govulncheck`, the linters, apicheck, fuzz and docs
  checks.
* **E13, 0046 [read].** `0046-PLAN-move-golangci-lint-to-v2-15-0.md` says
  `in-progress` (`:2`), though its change commit `43d33c7` is HEAD and the
  pin reads `v2.15.0` in `Makefile:44`, `scripts/go-precheck.sh:145`,
  `ci.yml:207` and `docs/architecture.md:990`. It touches no Go-version
  line and none of this record's edits. It interacts only through shared
  files (`ci.yml`, `docs/architecture.md`) and by being unclosed.

## Decision Drivers

* **Ship nothing on a toolchain with a published advisory** (0018-MADR,
  0029-MADR, 0045-MADR). E4 shows go1.26.11 reaches three of them.
* **The `go126` job must test the floor `go.mod` declares**
  (0029-MADR). A job on one version and a `go` line on another prove
  nothing about either.
* **No gate is loosened.** No `govulncheck` step is skipped or excluded.
* **A fix reaches callers only in a release** (E3).
* **The tree states one toolchain and one floor.**
* **No compatibility engineering.** The owner is the only user of the
  fleet's repositories.
* **Tags and releases are the owner's.**

## Considered Options

* **A. `toolchain go1.27.5`; the floor moves to `go 1.26.12`.**
* **B. `toolchain go1.27.5`; the floor stays `go 1.26.11`, and the `go126`
  job runs on 1.26.12.**
* **C. `toolchain go1.27.5`; the floor stays and the `go126` job is left
  as it is, red on `govulncheck`, or its scan dropped.**
* **D. Change nothing.**

## Decision Outcome

Chosen option: **"A"**, because the toolchain line must move (the owner's
statement, and E3: callers get no fix otherwise), and E4 shows the floor as
declared, 1.26.11, carries GO-2026-7049, -7051 and -7052, so the floor job
cannot be both green and honest unless the floor moves. This is 0045-MADR's
own option B argument and its owner ruling D1 (floor raised to 1.26.11 for
the same reason), applied one patch on. The owner ruled the floor on
2026-12-11: "raise the floor to 1.26.12 anywhere relevant". The owner accepted the
record as a whole on 2026-12-11 (approval of all eight plans, in waves).

Under A:

1. `go.mod`: `toolchain go1.27.4` becomes `toolchain go1.27.5` (`:5`); `go
   1.26.11` becomes `go 1.26.12` (`:3`). No `require` changes; `go mod tidy
   -diff` stays clean.
2. `ci.yml`: the `go-version-file: go.mod` jobs follow the `toolchain`
   line; `go126`'s `go-version`, version test and comment become 1.26.12 and
   1.27.5. The job keeps its name.
3. The ten fixtures follow the floor (two are live pins, 0045-MADR E10).
4. The current-state docs in E7 say 1.27.5 and 1.26.12, cite this record
   and add a changelog entry; history stays.
5. A release follows (decided below): `v1.26.4` from `main`, tagged by the
   owner. It is the first tag of the program: gobble-cli and
   magic-cli-remote move their workflow pins to it before their own tags
   (the owner's "Sequence it (Recommended)").
6. The migration guide's current-state line (`:242`) becomes `v1.26.4` with
   `go 1.26.12`, in the pre-tag commit (row 23).

### State table

| # | Input or condition | Status | Outcome and the check that pins it |
| :-- | :--- | :--- | :--- |
| 1 | `go.mod` `toolchain` line | decided | `go1.27.5`. Pinned by the committed version-agreement check (row 24), which fails on a planted `go1.27.4` copy, and by CI's `setup-go` logs printing 1.27.5 |
| 2 | `go.mod` `go` line (the floor); the `go126` job | decided | option A, the owner's ruling "raise the floor to 1.26.12 anywhere relevant": `go 1.26.12` at `go.mod:3`, and the `go126` job at exactly 1.26.12 (`ci.yml:338`, `:340`). Pinned by the committed version-agreement check (row 24) and its plants, and by E4's `govulncheck` exits (3 under 1.26.11, 0 under 1.26.12) |
| 3 | CI `go-version-file: go.mod` jobs (`ci.yml:48`, `:370`, `:423`) | decided | no edit; they follow row 1. Pinned by the `setup-go` logs in CI on the owner's push |
| 4 | the two rehearsal `build` jobs (stand-in `go.mod`) | decided | they build with the stand-in's `go` line, i.e. the floor (row 2); they change with the stand-in. Pinned by their `setup-go` logs |
| 5 | the publish workflow's Go (`go-version-file: .core-lib-release-tools/go.mod`) | decided | follows row 1 for any caller that pins the new release; no workflow edit. Pinned by the tag's CI and, in a caller, by its logs |
| 6 | the build workflow's Go; the callers' workflow pins to this release | out of scope | the build workflow's Go is decided by each caller's own `go.mod` (E3); gobble-cli and magic-cli-remote are on `go 1.27.4` and move in their own records. Moving their `go-selfupdate-lib` workflow pins to `v1.26.4` is also theirs (gobble-cli 0088, magic-cli-remote 0258 each gain a row and a PLAN step); this record's duty is the order in row 13 |
| 7 | the floor job's `GOTOOLCHAIN: local` | decided | stays; it stops the `toolchain` line switching the job. Pinned by `scripts/check-workflows.sh` (pins rule) and the job's version test |
| 8 | ten test fixtures with a `go` line | decided | follow row 2 (all ten, one floor); the two live pins fail under `-mod=readonly` otherwise (0045-MADR E10). Pinned by the committed version-agreement check (row 24) and the tests |
| 9 | `x/net`, `x/crypto` | out of scope | in neither `go list -m all` nor `go mod why` (E6); nothing to bump. Pinned by `go mod tidy -diff` and `govulncheck ./...` exit 0 |
| 10 | doc mentions: current state | decided | the E7 rows marked current change in the same commit as `go.mod`, except the guide's `:242` line, which changes in the pre-tag commit (row 23). Pinned by the version-agreement check (row 24) and a `git grep` sweep |
| 11 | doc mentions: history | decided | stay (`CHANGELOG.md` earlier entries, guide sections for earlier releases, 0045 rows, test data, `githubupdater.go:104`) |
| 12 | `SECURITY.md` | decided | its "Supported versions" section states library minors only, no Go version (`:14-19`); only `:41-42` (which `govulncheck` toolchains run in CI) changes, in row 10's commit. No new supported-Go-versions claim is added |
| 13 | the release | decided | `v1.26.4`, a patch, because a fix reaches callers only in a release (E3) and the pin commits of both callers wait on it. It stays decided under the owner's "go-selfupdate-lib's v1.26.4 stays decided". It is the **first tag of the program**: per the owner's "Sequence it (Recommended)" the owner tags `v1.26.4` first, and gobble-cli (0088) and magic-cli-remote (0258) then move their workflow pins to it before their own tags (gobble-cli `v0.13.0`, magic-cli-remote `v0.29.0`). Cut on the owner's word; the PLAN stops before the tag. Pinned by `scripts/check-release-tag.sh v1.26.4` exit 0 and the PLAN's Phase 5 |
| 14 | what the release changes for consumers | decided | row 2 raises consumers' minimum Go by one patch; their `go.mod`s (`go 1.27.4` or later) already exceed it. Pinned by the changelog and guide entries |
| 15 | changelog | decided | `## Unreleased` with a `### Security` entry in the same commit, renamed at the pre-tag commit (0045-PLAN P1, P5) |
| 16 | Linux, macOS, Windows CI | decided | all three `validate` legs print `go1.27.5` after the owner's push; the floor job runs on Linux only (as now) |
| 17 | local gates | decided | `make gate` includes `go test -race -count=1 ./...` (`scripts/gate.sh:167`), so it is the only race run: on this Mac under `run-heavy -- make gate`, on the Linux machine under `run-on-host --need linux --race -- make gate`, plus a Windows laptop `go test`; no separate `go test -race` run; no `-race` on WSL. Local runs use 1.27.5 whatever the line says (E5) |
| 18 | `govulncheck` clean | decided | `govulncheck ./...` exits 0 under `go1.27.5` and the floor of row 2, and none of GO-2026-7037, -7038, -7039, -7049, -7051, -7052 appears |
| 19 | `go version -m` of a built binary | out of scope | this repository ships no binary of its own that a user installs; the rehearsal builds are test artifacts. (The PLAN still builds the release tool once and shows its Go.) |
| 20 | `0046-PLAN` | decided | does not block: it edits other lines. Its plan stays `in-progress` for the owner or coordinator to close; this build neither changes nor depends on it. Staged edits to `ci.yml` and `docs/architecture.md` rebase on `43d33c7`, which already holds 0046's change |
| 21 | rollback | decided | before the tag, a new revert commit; after it, a further patch release. No history rewritten |
| 22 | dirty-tree rule | decided | at HEAD the tree is clean; any later owner work in `docs/README.md` or a touched file is staged hunk-wise, not swept |
| 23 | the pre-tag and post-tag pointer commits | decided | **Pre-tag commit** (Phase 5): `CHANGELOG.md` `## Unreleased` renamed `## v1.26.4 - <date>`; the guide's new `### From v1.26.3 to v1.26.4` section; the guide's current-state line `docs/guides/migrating-from-mcplib-selfupdate.md:242` to "Require go-selfupdate-lib `v1.26.4`, with `go 1.26.12`". **Post-tag pin commit** (after the owner tags, because the pinned commit SHA does not exist before): the `v1.26.3` pointers that name the current release or its commit move to `v1.26.4` and its commit, in `README.md` (`:26`, `:35`, `:181`), `docs/architecture.md` (`:37`), `docs/guides/building-releases.md` (`:27`, `:180`, `:191`, `:205`, `:292`) and the guide (`:35`, `:38`, `:163`, `:187-188`, `:196`, `:459`, `:559`, `:598`, `:603`, `:650`, `:655`, `:694`); history sentences stay. Phase 5 re-grounds these lines at HEAD. Exit: `git grep` for `v1.26.3` outside records, earlier changelog entries and earlier guide sections finds only history; `scripts/check_versions.py` exit 0; `make docs-check`, `make check-records` and `make markdownlint` exit 0 |
| 24 | the version-agreement check | decided | the owner's "Accept all eight (Recommended)", item 7: a committed Python script `scripts/check_versions.py` (standard library only, floor 3.12) with its plants as tests in `scripts/check_versions_test.py` (the convention of `scripts/check_records_test.py`), built in the PLAN's build phase; no bash. The owner's answer to QA, 2026-12-11: "Gates check pins only (Recommended)". The script reads prose (the E7 docs and a tree sweep), so it is run by path in the PLAN and is never wired into CI, a make gate or `check-records` (no Makefile edit); standing ruling kept: "No doc checks are added to gates" (coordinator `fleet/rulings.md`, "Docs kept current across the fleet"). The tests build the scratch copies themselves and refuse a plant unless OLD occurs once. Pinned by `python3 scripts/check_versions_test.py` and `python3 scripts/check_versions.py .`, each run by path, exit 0, and each plant making the checker exit non-zero and name its file |

### Consequences

* Good, because CI, the gates and the release tools of a caller that pins
  the next release build with a standard library `govulncheck` reports clean
  (E4).
* Bad, because the change touches `go.mod`, `ci.yml`, ten fixtures, the
  current-state docs and two new scripts, runs full CI, and needs a tag and
  the callers' pin moves.
* Bad, because consumers' minimum Go rises by one patch.
* Neutral, because hosts already run 1.27.5 (E5): CI's logs, not a local
  run, show the `toolchain` line taking effect.

### Confirmation

* **Before:** E4's `govulncheck` under `go1.26.11` exits 3, and under the
  cached `go1.27.4` it reaches the advisories (repeated at the PLAN's phase 0
  from the module cache; the 1.27.4 run uses the cached path of E4).
* **After:** `govulncheck ./...` exits 0 under `go1.27.5` and the floor;
  the committed version-agreement check passes and its tests fail on planted
  wrong toolchain, floor and stray-pin copies (rows 1, 2, 24); `make gate` ends `overall=0`; CI on
  the owner's push prints 1.27.5 for the `go.mod`-driven jobs and the floor
  for `go126`.
* **Release:** the tag's CI passes; the proxy's `go.mod` for the tag says
  the new `go` and `toolchain` lines.

## Pros and Cons of the Options

### A. Toolchain 1.27.5, floor 1.26.12 (chosen; the owner's floor ruling)

* Good, because floor, floor job, fixtures and docs all name an
  advisory-free patch, and the job tests what `go.mod` declares.
* Bad, because consumers' minimum rises by one patch.

### B. Toolchain 1.27.5, floor stays, job on 1.26.12

* Good, because no consumer minimum changes and fewer files move.
* Bad, because the job and the declared floor disagree, which 0029-MADR
  rejected.

### C. Floor stays, job red or scan dropped

* Good, because it changes the least.
* Bad, because the next CI run fails, or a gate is loosened; both are
  refused.

### D. Change nothing

* Good, because nothing is tagged.
* Bad, because callers' release tools keep building with the vulnerable
  1.27.4 and the floor job goes red.

## More Information

### Not verified

* That CI's `govulncheck` v1.8.0 (`Makefile:57`, `ci.yml:222`, `:353`)
  reports these advisories: only v1.9.0 ran here. The database is shared.
* E10's dependency-toolchain semantics beyond source reading.
* That `actions/setup-go` v7.0.0 installs 1.27.5 and 1.26.12 on a runner: no
  run has done it.
* Whether the advisories are exploitable in a client library: `govulncheck`
  exits 3 on a reachable symbol regardless.

### Links

* [0045-MADR](0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md),
  the model for this record, and
  [0029-MADR](0029-MADR-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md),
  [0018-MADR](0018-MADR-move-toolchain-to-go-1-27-2.md).
* [0046-MADR](0046-MADR-move-golangci-lint-to-v2-15-0.md) and its
  [PLAN](0046-PLAN-move-golangci-lint-to-v2-15-0.md).
* [GO-2026-7049](https://pkg.go.dev/vuln/GO-2026-7049),
  [GO-2026-7051](https://pkg.go.dev/vuln/GO-2026-7051),
  [GO-2026-7052](https://pkg.go.dev/vuln/GO-2026-7052).
