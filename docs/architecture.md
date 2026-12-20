# Architecture

How `go-selfupdate-lib` is put together, as it is now. This file carries no
history and no rationale: the records under [decisions/](decisions/) hold the
argument, and [README.md](README.md) indexes them.

## What it is

A Git repository for the Go module `github.com/maccavelli/go-selfupdate-lib`,
the fleet's self-update library: `buildinfo` and `selfupdate` at the top,
each `selfupdate` subpackage in a directory under `selfupdate/`, no root
package, and no released binary. `internal/cmd/selfupdate-release` and
`internal/cmd/selfupdate-note` are tools the workflows build from source. It was `go-core-lib` up to `v1.4.1`.
It also hosts the two reusable GitHub Actions workflows that programs using
`selfupdate` build and publish their releases through.

The module requires Go 1.26.12 and three modules: `golang.org/x/mod v0.42.0`,
`golang.org/x/sys v0.49.0` and `golang.org/x/term v0.47.0`, their releases
of October 2026
([0039-MADR](decisions/0039-MADR-refresh-golang-x-requirements.md)). `go.mod`'s
`toolchain go1.27.5` line makes CI and the publish workflow's release tools
build with Go 1.27.5. Go 1.27.2 moved them off ten advisories in 1.27.1's
standard library ([0018-MADR](decisions/0018-MADR-move-toolchain-to-go-1-27-2.md)),
1.27.3 off GO-2026-6809, in `crypto/x509`
([0029-MADR](decisions/0029-MADR-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md)),
1.27.4 off GO-2026-6859, in `net/http`
([0045-MADR](decisions/0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md)),
and 1.27.5 off GO-2026-7037, -7038, -7039, -7049, -7051 and -7052, in the
standard library's `net/http` family, `mime/multipart` and `encoding/json`
([0047-MADR](decisions/0047-MADR-move-toolchain-to-go-1-27-5.md)).
The `go` line is 1.26.12, the advisory-free patch of the older supported
line, because the library needs nothing from 1.27; CI's `go126` job builds,
vets and tests with it
([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D8,
Amendments A1, A7 and A8). `go.mod` also retracts `[v1.0.0, v1.4.1]`, the tags that
declared `github.com/maccavelli/go-core-lib`, so the module's version
list starts at `v1.5.0`
([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D7).
Its current
release is `v1.27.0`, an annotated tag on commit
`3bc0f45a663c5b2b0a476de0c707054725a09640`. `v1.5.0`, the first under this
path, is the annotated tag on commit
`6deaa524cfb28aad90bea97a6d9162e5b4257204`.

## Tree

```text
README.md                   repository entry; links here
LICENSE                     Apache License 2.0
AGENTS.md                   rules for agents: dependencies, records, checks, commits
CHANGELOG.md                every release from v1.5.0, newest first
SECURITY.md                 how to report a vulnerability, the supported
                            versions, and what an update proves
go.mod, go.sum              the module and its three requirements
Makefile                    development targets (below)
.golangci.yml               golangci-lint configuration
.markdownlint-cli2.jsonc    Markdown lint configuration
.gitattributes              LF line endings, except the byte-exact parity fixtures
.github/workflows/
  ci.yml                    CI
  docs.yml                  the documentation checks, for a change to
                            Markdown alone
  build-selfupdate-release.yml     reusable build workflow (workflow_call):
                            builds, checks, packs and stages from a spec
  publish-selfupdate-release.yml   reusable release workflow (workflow_call)
scripts/
  gate.sh                   the full pre-commit gate, one line per step
                            (make gate)
  check-docs.sh             link and anchor check, the identifier check
                            against the pre-push guard's deny list and
                            for home directory paths, and the check of
                            this page's file counts
  check_records.py          the records' names, pairs, statuses and index;
                            --next prints the next number
  check_records_test.py     its offline tests
  check_versions.py         run by path, never wired into CI: the tree
                            states one floor and one toolchain (go.mod,
                            ci.yml, Go-version tokens, current-state prose)
  check_versions_test.py    its offline tests, one planted break per case
  plant-copy.sh             copies the tree with one planted break, so a
                            new test is seen to fail outside the tree
  go-precheck.sh            the pre-add check
  verify-selfupdate-release.sh     validates a staged release set
  selfupdate_manifest.py    the verifier's SHA256SUMS parser, as a module;
                            the differential test calls it too
  refuse-existing-release.sh       refuses a tag that already has a release
  release-latest-flag.sh    the latest-flag rule: a stable tag below the
                            current latest is published --latest=false
  check-release-tag.sh      the tag rule: strict, or a listed prerelease
                            channel; the workflow and the verifier call it
  check-installers.sh       lints the installer templates, or a staged
                            release's installers: shellcheck, dash -n and
                            PSScriptAnalyzer
  check-workflows.sh        parses workflows as YAML: no ${{ }} in a run script,
                            every repository-scoped gh step sets GH_REPO,
                            a top-level permissions block, and every action
                            pinned to a commit SHA
  workflow-shape_test.sh    holds the two reusable workflows' step order,
                            guards and permissions in place, and ci.yml's
                            and docs.yml's paths, triggers, targets and
                            pins in step
  check-api-compat.sh       fails on an incompatible exported API change
                            against the newest v1.* tag (apidiff)
  go-fuzz.sh                fuzzes each fuzz target of a package in turn
  requirements-workflow-check.txt  hash-pinned PyYAML for check-workflows.sh
  *_test.sh                 offline tests for each of those scripts
.claude/ .grok/ .opencode/  per-agent pointers to AGENTS.md
opencode.json
buildinfo/                  the library-owned build stamps
selfupdate/                 the self-update package
  cli/                      the canonical update command
  selfupdatetest/           its exported test doubles
  archive/                  tar.gz, zip and gz release assets: selection
                            and extraction
  codesign/                 opt-in macOS re-signing and signature checks
  verify/ghattest/          opt-in build-provenance check, through gh
  verify/signednote/        opt-in check of a signed release statement over
                            SHA256SUMS
  releasespec/              the release spec: products, platforms, packaging,
                            extras, channels and installers, for the program
                            and CI
  service/                  what the reference service lifecycles share,
                            and the handoff
    systemd/                the systemd lifecycle, and sd_notify
    launchd/                the launchd lifecycle
    scm/                    the Windows SCM lifecycle
    taskscheduler/          the Windows Task Scheduler lifecycle, over COM
    servicetest/            conformance checks for a Lifecycle and a
                            Runner, and a reference fake service
internal/winproc/           the library's process starts: no console
                            window, no batch file; the ancestor walk and
                            the liveness check
internal/procfs/            Linux /proc reads for service.Supervised:
                            parent, start time, state, binary
internal/redact/            what the formatters of four option types
                            share: an environment's values hidden
internal/errprefix/         a wrapped error's prefix, composed so the
                            line names the package once
internal/testproc/          test support: fixture builds that ignore the
                            git state around them, helper-process waits,
                            and the goroutine leak check
internal/cmd/selfupdate-note/  the release signer: keygen, and sign for the
                            publish workflow; never released
internal/cmd/selfupdate-release/  the workflows' logic: plan, build, stage,
                            check, identity, installer; never released
  installer/                the install.sh and install.ps1 templates, each a
                            working script with a values block to fill
                            (Installers, below)
  testdata/fixture/         a module of its own: cmd/relay, which the
                            tests and CI's rehearsal build, and
                            cmd/nostamp, with no buildinfo, which the
                            tests check the build step refuses
docs/
  README.md                 record index and the "I want to…" table
  architecture.md           this file
  decisions/                MADR and PLAN records
  reports/                  REPORT records
  guides/                   how-to guides
```

## Go code

| Directory | Package | Non-test files | Test files | Non-standard imports |
| :--- | :--- | :--- | :--- | :--- |
| `buildinfo/` | `buildinfo` | 1 | 3 | none |
| `selfupdate/` | `selfupdate` | 48 | 91, including six fuzz targets, plus `testdata/SHA256SUMS.{valid,invalid}`, 23 `testdata/manifest-parity/` cases, 15 `testdata/golden/` files and 1 `testdata/fuzz/` seed | `x/mod/semver`, `x/sys/unix`, `x/sys/windows`, `x/term` (and `internal/winproc`, `internal/errprefix`) |
| `selfupdate/cli/` | `cli` | 4 | 9, plus 53 `testdata/golden/` and 9 `testdata/migration/` files | `x/term` (and `selfupdate`, `buildinfo`) |
| `selfupdate/selfupdatetest/` | `selfupdatetest` | 3 | 3 | none (`selfupdate` itself) |
| `selfupdate/archive/` | `archive` | 3 | 8, including three fuzz targets, plus a real GoReleaser `testdata/` checksum file and 9 `testdata/fuzz/` seeds | none (`selfupdate`, `internal/errprefix`) |
| `selfupdate/codesign/` | `codesign` | 2 | 4 | none (`selfupdate`, `service`, `internal/errprefix`) |
| `selfupdate/verify/ghattest/` | `ghattest` | 2 | 4, plus a `testdata/` capture of `gh attestation verify --format json` | none (`selfupdate`, `service`, `internal/redact`, `internal/errprefix`) |
| `selfupdate/verify/signednote/` | `signednote` | 3 | 4, including a fuzz target | `x/mod/semver`, `x/mod/sumdb/note` (and `selfupdate`, `internal/errprefix`) |
| `selfupdate/releasespec/` | `releasespec` | 4 | 5, including a fuzz target, plus 4 `testdata/` specs and 3 `testdata/fuzz/` seeds | none (`selfupdate`, `archive`) |
| `selfupdate/service/` | `service` | 22 | 30 | `x/sys/windows` (and `selfupdate`, `internal/winproc`, `internal/procfs`, `internal/redact`, `internal/errprefix`) |
| `selfupdate/service/systemd/` | `systemd` | 9 | 19, plus 3 `testdata/` captures of `systemctl show` | none (`selfupdate`, `service`, `internal/errprefix`) |
| `selfupdate/service/launchd/` | `launchd` | 7 | 15, plus 7 `testdata/` captures of `launchctl print` and `list` | none (`selfupdate`, `service`, `internal/errprefix`) |
| `selfupdate/service/scm/` | `scm` | 7 | 14 | `x/sys/windows`, `x/sys/windows/svc`, `x/sys/windows/svc/mgr` (and `selfupdate`, `service`, `internal/winproc`, `internal/errprefix`) |
| `selfupdate/service/servicetest/` | `servicetest` | 4 | 4 | none (`selfupdate`, `service`) |
| `selfupdate/service/taskscheduler/` | `taskscheduler` | 15 | 19, plus 12 `testdata/definitions/` captures of task XML as registered and as stored, and the one-shot handoff task as stored | `x/sys/windows` (and `selfupdate`, `service`, `internal/winproc`, `internal/errprefix`) |
| `internal/winproc/` | `winproc` | 5 | 4 | `x/sys/windows` |
| `internal/procfs/` | `procfs` | 3 | 4 | none |
| `internal/redact/` | `redact` | 1 | 1 | none |
| `internal/errprefix/` | `errprefix` | 1 | 1 | none |
| `internal/testproc/` | `testproc` | 1 | 1 | none |
| `internal/cmd/selfupdate-note/` | `main` | 1 | 1 | `x/mod/sumdb/note` (and `signednote`) |
| `internal/cmd/selfupdate-release/` | `main` | 12, plus the 2 `installer/` templates | 11, plus the `testdata/fixture/` module (2 programs, 2 specs, an extra) | none (`buildinfo`, `selfupdate`, `archive`, `releasespec`) |

- `selfupdate` began as `mcplib` `v1.6.0`'s `selfupdate` (commit
  `4e1f9a53e265`), and its `v1.0.x` API is that package's. It differs from
  that source in:
  - its import path and package comment;
  - four Windows-only lint fixes;
  - the fixes of
    [0003-MADR](decisions/0003-MADR-remediate-debugging-pass-findings.md)
    and of [0004-MADR](decisions/0004-MADR-evolve-selfupdate-api-and-tui-support.md)
    Phase 0;
  - the additive Phase 1 API of that MADR, which `make apicheck` keeps
    compatible with the newest `v1.*` tag.
- The Phase 1 API, by file:
  - **asking without installing:** `checker.go` (`Checker`, shared with
    `Run`'s discovery) and `checkcache.go` (`CheckCached`, `CheckStore`,
    `NewFileCheckStore`, and since `v1.6.0` `CheckOutcome`, which caches
    the deterministic errors);
  - **output:** `jsonreporter.go`, `document.go` (`Result.Document`),
    `adapters.go` (the `…Func` adapters, `DiscardReporter`,
    `MultiReporter`, `NonInteractiveConfirmer`), and the progress and
    outcome events in `updater.go`;
  - **credentials:** `credentials.go`, with the lazy credential chain and
    its cross-origin stripping in `github.go`;
  - **integrity and probes:** `manifestverify.go`, `imageverify.go`
    (ELF, Mach-O, PE), and `probe.go` (staged and post-install probes);
  - **installers:** `TwoPhaseSession`, `StagingOwner` and
    `NewManagedInstallerFor` (`types.go`, `session.go`, `managed.go`), and
    `NewManagedInstallerWith` with `ManagedOptions`, whose
    `ReplaceBeforeStop` replaces a running service's binary before the stop
    (`managed.go`, [0020-MADR](decisions/0020-MADR-precheck-gofmt-errors-and-replace-before-stop.md)), and
    `DryRun`, `KeepPrevious` and `CleanupPending` (`updater.go`,
    `session.go`, `standalone.go`); the interrupted-update journal
    (`journal.go`) and `KeptBackups` (`standalone.go`, `managed.go`).
- The API of [0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md), by file:
  - **the common path:** `githubupdater.go` (`NewGitHubUpdater`,
    `GitHubUpdaterOptions`, and `DefaultHTTPClient`);
  - **seams:** `Clock`, `ClockFunc`, `Config.Clock` and
    `CheckerConfig.Clock` (`types.go`, `adapters.go`, `checker.go`),
    `NewVersionProberWith` and `VersionProbeOptions`
    (`probe.go`), and `slogreporter.go` (`NewSlogReporter`);
  - **the source contract:** host-neutral `Release` and `Asset` docs
    (`types.go`), and `selfupdatetest`'s `conformance.go`
    (`VerifyReleaseSource`, `SourceCase`);
  - **typed errors:** `HTTPError`, a non-2xx response that no sentinel
    describes (`errors.go`), and `service.CommandError`, a service
    manager command that exited non-zero (`service/errors.go`);
  - **contexts:** `service.HandOffHopContext` (`handoffhop.go`) and
    `service.LoadHandOffEnvContext` (`handoffenv.go`), whose context
    bounds the real run's wait for the hop;
  - **redaction:** `String`, `GoString`, `Format` and `LogValue` on
    `Credential` (`credentials.go`) and `GitHubOptions` (`github.go`),
    and `String`, `Format` and `LogValue` on `*GitHubSource`
    (`github.go`), none of which prints a token. Since `v1.24.0`, the
    same four methods on `service.Command` (`service/runner.go`),
    `service.HandOff` (`service/handoff.go`), `service.ExecOptions`
    (`service/execreconciler.go`) and `ghattest.Options`
    (`verify/ghattest/ghattest.go`) print no `Env` value. They share
    `internal/redact`
    ([0040-MADR](decisions/0040-MADR-close-four-open-items-after-v1-23-1.md) D2-A).
- The Phase 2 core API:
  - **per-run options:** `runoptions.go` (`RunOption`, `RunWith`,
    `WithReporter`, `WithConfirmer`, `WithCredentials`,
    `WithProgressInterval`). An unexported `run` embeds the `Updater` and
    shadows its source, reporter, confirmer and progress interval, and the
    run's methods take it as their receiver. `GitHubSource.WithCredentials`
    gives a run its own copy of the source, client included;
  - **the interaction stream:** `stream.go` (`Start`, `Stream`,
    `Progressed`, `ConfirmNeeded`, `CredentialNeeded`, `Finished`). It is
    a mutex-guarded queue that coalesces only trailing progress, with a
    one-slot wake channel and a channel closed after `Finished`.
    `PromptCredential` finds the run's `Stream` through the run's context.
- Plans ([0038-MADR](decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) D1-A), by file:
  - **the plan:** `plan.go`: `Plan`, which is comparable; its JSON form,
    `PlanDocument`, `AssetDocument` and `PlanSchema`; `ParsePlan`;
    `Plan.Request`; and `Updater.Plan`, which runs the checks `Run` makes
    before its confirmation, then its manifest steps, reports no event and
    downloads no binary;
  - **applying it:** `Updater.Apply` (`runoptions.go`) and `StartApply`
    (`stream.go`) run `Run`'s pipeline with the plan's pins. The request
    must be the plan's, the release is fetched by the plan's tag, and its
    ID, assets, digests, operation and `SHA256SUMS` entry must be the
    plan's, or the run fails with `ErrPlanStale` (`errors.go`). `Run`,
    `Apply` and `Plan` share discovery (`checker.go`'s `fetchRelease` and
    `vet`) and the manifest steps (`updater.go`'s `manifestEntry`), so
    they cannot disagree, and `Run`'s order and events are unchanged;
  - **the handoff:** `service.EnvHandOffPlan`, `HandOffPlanFunc` and
    `LoadHandOffPlan` (`handoffplan.go`), and `cli.HandOff`'s `DetachPlan`
    and `Planned`.
- Prerelease channels
  ([0005-MADR](decisions/0005-MADR-opt-in-prerelease-channels.md)):
  - **the grammar:** `version.go` (`NewSemverPolicy`, `SemverOptions`),
    whose policy is a `ChannelPolicy` (`types.go`, with `ValidChannel`
    and `Admits`);
  - **the opt-in:** `Request.Channel` and `CheckRequest.Channel`, checked
    by `validateRequest`; the cache file is schema 3, which keys the
    channel and holds the cached outcome; a record of an older schema
    reads as a miss (`checkcache.go`);
  - **listing:** `ReleaseLister` and `ListOptions` (`types.go`), and
    `GitHubSource.ListReleases`, which pages `releases?per_page=30` up to
    90 releases by default and 300 at most (`github.go`);
  - **discovery:** `checker.go`. With a channel it takes the highest
    admitted release on its tag and flags alone, then checks that one in
    full; a failure is an error, never a fallback. Under a
    `ChannelPolicy`, a release whose prerelease flag disagrees with its
    tag is refused on every request, the stable channel included.
- The Phase 3 command surface
  ([0004-PLAN-v1-4-0-command-surface.md](decisions/0004-PLAN-v1-4-0-command-surface.md)):
  - **`buildinfo`** (standard library only) owns two linker variables,
    named by `VersionVar` and `KindVar`. `Identity` reports a release
    only for the stamped kind `release` with a `vX.Y.Z` or
    `vX.Y.Z-NAME.N` tag, and reads `debug.ReadBuildInfo` for display
    only. `LDFlags` returns the `-ldflags` fragment that stamps a tag
    as a release, the two `-X` stamps;
  - **`selfupdate/cli`**: `Flags` (`Bind`, `Parse`, `Request`), `Run`,
    `Exit`, `Summary`, `StdioOptions`, and `Command`, which is all of
    them in order. `Run` wraps the context with the signals and the
    timeout, picks the text or JSON reporter, and writes the summary
    line or the one result object. Nothing in the package names
    `os.Stdout` outside `StdioOptions`, which a test checks. `Help`
    returns the usage line and `HelpText`, the flags' text;
    `DefaultTimeout`, 15 minutes, bounds a run whose `Options.Timeout`
    is zero; and `FlagSet` is the part of a flag set `Bind` needs,
    which `*flag.FlagSet` and pflag's `*FlagSet` both satisfy;
  - **`selfupdate.UserAgent`** (`useragent.go`) builds
    `product/version (goos/goarch)` for `GitHubOptions.UserAgent`.
- `selfupdatetest` provides `NewRelease`, `FakeSource`,
  `RecordingReporter`, `ScriptedConfirmer`, and `GitHubServer`, a fake
  GitHub API on one TLS origin whose asset requests redirect to a second,
  which can require a bearer token or a custom-header credential, and
  records the credential headers' names on each request. Since `v1.23.0`,
  `FakeSource.Publish` and `GitHubServer.Publish` publish a release while
  a test runs, with IDs no release had before, and `VerifyReleaseSource`
  requires `ByTag` to return `Latest`'s release and asset IDs.
- The reference service lifecycles
  ([0011-MADR](decisions/0011-MADR-reference-service-lifecycles.md)):
  - **`service`:** the command runner (`runner.go`), the eight sentinel
    errors, `ErrBinaryMismatch` among them, which a reconciler returns
    for a definition or process that runs another binary
    ([0042-MADR](decisions/0042-MADR-keep-go-identifiers-out-of-run-time-messages.md)),
    and `CommandError` (`errors.go`), `PollHealthy` (`poll.go`), `ExecReconciler` and its
    version 1 receipt (`execreconciler.go`), and the handoff: `Detacher`,
    `HandOffIfInside`, `HandOffFunc`, `ReportFunc` and the result file
    (`handoff.go`), `DetachProcess` (`detach*.go`), the private
    environment file (`handoffenv*.go`), named by `ArgHandOffEnv` for a
    Task Scheduler run and private to the user on Windows, the plan a
    handoff carries (`handoffplan.go`), the Windows hop
    (`handoffhop.go`) and the real run's wait for the hop to exit
    (`hopwait_*.go`); the service manager's per-unit variables, which
    `ManagerEnvNames` lists and `ScrubManagerEnv` leaves out of every
    environment `service` and its backends pass on (`managerenv.go`;
    [0033-MADR](decisions/0033-MADR-scrub-service-manager-environment-from-handoffs.md));
    `SameExecutable` (`sameexec.go`); and `Supervised`, the lifecycle for
    a supervisor with no backend here, built from the program's `State`,
    `Up` and `Down`, with `ErrNoSupervisor` (`supervised.go`,
    `supervised_lifecycle.go`;
    [0035-MADR](decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md));
  - **`servicetest`** ([0038-MADR](decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) D2-A): `VerifyLifecycle`, which
    drives a `Lifecycle` through the states a `Lab` arranges and returns
    every violation joined; `VerifyRunner`, the same for a `Runner`'s
    handling of its context; and `FakeService`, an in-memory `Lifecycle`
    that is its own `Lab`. Each backend's tests, and `Supervised`'s, run
    `VerifyLifecycle` over their fake in a `testing/synctest` bubble, and
    over the real service manager in their live tests, each requiring its
    exact list of skipped checks;
  - **`systemd`:** probes over one `systemctl show` per call, read by key;
    `Stop`, `Start` and `WaitHealthy` on the unit's state and
    `InvocationID`, with the restart count read after the start, and a
    start whose new invocation failed reported as `ErrUnhealthy`; a
    drop-in for a moved binary, checked against the effective `ExecStart`
    after the reload; `Inside` by cgroup; the handoff by `systemd-run`,
    its environment file under a directory per unit; `Notify` and its
    wrappers `Ready`, `Reloading`, `Status`, `Stopping`, `Watchdog` and
    `WatchdogInterval` (`notify.go`); and the unit-name helpers `Escape`,
    `TemplateInstance` and `ValidUnitName` (`name.go`);
  - **`launchd`:** `launchctl` exit codes, `list`, and `print`'s top-level
    `pid` and `state` lines only; `Stop` waits until the job has left the
    domain and its process has exited; `Loaded`, and `Status`, every
    state from one probe; `plutil` for the plist, its values
    read with their types; a rewritten plist reloaded when the job is
    loaded but not running; `Inside` by process group or ancestry; the
    handoff by a one-shot job, and `CleanupHandOffs`, which removes the
    finished ones;
  - **`scm`:** an unexported interface over the SCM and the process table,
    which the tests fake; handles opened with only each call's rights;
    Microsoft's wait-hint and checkpoint loop; an unquoted command line
    read as `CreateProcess` reads it; `Inside` by an ancestor
    walk that checks creation times; the handoff by `DetachProcess`
    through a hop;
  - **`taskscheduler`**
    ([0021-MADR](decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md)):
    the COM API by vtable calls (`com_windows.go`), behind unexported
    `scheduler` and `registered` interfaces that the tests fake; `Stop`
    refuses a disabled task whose program runs (`ErrTaskDisabled`), then
    disables the task, asks `RequestStop`, ends the task if the program
    still runs, and waits for the recorded process, enabling the task
    again if it fails with the program still running; `Start` enables only
    what `Stop` disabled, and returns `ErrTaskDisabled` for a task disabled
    otherwise; `WaitHealthy` by a new `EnginePID`, with the last run's exit
    code on a failure; a rewrite and restore of the `Exec` path, for a task
    whose principal logs on with an interactive token, by
    `RegisterTaskDefinition` and `RegisterTask` with the saved XML;
    `Register`, `Definition` and `Delete` of the program's definition
    (`register.go`), `DiffDefinitions` over its leaf elements with schema
    defaults (`definition*.go`), and `Status` (`status.go`); `Inside` as
    `scm`'s, and the handoff by a one-shot task, `CleanupHandOffs` and the
    hop under `HopDetach` (`handoff.go`, `detach.go`)
    ([0032-MADR](decisions/0032-MADR-task-scheduler-registration-and-one-shot-handoff.md));
    and `Enable` and `Disable`, which set the task's switch and clear
    `Stop`'s record of it (`lifecycle.go`), with `Status.Disabled` to read
    it
    ([0034-MADR](decisions/0034-MADR-export-task-scheduler-enable-and-disable.md)).

  Each backend compiles on every OS and returns `ErrUnsupported` on the
  wrong one. Each has live tests against its real service manager, which
  CI runs on its OS. A GitHub runner runs `taskscheduler`'s tasks at high
  integrity, so CI runs every Task Scheduler live test but
  `TestLiveTaskUpdate`, which requires medium; a Windows host runs them
  all with `SELFUPDATE_REQUIRE_TASKSCHED=1`.
- `internal/winproc` is the one constructor for every process the
  library's packages under `selfupdate/` start ([0021-MADR](decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md) D7 and D8);
  the release tool under `internal/cmd` starts its own. On Windows:
  `CREATE_NO_WINDOW` for a child of a process with no console, a
  windowless console for the detached handoff run, and a refusal of a
  `.bat` or `.cmd` program in any spelling, which the version probe,
  `service.ExecRunner`, `ExecReconciler` and `service.DetachProcess`
  return wrapping the exported `selfupdate.ErrBatchFile` ([0022-MADR](decisions/0022-MADR-documentation-pass-after-v1-14-0.md) D3).
  It holds the ancestor walk `scm` and `taskscheduler` share, `Descends`,
  and, on Windows, `Alive`, the one check of whether a process still runs:
  a process that has exited is gone, though another process holds a
  handle to it ([0022-MADR](decisions/0022-MADR-documentation-pass-after-v1-14-0.md) A2). `AliveAccess` is the access
  it opens with, which an unelevated caller is granted
  ([0022-MADR](decisions/0022-MADR-documentation-pass-after-v1-14-0.md) A3). On Unix the
  liveness checks use `kill(pid, 0)`. `TestNoDirectProcessStart` (`selfupdate/spawn_test.go`)
  refuses any other process start in a non-test file under `selfupdate/`.
- `internal/procfs` reads `/proc/<pid>/stat` once per call
  (`ReadStat`: the parent, the start time and the state) and
  `/proc/<pid>/exe` (`Exe`), for `service.Supervised`'s inside check, its
  instances and its recorded binary
  ([0035-MADR](decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md)
  D13-C). It parses after the command name's last `)`, counts a zombie as
  gone, and returns `ErrUnsupported` off Linux.
- `internal/redact` is what the formatters of `service.Command`,
  `service.HandOff`, `service.ExecOptions` and `ghattest.Options` share
  ([0040-MADR](decisions/0040-MADR-close-four-open-items-after-v1-23-1.md)
  D2-A). `Env` hides every value and keeps the names, and `EnvText`,
  `EnvAttr`, `Quoted`, `Length` and `SetOrNil` are what `String` and
  `LogValue` print. Its depguard rule allows the standard library only.
- `internal/testproc` is test support, which only `_test.go` files
  import
  ([0023-MADR](decisions/0023-MADR-robust-test-fixtures-and-process-waits.md)):
  `GoBuild` builds a fixture with `-buildvcs=false`, so a `.git` above a
  temporary directory cannot fail it, and `Start` starts a helper and
  waits for its ready file until the test's deadline, less a grace
  period, failing at once if the helper exits first. `Build` is
  `GoBuild` for a caller with no `testing.TB`, and `Budget` is the wait's
  bound. `Proc.Wait` waits for the helper to exit and returns the same
  error on every call. `CheckNoLeak` fails a test when a goroutine that
  started after the call still runs once the test has cleaned up. It
  compares goroutine IDs read from `runtime.Stack`, not a count
  ([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D4,
  Amendment A6), and the tests of `selfupdate`, `cli`, `service` and its
  backends call it. `TestNoDirectFixtureBuild` refuses a direct
  `go build` in any test file. `TestRunTimeMessagesNameNoGoIdentifier`
  refuses a `fmt.Errorf` or `errors.New` message, outside the release
  tools and test support, that cites a record or names a Go identifier,
  except the configuration messages its allowlist names
  ([0042-MADR](decisions/0042-MADR-keep-go-identifiers-out-of-run-time-messages.md)).
  It also reads each `errprefix.Wrap` call's literal.
  `TestLiteralPrefixWrapsUseWrap` refuses a `fmt.Errorf` whose format
  is a literal `selfupdate: …: %w`, outside `internal/procfs`: such a
  wrap is `errprefix.Wrap`, so the line names the package once
  ([0043-MADR](decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md)).
  `WriteExecutable` is `os.WriteFile` under `syscall.ForkLock`, so a
  process another test starts cannot inherit the file's write
  descriptor and make Linux refuse to run it with "text file busy".
  `TestExecutableWritesUseWriteExecutable` refuses an `os.WriteFile` or
  `os.OpenFile` in a test file whose mode sets an execute bit, outside
  the body of a godoc example
  ([0044-MADR](decisions/0044-MADR-write-test-executables-under-the-fork-lock.md)).
- `cli.Options.HandOff` (`run.go`) runs `Detach`, or `DetachPlan` with a
  plan it made, before an apply, applies `Planned`'s plan in a detached
  run, and runs `Report` after an update that ran.
- Archive assets and macOS signing
  ([0012-MADR](decisions/0012-MADR-archive-assets-and-macos-codesign.md)):
  - **in `selfupdate`:** the extract stage, which runs after the
    `Verifiers` and before the transform (`Unpacker`, `UnpackRequest`,
    `Config.Unpacker`, `Selection.Packed` and `EventUnpacking` in
    `types.go`, the stage in `updater.go`); `CheckImage`
    (`imageverify.go`); `ChainTransformers` (`transform.go`);
  - **`archive`:** `NewSelector` and its naming helpers (`select.go`), and
    `NewUnpacker` (`unpack.go`), which refuses what two readers could
    read differently and checks the program's image;
  - **`codesign`:** `NewSigner`, a `Transformer`, and `NewChecker`, a
    `Prober`, over `/usr/bin/codesign` through `service.Runner`
    (`codesign.go`). It is opt-in: nothing in the module imports it.
- Build provenance ([0017-MADR](decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md)): `verify/ghattest`'s
  `NewManifestVerifier` and `NewVerifier` run `gh attestation verify`
  through `service.Runner` and check the reported certificate against a
  `Policy` again (`ghattest.go`). It is opt-in, like `codesign`.
- Release signing ([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D10):
  - **`verify/signednote`:** `New` takes a `Config` (`Repository`,
    `Keys`, `RequiredFrom`) and returns a `ManifestVerifier`. It reads
    `SHA256SUMS.note`, at most `MaxNoteSize` bytes, opens it against the
    keys, and requires the statement, `Header`'s line then the
    repository, tag, products and manifest SHA-256, to match the
    release. `Open` and `ParseStatement` read a note and a statement on
    their own. It is opt-in, like `codesign`;
  - **`internal/cmd/selfupdate-note`:** the unreleased signer. `keygen`
    writes a signer key, mode 0600, and prints its verifier key. `sign`
    reads the signer key only from `SELFUPDATE_NOTE_KEY`, never a flag,
    and opens the note it made with the verifier key it is given.
    Neither overwrites a file.
- The release spec ([0013-MADR](decisions/0013-MADR-build-and-stage-release-workflow.md), [0014-MADR](decisions/0014-MADR-shared-installer-templates.md)):
  `releasespec`'s `Parse` reads the spec a program embeds, and
  `Spec.Validate` checks it; the program takes `Spec.AssetSelector` and
  `Spec.Unpacker` from it, and the build workflow `ProductsJSON`,
  `PlatformsJSON`, `ExtrasJSON` and `ChannelsJSON`, and the installer
  settings the release tool renders ([Installers](#installers)).
- The coordinator (`updater.go`) owns the order of every step. It validates
  the selected binary and manifest itself, and parses `SHA256SUMS` before any
  staging. It pins an exact `--version`, and closes the session before
  reporting `complete`, the run's one terminal event. An error after that
  point is a `warning` event and an entry in `Result.Warnings`
  (`warnings.go`), not a failure. A check that succeeds, and a run that
  finds the program up to date, install nothing and end at `selected`: the
  result's `Operation` is the outcome, and no `complete` follows. A failed
  run's `failed` event has the error's class as its detail, the first of
  `canceled`, `deadline-exceeded`, `confirmation-required`,
  `force-required`, `latest-older`, `plan-stale`, `mutable-release`,
  `no-release`, `rate-limited`, `unsupported-platform`,
  `concurrent-update`, `managed-install`, `symlink-invocation`,
  `special-mode-bits`, `no-allowed-root` and `integrity` that the error
  matches, or `error`.
- The install path (`session.go`, `replace_*.go`, `lock*.go`, `cleanup*.go`,
  `managed.go`):
  - refuses a target when the program was started through a symlink to
    it, checked on `os.Executable`'s result and on the path `os.Args[0]`
    names, since Linux's `os.Executable` has already resolved the link.
    The refusal is a `*SymlinkInvocationError`, wrapping
    `ErrSymlinkInvocation`, that names the link, its target and its
    `SymlinkSource`: `executable`, `invocation`, or `policy` for an
    `ExecutablePath` that is a link. Its text names no Go identifier.
    For a program started through a link, `CleanupPending` does nothing
    and `KeptBackups` lists the backups beside the link's target
    (`resolveTarget`, `linkTarget`;
    [0041-MADR](decisions/0041-MADR-refuse-symlink-invocation-on-every-platform.md),
    Amendment A1);
  - locks the target directory through `os.Root`, refusing a symlinked lock
    (`openLockFile`);
  - resolves every name of the replacement through that `os.Root`, so a
    directory swapped in after the lock is never written to: the staging
    file, and the journal's and the receipt's temporary files, made with
    `O_EXCL` in the root (`rootCreateTemp`); the backup, a hard link or a
    copy (`backupFile`); the digests; the rename, `Root.Rename` on Unix;
    and the owner and mode, set through a descriptor checked to be the
    file just read (`openChecked`), not by name. On Windows the rename
    stays `MoveFileEx` by path, for its write-through and its retry of a
    busy image ([0038-MADR](decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) F8, D3-A);
  - checks that the locked directory is the one at the path before it reads
    a cleanup receipt, and re-checks it, by the handle's identity, before
    the replace, after it and before commit;
  - undoes the rename through the directory handle when the directory
    changed after it, and removes a backup that a rollback leaves as the
    target's own file;
  - refuses a staging path that is not a regular file, and a target that is
    no longer the file it resolved, replaced by another file or a symlink
    since `Begin` (`ErrConcurrentUpdate`);
  - reports a failed restore with the backup's path, in
    `Result.PendingBackup` with `Applied` false, and in the error, and
    keeps that backup as `.<base>.selfupdate-kept-<n>`, which no later
    session removes; reports `RolledBack` whenever the previous binary is
    back in place, its directory sync failed or not;
  - finishes a replacement with one `Commit` or one `Rollback`, refusing a
    second;
  - runs the restore after a failed directory sync, and managed recovery,
    on contexts the caller's cancellation does not reach;
  - writes a journal, `.<base>.selfupdate.pending`, before the replace,
    and removes it once the replacement is committed or rolled back; the
    next session keeps the backup an interrupted update's journal names as
    `.<base>.selfupdate-kept-<n>` (`journal.go`);
  - removes, under the lock, the staging files and backups a crashed
    update left beside the target (`leftovers.go`), but never a backup a
    cleanup receipt still lists, a kept backup, or anything that is not a
    regular file; a dry run removes nothing;
  - refuses a target outside the home directory and
    `TargetPolicy.AllowedRoots`; with no usable home directory and no
    root, with `ErrNoAllowedRoot`;
  - refuses a setuid or setgid target, with `ErrSpecialModeBits`, unless
    `TargetPolicy.AllowSpecialModeBits` allows it, and gives the new binary
    the old one's mode, sticky bit included, and on Unix its owner and
    group where permitted; a previous binary kept beside the target loses
    setuid and setgid;
  - starts a managed service after the update only when it was running, or
    an `EnabledLifecycle` reports it configured to start, and recovery
    restarts only what was running or what the update started; a stop
    that fails after the service stopped starts it again.

  On Windows, a busy running image is retried until the installer's lock
  timeout or the caller's context ends. An access-denied error on a
  read-only destination is not retried. A cleanup receipt may name only a
  backup of its own target, which is hashed and removed through the
  directory handle.
- The terminal confirmer reads one line per answer, a byte at a time, and
  leaves no read outstanding once a prompt is answered.
- Platform code is split by build tag: `*_unix.go` (`//go:build unix`),
  `*_windows.go`, and `*_other.go` (`!windows`): `cleanup_other.go` and
  `journal_other.go`.
- The package's GitHub `User-Agent` is supplied by the program, in
  `GitHubOptions.UserAgent`; `UserAgent` builds one, and
  `NewGitHubUpdater` builds it from `Product` and `Version`. The API
  credential is `GitHubOptions.Token`, then `Credentials`, asked on the
  first API request, then `GH_TOKEN`, then `GITHUB_TOKEN`.

## API evolution

Within `v1` the module only adds
([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md)
D6):

- **Additive only.** `make apicheck` compares the exported API with the
  newest `v1.*` tag at every commit, and an incompatible change fails it.
  Behaviour a program can see is listed in the migration guide and the
  [changelog](../CHANGELOG.md).
- **An interface a caller implements never gains a method.** `Lifecycle`,
  `InstallSession`, `TwoPhaseSession` and `ReleaseSource` are frozen; a new
  capability is a new optional interface, checked by type assertion, as
  `EnabledLifecycle`, `ReleaseLister`, `ChannelPolicy`, `CredentialedSource`
  and `StagingOwner` are.
- **An interface only the library implements is sealed** from its first
  release, with an unexported method, as `RunOption` and `Interaction` are.
- **A new constructor returns a concrete type** unless the value is a pure
  strategy, such as a selector, policy or reporter.
- **A struct stays comparable** if it was: a new field of a comparable
  struct is itself comparable, such as an interface rather than a func
  (`CheckerConfig.Clock`,
  [0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) Amendment
  A4).
- **Retirement:** a field or function to be retired gets `// Deprecated:`
  naming its replacement, and is removed only in a `/v2` module.

## Build workflow

`build-selfupdate-release.yml` is called with `spec-path`, and optionally
`module-dir` (default `.`), `extras-artifact-name`, `artifact-name` and
`retention-days` (default 7). Its token is `contents: read`. Its `build`
job, on `ubuntu-24.04`:

1. checks out its own commit at `tools/` and the caller's source, at the
   event's ref and SHA, at `src/`, neither with persisted credentials;
2. sets up the source module's Go, cache off, and builds the tool;
3. `plan`: reads the spec, picks a release (on a tag) or a rehearsal, and
   writes the publish inputs, the artifact name and the identity matrix;
   checks that the module at `module-dir` requires a release of this
   library that reads every field or value the spec uses
   (`-module-dir`), from the floors table (`specFloors` in `floor.go`):
   `installer` needs `v1.10.0`, and a `before_uninstall` hook time
   `v1.17.0`. A module below a floor fails with a message naming the
   highest floor it misses and the `go get` that reaches it; a module
   that does not require the library fails too. The library's own
   module is not checked, and a directory `replace` is skipped with a
   summary note. On a tag, it runs `check-release-tag.sh` with the
   spec's channels;
4. `build`: per product and platform, requires `buildinfo` among the
   package's dependencies, then builds with the fixed recipe
   (`CGO_ENABLED=0`, `-trimpath`, `-buildvcs=true`, `-s -w` and the
   `buildinfo` stamp, `GOFLAGS=-mod=readonly`, `GOENV=off`,
   `GOTOOLCHAIN=local`, `GOWORK=off`);
5. `stage`: checks each binary's build information (platform, tags, cgo,
   `-trimpath`, commit, clean tree, toolchain, module and package, and the
   tag as the main module's version at the repository root) and its
   image; packs archives with fixed metadata and unpacks each with the
   client's unpacker; writes `SHA256SUMS` and parses it back; copies the
   extras; when the spec has `installer`, renders `install.sh` (for a
   platform other than Windows) and `install.ps1` (for a Windows one) from
   the embedded templates, for the calling repository (`-repository`) and
   the stamp, refusing any value outside `[A-Za-z0-9._:=/,+@%-]`
   ([Installers](#installers));
6. runs the publish workflow's verifier on the staged set, and uploads it,
   with the tool cross-compiled for the identity runners.

Its `identity` job runs each staged program with the product's
`identity_args`, on its own platform's runner (`ubuntu-24.04`,
`ubuntu-24.04-arm`, `macos-15`, `windows-2025`, `windows-11-arm`), and
requires `<tag> (release)` (`rehearsal-<sha12> (local)` off a tag) as its
first line, optionally followed by a space and the commit's first 12
hex characters (`identity.go`). The plan runs no leg, and its summary
says why, for a platform with no GitHub-hosted runner (`darwin/amd64`)
or a product with no `identity_args` (`plan.go`). Its outputs are
`artifact-name`, `tag`, `rehearsal` and the four publish inputs.

## Release workflow

`publish-selfupdate-release.yml` is called with `artifact-name`,
`products-json`, `platforms-json` and `extra-assets-json`, and optionally
`prerelease-channels-json` (default `[]`), `sign` (default `false`),
`note-verifier-key`, `release-notes-file` (default `''`) and the secret
`SELFUPDATE_NOTE_KEY`. Its token has
`contents: write`, `id-token: write` and `attestations: write`.

With `sign: true`, a `sign` job runs first, in the caller's environment
`selfupdate-signing`, with a `contents: read` token. It is the only job
that sees the signer key. It checks the tag and validates the staged set
as below, then runs `internal/cmd/selfupdate-note sign` from its own
commit: the statement for `<server host>/<repository>`, the tag and the
products, over the exact `SHA256SUMS`. It opens the note with
`note-verifier-key`, and uploads `SHA256SUMS.note` as an artifact. The
signer refuses an empty key, which is what a secret the caller did not
pass is. `publish` needs `sign`, and runs only when `sign` succeeded or was
skipped because signing is off
([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md)
D10).

On a tag ref, in order, `publish`:

1. checks that the runner's `gh` has `release verify` and `release view`'s
   `isImmutable` field, and is 2.81.0 or later ([0010-MADR](decisions/0010-MADR-remediate-second-debugging-pass-findings.md) D5);
2. checks out its own commit at `.core-lib-release-tools`, to run the scripts
   above from the same commit as the workflow;
3. requires an admitted tag (`check-release-tag.sh`): a strict
   `vMAJOR.MINOR.PATCH`, or `vMAJOR.MINOR.PATCH-NAME.N` for a `NAME` in
   `prerelease-channels-json`, the rule `NewSemverPolicy` applies;
4. refuses an existing release (`refuse-existing-release.sh`), after
   proving the repository itself is readable;
5. with `release-notes-file` set only, checks the caller out at the tagged
   commit into `.release-notes-source` (a sibling of `staging/`, so the
   download is unaffected) and runs `scripts/release_notes.py` on the file.
   The script refuses a path that is absolute or has a `..`, `.` or empty
   component, a backslash or a character outside `A-Z a-z 0-9 . _ / -`, or
   is over 255 bytes; a symbolic link on the path; a file that is missing
   or not a regular file, empty or only whitespace, over 65,536 bytes, not
   UTF-8 or holding a NUL byte, starting with a byte order mark, or a Git
   LFS pointer. It copies an accepted file byte for byte to
   `$RUNNER_TEMP/release-notes/notes.md` and hands the path on. Every
   refusal happens before anything is created
   ([0048-MADR](decisions/0048-MADR-accept-release-notes-in-the-publish-workflow.md));
6. downloads the caller's artifact to `staging/`;
7. validates the staged set (`verify-selfupdate-release.sh`): regular files
   only, safe extra names, and a `SHA256SUMS` parsed exactly as the client
   parses it. Both parsers run the fixtures in
   `selfupdate/testdata/manifest-parity/`. A `format` on every platform
   object makes the release one of archives,
   `<product>-<os>-<arch>.<format>`, and `SHA256SUMS` lists those;
8. for a release of archives only, sets up Go from its own `go.mod` and
   runs `selfupdate-release check`, which reads each tar.gz and gz to its
   end with gzip (one member, its checksum, nothing after it), then
   unpacks each archive with the client's own unpacker and checks the
   program's image;
9. with `sign: true` only, downloads the `sign` job's `SHA256SUMS.note`
   to `staging/` and requires it. The validation above refuses a staged
   note, so the only note published is the signer's;
10. creates a draft, uploads the files (one argument each), attests them,
   publishes, and waits for the release to be immutable and verified. A
   prerelease tag is created with `--prerelease --latest=false`, so it
   never becomes the release stable clients read. A stable tag below the
   current latest release, such as a backport, is created and published
   with `--latest=false` too (`release-latest-flag.sh`), so clients keep
   seeing the newest one. When the current latest is not `vX.Y.Z`, the
   highest published stable `vX.Y.Z` stands in for it. A timeout on
   immutability says whether the repository's setting is off. With a
   notes file, the create command also gets `--notes-file`, beside
   `--generate-notes`: the file's text comes first, and GitHub puts the
   generated part after it. The publish step passes no notes flag.

The job runs in the concurrency group
`go-selfupdate-lib-publish-<repository>`, never cancelling a run in
progress. GitHub keeps one pending run per group: a third tag that
arrives while one publish runs and another waits cancels the waiting one,
whose tag then has no release until its publish job is re-run
([0017-MADR](decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md)
item 5). `queue: max` would keep it, once actionlint accepts the key.

Every `gh` step that acts on the calling repository sets `GH_REPO`. Every
`run:` block reads the ref from `env:` (`TAG`, `REF_TYPE`); no `${{ }}` is
interpolated into shell.

## Installers

A release spec with an `installer` block, even an empty one, makes the
build workflow render `install.sh`, `install.ps1` or both, as
`Spec.InstallerScripts` decides: `install.sh` when a platform is not
Windows, and `install.ps1` when one is. They are extras, published and
attested with the release. The details are in the building guide's
[Installers](guides/building-releases.md#12-installers).

- **Hooks:** at most 8, each a product of the release with 1 to 16
  arguments, each matching `^[A-Za-z0-9._:=/,+@%-]+$`. `before_install`
  runs the installed copy before the swap, `after_install` the new copy
  after the swap and the identity check, and `before_uninstall` the
  installed copy before the uninstall removes it.
- **Options:** `--uninstall` (`-Uninstall`); `--force` (`-Force`), with
  the uninstall only, removes the programs even when a
  `before_uninstall` hook fails; `--no-hooks` (`-NoHooks`, or
  `<PREFIX>_NO_HOOKS=1`) skips the hooks; `--dry-run` (`-DryRun`)
  changes nothing; `--product` (`-Product`) narrows the programs;
  `--dir` (`-InstallDir`) names the folder; `--verify-attestation`
  (`-VerifyAttestation`) also checks each download with `gh`; and
  `install.sh`'s `--allow-root` lets it run as root, which it refuses
  otherwise.
- **Exit codes,** as the templates' headers state them:
  - 0: installed or removed;
  - 1: a usage or environment error, or a failed `before_install` or
    `before_uninstall` hook, with nothing changed;
  - 2: a verification failure, with nothing changed or the previous
    binary restored;
  - 3: installed, but an `after_install` hook failed; or removed with
    `--force`, but a `before_uninstall` hook failed; or removed only in
    part: a program could not be removed. `install.ps1` reports a
    program Windows would not delete, such as a running one, as
    `install: could not remove <exe>; stop the program and run the
    uninstall again`. That case ships in `v1.17.1`.

## Trust model

What an update proves, and what it does not
([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md)
D9; the threat analysis is
[0004-REPORT](reports/0004-REPORT-release-signing-research.md)).

**Every run proves:**

- the release metadata and assets came over TLS, with the trust roots of
  the program's HTTP client, from the API origin and the hosts it
  redirects to, every hop HTTPS (plain http only between loopback hosts),
  and no credential sent to another origin;
- the release is published, not a draft, and immutable on GitHub, so its
  files cannot change after publication (`ErrMutableRelease` otherwise);
- each asset is complete (`uploaded`), within the limits, exactly its
  advertised size, and matches its `SHA256SUMS` entry and, when GitHub
  gives one, its digest (`ErrIntegrity` otherwise);
- an exact `--version` gets that tag, and a latest release older than the
  running one is refused (`ErrLatestOlder`): a downgrade needs an exact
  version;
- an `Updater.Apply` installs only the release its `Plan` names, with the
  same ID, assets, digests, operation and `SHA256SUMS` entry, or nothing,
  with `ErrPlanStale` ([0038-MADR](decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) D1-A).

**It does not prove:**

- **a publisher signature,** unless the program configures
  `selfupdate/verify/signednote`. Even then, a release below its
  `Config.RequiredFrom` passes with no note, so an older unsigned
  release still installs by exact version;
- **that the manifest is independent of the binary:** `SHA256SUMS` comes
  from the same release, so anyone who can publish a release, through
  repository write access and a `v*` tag, can publish a matching manifest.
  Restrict `v*` tag creation with a tag ruleset, and keep two-factor
  authentication on;
- **freshness:** a stale release served as the latest, a freeze attack
  ([TUF](https://theupdateframework.io/security/)), is mitigated only by
  TLS to the API origin; signing does not change that;
- **the hosts redirects reach:** they are not allow-listed; the checksum,
  not the host, guards the bytes;
- **that a plan came from this program:** a `Plan` is not signed. `Apply`
  requires the request to be the plan's and vets the release the plan
  names as `Run` vets one, so a changed plan can name only a release the
  request would accept: a plan for the latest release cannot install an
  older one. A plan carries no approval: `Apply` asks the `Confirmer`
  unless the request says `Yes`.

**Opt-in checks add:**

- `selfupdate/verify/signednote`: a holder of an embedded key signed this
  manifest for this repository, tag and product. A key held by an
  auto-approved CI job adds little against a compromised repository,
  whose write access is then key access; required reviewers on the
  signing environment add more
  ([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D10);
- `selfupdate/verify/ghattest`: the release was built by the expected
  workflow, through `gh attestation verify`;
- `selfupdate/codesign`: the macOS binary is signed, or is re-signed;
- `Config.Probes` and `InstallOptions.PostInstall`: the new binary runs and
  reports the expected version before the update commits.

## Tooling

- **`make` targets:** `test`, `test-sum`, `fmt`, `vet`, `lint`, `tidy`,
  `vuln`, `apicheck`, `fuzz`, `pre-add-check`, `gate`, the four
  documentation checks below, and `help`, which `make` alone runs.
- **The documentation checks** are `make markdownlint`,
  `make check-records`, `make docs-check` and `make disclosure-check`.
  Full CI and `docs.yml` both run them, so each run shares one command and
  one pin, and none of them starts `go`
  ([0036-MADR](decisions/0036-MADR-align-docs-ci-and-disclosure-gates.md)).
  `disclosure-check` reads every tracked file for a macOS, Linux or
  Windows home directory path, and, where the owner's deny list is
  present, for what it names; CI has no deny list, so the pre-push guard
  stays the check for the rest.
- **`make fuzz`** runs `scripts/go-fuzz.sh` on `selfupdate`,
  `selfupdate/archive`, `selfupdate/releasespec` and
  `selfupdate/verify/signednote`. In each it finds every fuzz target,
  refuses fewer than the package holds (five, three, one and one),
  and fuzzes each for `FUZZTIME` (default 20s), with minimization capped
  at 5 s. A failing input stays in the package's
  `testdata/fuzz/<Name>/`, where it is a seed from then on.
- **The running-copy end-to-end tests** (`selfupdate/e2e_running_test.go`).
  - The test builds a small helper twice, as `v1.0.0` and `v1.1.0`,
    with the version stamped by `-ldflags -X`, and starts the v1 build
    from the target.
  - `Updater.Run` then updates it through `GitHubServer` (a redirect and
    a token), the image verifier, both version probes and the standalone
    installer.
  - **Linux and macOS:** the commit is clean.
  - **Windows:** the running image keeps a pending backup and receipt.
    `CleanupPending` keeps both, without an error, while the old process
    runs, and clears them once it has exited.
  - Six refusals each leave the running v1 byte-identical.
  - A channel case serves a stable `v1.2.0` and a prerelease
    `v1.3.0-rc.1` under `NewSemverPolicy`: on `rc` the running copy
    becomes the rc build, and on the stable channel `v1.2.0`.
- **The manifest differential.** `TestManifestDifferential` generates 5,000
  manifests from a fixed seed. Each must be accepted or rejected alike, with
  the same entries, by `ParseSHA256SUMS` and by the verifier's own parser,
  `scripts/selfupdate_manifest.py`, run once through `python3`.
  - It skips without `python3`, unless `SELFUPDATE_REQUIRE_PYTHON=1`.
  - `SELFUPDATE_DIFFERENTIAL_N` and `SELFUPDATE_DIFFERENTIAL_SEED` widen a
    hunt.
- **`make apicheck`** runs `scripts/check-api-compat.sh`: the pinned
  `apidiff` compares the working tree with the newest `v1.*` tag (or
  `BASE=`), and any incompatible change fails it.
- **`make lint`** runs `golangci-lint run -c .golangci.yml ./...` three
  times: `GOOS=linux`, `darwin` and `windows`, each with `CGO_ENABLED=0`.
- **Import rules** are 22 `depguard` rules in `.golangci.yml`
  ([0008-MADR](decisions/0008-MADR-enforce-import-rules-with-depguard.md)):
  - `banned`: mcplib, the MCP go-sdk, go-llmprovider-sdk and Charm, in
    every file;
  - `module`: only the standard library, this module, `x/mod`, `x/sys`
    and `x/term`, in every file;
  - `buildinfo`, `internal-testproc`, `internal-winproc`, `internal-procfs`,
    `selfupdate`, `selfupdate-cli`, `selfupdatetest`, `service`,
    `service-launchd`, `service-scm`, `service-taskscheduler`,
    `service-systemd`, `service-servicetest`,
    `selfupdate-archive`, `selfupdate-codesign`, `selfupdate-releasespec`,
    `selfupdate-verify-ghattest`, `selfupdate-verify-signednote` and
    `internal-cmd-selfupdate-note`: each package's own allowed imports,
    outside its tests;
  - `other-packages`: any other package, such as
    `internal/cmd/selfupdate-release`, an `internal/` package with no rule
    of its own: only the standard library and this module.
- **`scripts/go-precheck.sh`** runs `gofmt` on the given Go files, the same
  three golangci-lint runs, `go vet` and `go test` on their packages, each
  in the module that owns it (a nested module, such as the release tool's
  fixture, with `go -C`), and `govulncheck ./...`. `make pre-add-check` runs it, and so does the
  machine-wide agent gate before an agent `git commit` that stages Go files.
- **`make gate`** runs `scripts/gate.sh`, every check a commit needs, in
  order: `gofmt`, `make lint`, `go vet`, `go test -race`, `go test
  -shuffle=on -count=2`, `go mod tidy -diff`, `make apicheck`, `make fuzz`,
  `make vuln`, every script test but the gate's own, `shellcheck`, the cross-target `go vet`,
  the link check over every tracked Markdown file, the check of this page's
  package table against the tracked `.go` files and their directories
  ([0022-MADR](decisions/0022-MADR-documentation-pass-after-v1-14-0.md)
  D2; [0040-MADR](decisions/0040-MADR-close-four-open-items-after-v1-23-1.md)
  D5-A), and the identifier check on the changed and untracked files. Each step's output goes to `GATE_OUT`, and it prints
  one `<step> rc=<N>` line; `GATE_SKIP` skips named steps. Records cite it
  in place of the session gate the 0010–0014 PLANs ran
  ([0015-PLAN](decisions/0015-PLAN-remediate-third-debugging-pass-findings.md)
  R1).
- **`scripts/plant-copy.sh FILE OLD NEW`** copies the tracked and untracked
  files with one planted break, for a new test to be seen failing outside
  the tree.
- **Tests on the production clock** ([0038-MADR](decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) D3-A): no test
  keeps a clock of its own. The timing tests of `service` and its
  backends run in `testing/synctest` bubbles, over fakes that act on the
  bubble's clock, at the documented default bounds. A test moves into a
  bubble in the same change that drops its own clock; it starts no real
  process and waits on no real file inside one, makes one bubble per
  subtest, and never depends on which of two timers due at the same
  instant fires first. `selfupdate`'s test seams are fields of the values
  that use them: the installer's file-system effects (`fsOps`), and the
  clock, the environment, the terminal check and the running platform.
  Most of its tests run in parallel. `synctest.Sleep` is not used: it is
  Go 1.27's, above the floor.
- **`.golangci.yml`** enables `revive`'s `exported`, `package-comments` and
  `var-naming` rules in place of `golint`. Test files are exempt from
  `errcheck`, `gosec`, `unparam`, `revive`, `gocritic` and `goconst`.
- **CI** (`.github/workflows/ci.yml`) runs on pushes to `main` and to
  `release/**` branches, on `v*` tags and on pull requests, on Linux,
  macOS and Windows, with the Go version read from `go.mod`, except in the
  `go126` job. A push or pull request that changes only Markdown skips
  it, and `.github/workflows/docs.yml` runs instead: the four
  documentation checks, on one Linux runner. A tag push is never
  filtered, so every tag runs CI in full ([0028-MADR](decisions/0028-MADR-skip-full-ci-for-docs-only-pushes.md)).
  CI skips only `**.md`, whose readers all run in `docs.yml`, and the
  workflow shape test fails when the two workflows' paths, triggers,
  targets or pins drift apart
  ([0036-PLAN](decisions/0036-PLAN-align-docs-ci-and-disclosure-gates.md)).
  - **Every OS:** `go test`, plus, under bash, the refuse-existing-release
    test. The installer tests must reach the runner's shells
    (`SELFUPDATE_INSTALL_REQUIRE_SHELLS`): dash and bash on Linux, `sh`
    and bash on macOS, Windows PowerShell 5.1 and PowerShell 7 on
    Windows.
  - **Linux and macOS:** `go test -race`, with
    `SELFUPDATE_REQUIRE_PYTHON=1`, so the differential runs rather than
    skips.
  - **The live tests,** each required, so a skip fails:
    - Linux: "ownership as root", the staging-owner test under `sudo`
      (`SELFUPDATE_REQUIRE_ROOT`); the systemd live tests, in system scope
      under `sudo` and in the runner's user scope
      (`SELFUPDATE_REQUIRE_SYSTEMD`); and the supervised adapter's live
      test over an s6 tree the test starts as the runner user, with `s6`
      installed from the distribution
      (`SELFUPDATE_REQUIRE_SUPERVISED`;
      [0035-PLAN](decisions/0035-PLAN-serve-supervisors-through-a-supervised-adapter.md)
      M6);
    - macOS: the launchd live tests (`SELFUPDATE_REQUIRE_LAUNCHD`) and the
      ad-hoc codesign live tests (`SELFUPDATE_REQUIRE_CODESIGN`);
    - Windows: the SCM live tests (`SELFUPDATE_REQUIRE_SCM`), and the
      Task Scheduler live tests (`SELFUPDATE_REQUIRE_TASKSCHED`) but
      `TestLiveTaskUpdate`: the runner runs the task at high integrity,
      and that test requires medium. The Windows test host runs it. A
      session probe step before them prints the job's session,
      interactivity, Explorer and integrity ([0021-PLAN](decisions/0021-PLAN-instance-race-and-ci-live-tests.md) U3).
    - Not in CI: `ghattest`'s `TestLiveVerify`
      (`SELFUPDATE_REQUIRE_GHATTEST`), which needs `gh` logged in, as CI
      has no token; and codesign's `TestLiveSignIdentity`, which needs a
      signing identity in `SELFUPDATE_CODESIGN_IDENTITY`.
  - **Linux also:** a full-history checkout; `go test -shuffle=on -count=2`;
    `go test` of `./selfupdate/...`, `./buildinfo/` and `./internal/...`
    with a `TMPDIR` that holds an empty `.git`, which a fixture build that
    stamped VCS information would fail on
    ([0023-MADR](decisions/0023-MADR-robust-test-fixtures-and-process-waits.md)
    D4-A);
    the fuzz script's test, then `make fuzz`, with the `testdata/fuzz/`
    directories of all four fuzzed packages uploaded as an artifact when
    it fails;
    `go vet` for `freebsd/amd64`, `openbsd/amd64` and `linux/386`;
    `go vet`, `gofmt`, `go mod tidy -diff`, `make lint` (golangci-lint
    v2.15.0); `make apicheck` and the API gate's test; `govulncheck` v1.8.0;
    `shellcheck` v0.11.0 (the latest release, pinned by SHA-256 and first
    on `PATH`, so actionlint's embedded checks use it too),
    `make markdownlint` (`markdownlint-cli2` 0.23.2) and `actionlint`
    v1.7.12; the installer
    lint script's test, then the script on both templates, with the
    runner's PSScriptAnalyzer; the verifier's
    fixture test; the release tag rule's test; the latest-release rule's
    test (`release-latest-flag_test.sh`); the pre-add gate's test
    (`go-precheck_test.sh`); the workflow checker, with
    every rule on both reusable workflows and `expressions`,
    `permissions` and `pins` on `ci.yml` and `docs.yml`, its test, and
    the workflow shape test, which holds the routing too; the full gate's test and the plant
    helper's; and `make check-records`, `make docs-check` and
    `make disclosure-check`.
  - **The release rehearsal:** two calls of `build-selfupdate-release.yml`
    by its local path on the release tool's fixture, one of raw binaries
    and one of archives, each with its identity runs on the five runners;
    then a job that checks both staged sets as the publish workflow
    would, without publishing, and checks their installers as rendered
    for this repository and the stamp. On `main`, a `release/**` branch
    or a pull request it rehearses; on a `v*` tag it builds the fixture as
    that release.
  - **The installer containers:** `install.sh`'s tests, built and staged
    on the runner, then run by the static test binary in `alpine:3.24.2`
    (BusyBox ash and wget, musl) and `buildpack-deps:trixie-curl` (dash
    and bash, both required, and curl), each pinned by digest, as the
    runner's user.
  - **`go126`,** on Linux, the floor toolchain: Go 1.26.12 from
    `go-version`, with `GOTOOLCHAIN=local` and a step that requires
    `go env GOVERSION` to be `go1.26.12`; `go build`; `go vet` for
    linux, windows and darwin; `go test`; and `govulncheck` v1.8.0
    under the same toolchain, so the floor's standard library is
    scanned too.
  - One run per ref (`concurrency`, cancel in progress). Actions are pinned
    to commit SHAs.

## Releasing this module

This library's own release follows
[0017-PLAN](decisions/0017-PLAN-verify-build-provenance-and-close-0015-open-items.md#release-procedure)'s
"Release procedure", as
[0025-PLAN](decisions/0025-PLAN-align-with-go-sdk-design-practices.md)
S14 and [0026-PLAN](decisions/0026-PLAN-before-uninstall-installer-hook.md)
U5 ran it:

1. the pre-tag change: `CHANGELOG.md`'s unreleased entry becomes the
   release's, and the
   [migration guide](guides/migrating-from-mcplib-selfupdate.md) gains
   its "From vX to vY" section;
2. `make gate` ends `overall=0`;
3. the push, on the owner's word, and CI green on `main`. A docs-only
   pre-tag commit runs only the docs workflow there, since CI skips
   Markdown alone, and the tag's full run in step 5 is then the proof of
   the code, which no docs-only commit changes
   ([0028-MADR](decisions/0028-MADR-skip-full-ci-for-docs-only-pushes.md));
4. `scripts/check-release-tag.sh` and the disclosure guard over the
   outgoing tag, then the annotated tag, pushed on the owner's word;
5. the tag's CI run, every job, with its identity legs printing
   `<tag> (release) <12-hex>`;
6. the pin commit, which moves every current-release pointer to the
   tag: README's, the guides', and this page's current release and its
   commit;
7. the proxy: `go list -m -json` of the tag gives its commit, and
   `@latest` resolves to it.

## What is not here

- **Any consumer's migration,** and `mcplib`'s deprecation of its own copy.
  Each is recorded in that repository.
- **Signing by default.** A publisher signature is verified only when a
  program configures `selfupdate/verify/signednote`, and a release is
  signed only when its caller sets `sign: true`
  ([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D10).
- **`Platform.Variant`.** `Platform` is `{OS, Arch}`: GOARM, GOAMD64 levels
  and musl builds are reached through a `Name` function or a selector of
  your own. A variant field would move the release spec, the workflows and
  the installers together, and waits for a consumer that needs it
  ([0025-MADR](decisions/0025-MADR-align-with-go-sdk-design-practices.md) D13).
