# Changelog

Every release of `github.com/maccavelli/go-selfupdate-lib`, newest first,
in the form of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Within `v1` every exported change is an addition, which `make apicheck`
enforces against the newest `v1.*` tag; behaviour a program can see is
listed in the
[migration guide](docs/guides/migrating-from-mcplib-selfupdate.md), one
section per release, and each entry links its section and its records.

## v1.27.0 - 2026-12-19

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1264-to-v1270),
[0048-MADR](docs/decisions/0048-MADR-accept-release-notes-in-the-publish-workflow.md) and
[0048-PLAN](docs/decisions/0048-PLAN-accept-release-notes-in-the-publish-workflow.md).

### Added

- `publish-selfupdate-release.yml` takes an optional `release-notes-file`,
  a path in the calling repository. The file is read at the tagged commit,
  checked before any release is created, and put at the top of the
  release's notes, above the notes GitHub generates. A caller that sets
  nothing gets the release it gets today.

### Unchanged

- The module still requires Go 1.26.12, and is built and tested with
  Go 1.27.5, as in v1.26.4; this release changes neither.

## v1.26.4 - 2026-12-11

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1263-to-v1264),
[0047-MADR](docs/decisions/0047-MADR-move-toolchain-to-go-1-27-5.md) and
[0047-PLAN](docs/decisions/0047-PLAN-move-toolchain-to-go-1-27-5.md).

### Security

- The module requires Go 1.26.12, not 1.26.11, and is built and tested
  with Go 1.27.5, not 1.27.4. Both older versions carry GO-2026-7049,
  GO-2026-7051 and GO-2026-7052, in `net/http`, which `govulncheck`
  reaches through `GitHubSource`'s client; Go 1.27.5 also fixes
  GO-2026-7037, GO-2026-7038 and GO-2026-7039 in the standard library.
  CI's `go126` job tests 1.26.12. A program on exactly Go 1.26.11 moves
  to 1.26.12 or later to take this release; a program on Go 1.27 already
  meets the floor.
- For a caller that pins the new release, the publish workflow builds its
  release tools with Go 1.27.5; a caller that still pins `v1.26.3` builds
  them with 1.27.4.

## v1.26.3 - 2026-11-17

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1262-to-v1263),
[0045-MADR](docs/decisions/0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md) and
[0045-PLAN](docs/decisions/0045-PLAN-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md).

### Security

- The module requires Go 1.26.11, not 1.26.10, and is built and tested
  with Go 1.27.4, not 1.27.3. Both older versions carry GO-2026-6859, in
  `net/http`, which `govulncheck` reaches through `GitHubSource`'s client.
  CI's `go126` job tests 1.26.11. A program on exactly Go 1.26.10 moves
  to 1.26.11 or later to take this release.
- For a caller that pins `v1.26.3`, the publish workflow builds its
  release tools with Go 1.27.4.

## v1.26.2 - 2026-11-10

### Fixed

- A managed install's failure names its phrase once. When the health
  check, the reconcile or a stop failed, the error read
  `selfupdate: demo: managed install failed: managed install failed`,
  then its causes, and with `ReplaceBeforeStop` a failed stop named the
  phrase three times. It now reads `selfupdate: demo: managed install
  failed`, then its causes. `errors.Is` matches `ErrManagedInstall` and
  each cause as before.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1261-to-v1262),
[0043-MADR](docs/decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md)
Amendment A1 and
[0043-PLAN](docs/decisions/0043-PLAN-name-the-package-once-in-wrapped-errors.md).

## v1.26.1 - 2026-11-10

### Changed

- An error names the package once. A run's error was
  `selfupdate: <product>: selfupdate: <reason>`, and a wrapped sentinel
  repeated the `selfupdate:` prefix once more, so a refused confirmation read
  `selfupdate: demo: selfupdate: pass --yes to apply without prompting:
  selfupdate: confirmation required`. It now reads `selfupdate: demo:
  pass --yes to apply without prompting: confirmation required`. Every
  error this module wraps behind a literal prefix drops the wrapped
  error's own leading `selfupdate:` the same way, `ErrCheckDeferred`'s
  text among them. A sentinel printed alone keeps its prefix, and
  `errors.Is` and `errors.As` match as before. A wrap whose prefix holds
  text it computes, such as a backend's binary-mismatch refusal, is
  unchanged.

### Fixed

- The repeated package name in a run's error (issue #11).

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1260-to-v1261),
[0043-MADR](docs/decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md) and
[0043-PLAN](docs/decisions/0043-PLAN-name-the-package-once-in-wrapped-errors.md).

## v1.26.0 - 2026-11-09

### Added

- `SymlinkInvocationError`, the type of the refusal to update through a
  symlink. Its fields `Link`, `Target` and `Source` carry JSON tags, and
  it unwraps to `ErrSymlinkInvocation`.
- `SymlinkSource`, which says how the link was found, with the constants
  `SymlinkSourceExecutable` (`"executable"`), `SymlinkSourceInvocation`
  (`"invocation"`) and `SymlinkSourcePolicy` (`"policy"`).
- Four sentinels for refusals whose remedy is the program's to give:
  `ErrSpecialModeBits` and `ErrNoAllowedRoot` in `selfupdate`,
  `service.ErrBinaryMismatch`, and `taskscheduler.ErrLogonType`.
- The `failed` event's classes `special-mode-bits` and `no-allowed-root`.

### Changed

- The symlink refusal's text after its prefix depends on how the link was
  found, and names no Go field: `<link> links to <target>; start <target>
  itself to update it` for a program started through the link, `the
  configured executable path <link> links to <target>` for a link in
  `TargetPolicy.ExecutablePath`, and `<link> is a symlink` when the target
  cannot be resolved.
- Ten other run-time messages state the fact, and name no Go identifier
  or record; each remedy moves to godoc. Nine of them now wrap a
  sentinel: the setuid refusal, the allowed-root refusal, the
  binary-mismatch refusals of the four backends and of `Supervised`, and
  the two `taskscheduler` logon-type refusals. The tenth, the
  `taskscheduler` stop request's, changes its text only, and the S4U
  configuration refusal drops its record citation. The guide lists each
  old and new text.
- The `failed` event's class for a setuid or setgid target, and for no
  allowed root, is `special-mode-bits` or `no-allowed-root`, not `error`.

### Fixed

- `CleanupPending` and `KeptBackups` no longer fail for a program started
  through a link (issue #10), which was new on Linux in `v1.25.0`.
  `CleanupPending` returns nil and touches nothing; `KeptBackups` lists
  the backups beside the link's target. A link in
  `TargetPolicy.ExecutablePath` is still refused by both.
- The symlink refusal no longer tells a CLI's user to set
  `TargetPolicy.ExecutablePath`, or tells a program already running the
  target to run it (issue #10).

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#26-from-v125-to-v126),
[0041-MADR](docs/decisions/0041-MADR-refuse-symlink-invocation-on-every-platform.md)
Amendment A1,
[0041-PLAN](docs/decisions/0041-PLAN-type-the-symlink-refusal-and-spare-startup-maintenance.md),
[0042-MADR](docs/decisions/0042-MADR-keep-go-identifiers-out-of-run-time-messages.md) and
[0042-PLAN](docs/decisions/0042-PLAN-keep-go-identifiers-out-of-run-time-messages.md).

## v1.25.0 - 2026-11-09

### Added

- `ErrSymlinkInvocation`, which the refusal to update a program started
  through a symlink wraps, and the `failed` event's class
  `symlink-invocation` for it.

### Changed

- The refusal message names the link and its target, and says to run the
  target or set `TargetPolicy.ExecutablePath` to it. It keeps its old text,
  `selfupdate: refusing to update through a symlink`, as its prefix.
- `TargetPolicy`, `NewStandaloneInstaller` and the package documentation
  describe the refusal, which no document described before.

### Fixed

- A program started through a symlink to its binary is refused on Linux,
  as it already was on macOS and Windows (issue #9). `os.Executable` there
  returns the resolved path, so the check never saw the link; the path in
  `os.Args[0]` is now checked too. A Linux program that updated through a
  link before is now refused.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#25-from-v124-to-v125),
[0041-MADR](docs/decisions/0041-MADR-refuse-symlink-invocation-on-every-platform.md) and
[0041-PLAN](docs/decisions/0041-PLAN-refuse-symlink-invocation-on-every-platform.md).

## v1.24.0 - 2026-11-02

### Added

- `String`, `GoString`, `Format` and `LogValue` on `service.Command`,
  `service.HandOff`, `service.ExecOptions` and `ghattest.Options`.

### Changed

- `fmt` and `log/slog` print those four with each `Env` value as
  `<redacted>`, or `<empty>` for an empty value, so a program that logs
  one no longer prints a token from its environment. `Command.Stdin`
  prints as its length, and `RestoreFunc` and the runners as `<set>` or
  `<nil>`. `encoding/json` is unchanged, and slog's JSON handler still
  encodes such a value held inside another with it.
- `taskscheduler.Options.RequestStop`'s documentation says its run is
  spent inside `Poll`'s timeout, and what `Stop` does when that timeout
  ends within the grace.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#24-from-v123-to-v124),
[0040-MADR](docs/decisions/0040-MADR-close-four-open-items-after-v1-23-1.md) and
[0040-PLAN](docs/decisions/0040-PLAN-redact-env-in-formatted-values.md) E1.

## v1.23.1 - 2026-10-30

### Changed

- The module requires `golang.org/x/sys v0.49.0`,
  `golang.org/x/term v0.47.0` and `golang.org/x/mod v0.42.0`, where it
  required `v0.47.0`, `v0.43.0` and `v0.40.0`. No exported identifier and no behaviour a
  program can see changes: `make apicheck` reports `v1.23.1` compatible
  with `v1.23.0`, and no identifier this module uses changed in those
  releases. A program that takes `v1.23.1` requires at least these
  versions.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1230-to-v1231),
[0039-MADR](docs/decisions/0039-MADR-refresh-golang-x-requirements.md) and
[0039-PLAN](docs/decisions/0039-PLAN-refresh-golang-x-requirements.md) R1.

## v1.23.0 - 2026-10-29

### Added

- Pinned update plans. `Updater.Plan` resolves a request without
  installing anything, as a `Plan`: the request, the release, its assets
  and the binary's `SHA256SUMS` entry. `Updater.Apply` installs exactly
  that release, whatever has been published since, or fails with the new
  `ErrPlanStale`; `StartApply` is `Start` for it. `PlanDocument`,
  `AssetDocument`, `PlanSchema` and `ParsePlan` are the plan's JSON form.
  A plan carries no approval: `Apply` asks the `Confirmer` unless the
  request says `Yes`. A failed run's `failed` event can have the
  `plan-stale` detail.
- The handoff carries the plan: `service.EnvHandOffPlan`,
  `service.HandOffPlanFunc` and `service.LoadHandOffPlan`, and
  `cli.HandOff`'s `DetachPlan` and `Planned`, so a detached run installs
  the release the command resolved.
- `selfupdate/service/servicetest`: `VerifyLifecycle`, with
  `LifecycleCase`, `Lab`, `Arrangement`, `Observation`, `State` and
  `Method`, checks a `Lifecycle` against the contract the managed
  installer relies on; `VerifyRunner` and `RunnerCase` check a `Runner`;
  `FakeService`, `FakeOptions` and `NewFakeService` are an in-memory
  service that is its own lab. Every backend passes it over its fake and
  its real service manager.
- `selfupdatetest`: `FakeSource.Publish` and `GitHubServer.Publish`.

### Changed

- The install resolves every name through the `os.Root` of the directory
  it locked: the staging file, the backup, the journal, the digests and,
  on Unix, the rename. A directory swapped in after the lock is never
  written to. The new binary's owner and mode are set through a
  descriptor, and a rollback that leaves the backup as the target's own
  file removes it. Windows still renames by path.
- `selfupdatetest.VerifyReleaseSource` also requires `ByTag` of the latest
  tag to return `Latest`'s release and asset IDs, which `Apply` compares;
  `Release.ID`'s documentation says so.

### Fixed

- launchd: `Stop`'s `bootout` and the wait after it share one bound,
  where each had it; `Start` on a missing property list is
  `ErrNotInstalled` at once, before any `launchctl` call; `Installed` is
  documented as ignoring its context.
- scm: `Start` on an ended context starts nothing.
- `service.Supervised`: `Start` is `ErrNotInstalled` when the supervisor
  reports the service not installed, where it ran `Up`.
- systemd: `Start` of a `Type=notify` unit whose program exits before it
  is ready also wraps `ErrUnhealthy`.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#23-from-v122-to-v123),
[0038-MADR](docs/decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) and
[0038-PLAN](docs/decisions/0038-PLAN-pinned-plans-lifecycle-conformance-and-bubble-tests.md) Q9 to Q16.

## v1.22.3 - 2026-10-28

### Changed

- The module's own tests only. No exported identifier and no behaviour a
  program can see changes: `make apicheck` reports `v1.22.3` compatible
  with `v1.22.2`.
  - The `service` package and its four backends drop their test clocks.
    Their timing tests run in `testing/synctest` bubbles on the clock
    production uses, at the documented default bounds, and take no wall
    time.
  - `selfupdate`'s test seams are no longer package variables: the
    install path's file-system effects belong to the installer and its
    sessions, and the clock, the environment, the terminal check and the
    running platform are given to the values that read them. Most of the
    package's tests now run in parallel.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1222-to-v1223),
[0038-MADR](docs/decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md) D3-A and
[0038-PLAN](docs/decisions/0038-PLAN-pinned-plans-lifecycle-conformance-and-bubble-tests.md) Q1 to Q7.

## v1.22.2 - 2026-10-27

### Fixed

- systemd's `Stop` runs `systemctl stop --no-block`, so its bound holds:
  under `TimeoutStopSec=infinity`, a program that ignores TERM held `Stop`
  for as long as it ran. A stop that outlives the bound is `ErrTimeout`.
- launchd's `Stop` runs `bootout` on a context the caller cannot end,
  bounded by the stop's bound, so a cancellation during it no longer
  returns before the job has gone. A `bootstrap` that its bound ends
  mid-run is `ErrTimeout`.
- Task Scheduler's `Stop` reports `<path> still runs after it was
  stopped` whichever clock ends its wait.
- `CommandError.Backend`'s documentation covers a program's own commands.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1221-to-v1222),
[0037-MADR](docs/decisions/0037-MADR-honour-contexts-in-backend-fakes-and-stop-commands.md) and
[0037-PLAN](docs/decisions/0037-PLAN-honour-contexts-in-backend-fakes-and-stop-commands.md).

## v1.22.1 - 2026-10-26

### Fixed

- `service.Supervised`'s `Stop`, when a stop fails with the process still
  running, calls `Up` on a context of its own, `Poll.Timeout` long. It ran
  on the stop's context, which the wait had spent, so the supervisor was
  left not wanting the service up. `Poll.Timeout` and `KillAfter` now
  count from before `Down`, and a stop that times out reports its last
  observation.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1220-to-v1221),
[0035-MADR](docs/decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md) Amendment A3 and
[0035-PLAN](docs/decisions/0035-PLAN-serve-supervisors-through-a-supervised-adapter.md) M11.

## v1.22.0 - 2026-10-24

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#22-from-v121-to-v122),
[0035-MADR](docs/decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md) and
[0035-PLAN](docs/decisions/0035-PLAN-serve-supervisors-through-a-supervised-adapter.md),
from [issue #2](https://github.com/maccavelli/go-selfupdate-lib/issues/2).

### Added

- `service.NewSupervised`, `Supervised`, `SupervisedOptions` and
  `SupervisedState`: a `Lifecycle`, `EnabledLifecycle`, `Reconciler` and
  `Detacher` for runit, s6, OpenRC or any other supervisor on Linux,
  built from the program's own `State`, `Up` and `Down`.
- `service.ErrNoSupervisor`: a service that exists but that nothing
  supervises.

## v1.21.0 - 2026-10-24

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#21-from-v120-to-v121),
[0034-MADR](docs/decisions/0034-MADR-export-task-scheduler-enable-and-disable.md) and
[0034-PLAN](docs/decisions/0034-PLAN-export-task-scheduler-enable-and-disable.md),
from [issue #8](https://github.com/maccavelli/go-selfupdate-lib/issues/8).

### Added

- `taskscheduler.Task.Enable` and `Disable`: set a task's switch. Each
  writes only on a change, and forgets that the `Task`'s `Stop` disabled
  the task.
- `taskscheduler.Status.Disabled`: the task's switch, off, which
  `Status.State` does not show while the program runs.

### Changed

- `taskscheduler.DiffDefinitions`, and so `SameDefinition`, no longer
  compare `Settings/Enabled`, the task's switch, which Task Scheduler
  writes into the stored definition when the task is disabled.

## v1.20.0 - 2026-10-24

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#20-from-v119-to-v120),
[0033-MADR](docs/decisions/0033-MADR-scrub-service-manager-environment-from-handoffs.md) and
[0033-PLAN](docs/decisions/0033-PLAN-scrub-service-manager-environment-from-handoffs.md),
from [issue #7](https://github.com/maccavelli/go-selfupdate-lib/issues/7).

### Added

- `service.ManagerEnvNames`: the variables a service manager sets for
  one unit or job.
- `service.ScrubManagerEnv`: an environment without them.

### Fixed

- The systemd, launchd, SCM and Task Scheduler handoffs,
  `service.DetachProcess` and `service.ExecReconciler` no longer pass
  on the caller's unit's or job's own variables. A systemd run had the
  caller's `INVOCATION_ID` in place of its own unit's, and its
  `NOTIFY_SOCKET`; a launchd run had the caller's `XPC_SERVICE_NAME`. A
  variable named in `HandOff.Env` or `ExecOptions.Env` still passes on.

## v1.19.0 - 2026-10-23

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#19-from-v118-to-v119),
[0032-MADR](docs/decisions/0032-MADR-task-scheduler-registration-and-one-shot-handoff.md) and
[0032-PLAN](docs/decisions/0032-PLAN-task-scheduler-registration-and-one-shot-handoff.md),
from [issue #3](https://github.com/maccavelli/go-selfupdate-lib/issues/3) and
[issue #6](https://github.com/maccavelli/go-selfupdate-lib/issues/6).

### Added

- `taskscheduler.Task.Register`, `Definition` and `Delete`: register,
  read and delete the definition a program renders, through the COM API.
- `taskscheduler.DiffDefinitions`, `SameDefinition` and `DefinitionDiff`:
  compare a stored definition with a wanted one, as values.
- `taskscheduler.Task.Status` and `taskscheduler.Status`: a task's state
  in one call.
- `taskscheduler.Task.CleanupHandOffs`, `Options.HopDetach` and
  `Options.HandOffDir`, for the one-shot handoff below.
- `service.ArgHandOffEnv`: the first argument that names a Task
  Scheduler run's environment file.

### Changed

- `taskscheduler.Task.Detach` hands an update off as a one-shot task,
  `<Name>.selfupdate.<id>`, which Task Scheduler starts outside the
  program's jobs, so a job that kills its processes on close no longer
  ends the update. `Options.HopDetach` keeps the hop.
- `service.LoadHandOffEnv` applies the file `os.Args[1]` names with
  `ArgHandOffEnv`, and removes the argument, before the hop check.
- `service.WriteHandOffEnv` gives its directory, on Windows, a protected
  access list of the current user, SYSTEM and Administrators.

## v1.18.0 - 2026-10-23

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#18-from-v117-to-v118),
[0031-MADR](docs/decisions/0031-MADR-export-default-http-client-and-launchd-status.md) and
[0031-PLAN](docs/decisions/0031-PLAN-export-default-http-client-and-launchd-status.md),
from [issue #5](https://github.com/maccavelli/go-selfupdate-lib/issues/5) and
[issue #4](https://github.com/maccavelli/go-selfupdate-lib/issues/4).

### Added

- `selfupdate.DefaultHTTPClient`, the client the library recommends for
  `GitHubOptions.Client` and `NewGitHubUpdater`'s default: transport
  timeouts and no `Client.Timeout`, new on each call.
- `launchd.Job.Loaded`, whether launchd knows the job in its domain.
- `launchd.Job.Status` and `launchd.Status`: a job's installed, loaded,
  enabled and running states and its PID, from one launchd probe, with
  JSON tags.

### Changed

- `NewGitHubSource`'s error for a nil `GitHubOptions.Client` names
  `selfupdate.DefaultHTTPClient()`.
- The migration guide's `update.go` and `ExampleNew_standalone` pass
  `DefaultHTTPClient()`; the guide passed `&http.Client{Timeout: …}`,
  which the field's documentation advises against.

## v1.17.2 - 2026-10-21

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1171-to-v1172),
[0029-MADR](docs/decisions/0029-MADR-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md),
[0029-PLAN](docs/decisions/0029-PLAN-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md),
[0028-MADR](docs/decisions/0028-MADR-skip-full-ci-for-docs-only-pushes.md) and
[0028-PLAN](docs/decisions/0028-PLAN-skip-full-ci-for-docs-only-pushes.md).

### Security

- The module requires Go 1.26.10, not 1.26.9, and is built and tested
  with Go 1.27.3, not 1.27.2. Both older versions carry GO-2026-6809, in
  `crypto/x509`, which `govulncheck` reaches through the manifest check.
  CI's `go126` job tests 1.26.10. A program on Go 1.26.9 moves to
  1.26.10 or later to take this release.
- For a caller that pins `v1.17.2`, the publish workflow builds its
  release tools with Go 1.27.3.

### Changed

- CI skips a push or pull request that changes only Markdown;
  `.github/workflows/docs.yml` checks it instead, with markdownlint, the
  link check and the architecture table check. Every tag still runs CI
  in full.

## v1.17.1 - 2026-10-20

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1170-to-v1171),
[0027-MADR](docs/decisions/0027-MADR-documentation-pass-after-v1-17-0.md) and
[0027-PLAN](docs/decisions/0027-PLAN-documentation-pass-after-v1-17-0.md).

### Fixed

- `install.ps1`'s uninstall reported a program it could not remove, such
  as a running one, as removed, and exited 0. Both installers now report
  it, remove the others, and exit 3, which also means "removed only in
  part". The installers ship with the workflows.
- `(*Updater).Checker` on a nil `*Updater` panicked. It returns a
  `Checker` whose methods return `ErrNotConstructed`, as that error's
  doc says.
- A managed install's session did not serialize its methods, as
  `InstallSession`'s doc says: `Close` could run while `Install` was
  between its calls. It now waits.

### Changed

- CI runs `govulncheck` on the Go 1.26.9 floor too, as `SECURITY.md`
  says, and keeps `signednote`'s fuzz corpus when a fuzz run fails.
- The tests' leak check, `internal/testproc.CheckNoLeak`, compares
  goroutine IDs, not a count, so a goroutine that ends during a test can
  no longer hide a leak ([0025-MADR](docs/decisions/0025-MADR-align-with-go-sdk-design-practices.md), Amendment A6). Test support
  only.
- A documentation pass fixed the audit's findings in the guides, the
  architecture page, `go doc` and the script and workflow headers. Two
  Examples that failed when run are fixed, and `NewSlogReporter`,
  `NewVersionProberWith`, `StandaloneInstaller.CleanupPending` and
  `selfupdatetest.VerifyReleaseSource` gained one.

## v1.17.0 - 2026-10-19

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#17-from-v116-to-v117),
[0026-MADR](docs/decisions/0026-MADR-before-uninstall-installer-hook.md) and
[0026-PLAN](docs/decisions/0026-PLAN-before-uninstall-installer-hook.md),
from [issue #1](https://github.com/maccavelli/go-selfupdate-lib/issues/1).

### Added

- `releasespec.HookBeforeUninstall`, a third installer hook time:
  `before_uninstall` runs the installed copy of a selected product before
  `--uninstall` / `-Uninstall` removes it. A failure removes nothing (exit
  1); the installers' new `--force` / `-Force` removes anyway (exit 3).
  With `--uninstall`, `--dry-run` / `-DryRun` lists the hooks it would
  run.

### Changed

- The build workflow's plan step refuses a spec with a `before_uninstall`
  hook in a module that requires a release below `v1.17.0`, which cannot
  parse it. When a module misses more than one floor, the message names
  the highest.
- The doc comments of the exported calls that take no context say why:
  `systemd.Notify` and `Available`, `service.SameExecutable`,
  `ReportFunc`, `WriteHandOffResult`, `ReadHandOffResult` and
  `WriteHandOffEnv`, and `InstallSession.Close`
  ([0025-PLAN](docs/decisions/0025-PLAN-align-with-go-sdk-design-practices.md),
  deviation D5).

## v1.16.0 - 2026-10-19

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#16-from-v115-to-v116),
[0025-MADR](docs/decisions/0025-MADR-align-with-go-sdk-design-practices.md) and
[0025-PLAN](docs/decisions/0025-PLAN-align-with-go-sdk-design-practices.md).

### Added

- `NewGitHubUpdater` and `GitHubUpdaterOptions`: one call for a standalone
  program on GitHub, with safe defaults and a client bounded by
  transport timeouts, not a whole-request timeout.
- `HTTPError`, a non-2xx response no sentinel describes, and
  `service.CommandError`, a failed `systemctl`, `systemd-run`, `launchctl`
  or exec-reconciler command; both work with `errors.As`, with the
  messages unchanged.
- `service.HandOffHopContext` and `service.LoadHandOffEnvContext`, whose
  context bounds the wait for the hand-off hop.
- `Clock`, `ClockFunc`, `Config.Clock` and `CheckerConfig.Clock`;
  `NewVersionProberWith` and `VersionProbeOptions`; `NewSlogReporter`.
- `selfupdatetest.VerifyReleaseSource` and `SourceCase`, a conformance
  check for a `ReleaseSource` of another host.
- `selfupdate/verify/signednote`, an opt-in check of a signed release
  statement, `SHA256SUMS.note`; the publish workflow's opt-in `sign` job
  and the unreleased signer `internal/cmd/selfupdate-note`.
- Doc comments that state each type's concurrency contract, and an
  "Errors" paragraph on `Run`, `RunWith`, `Start`, `Check`, `CheckCached`
  and the service backends' `Stop`, `Start` and `WaitHealthy`.

### Changed

- The module requires Go 1.26.9, not 1.27.1; it is still built and tested
  with Go 1.27.2, and CI also tests it with 1.26.9.
- `fmt` and `log/slog` print `Credential`, `GitHubOptions` and
  `*GitHubSource` with the secret as `<redacted>`; `encoding/json` still
  carries a `Credential`'s value, so a `CredentialObserver` can save it.
- On Windows, the cleanup receipt's retries take the session's
  `LockTimeout`, not a fixed 5 s, and at session start they end with the
  caller's context.
- `go.mod` retracts `v1.0.0` to `v1.4.1`, which were published as
  `go-core-lib` and never resolve under this path.
- `SHA256SUMS.note` is reserved: a release spec and the publish workflow
  refuse it as an extra asset.

### Fixed

- A data race on the Task Scheduler backend's last `CoInitializeEx`
  result when two tasks were driven at once.

## v1.15.2 - 2026-10-12

### Fixed

- Task Scheduler's `StopGrace` is checked against the stop timeout, and a
  failed stop leaves the task enabled; `selfupdatetest.FakeSource` wraps
  `ErrNoRelease`; `install.ps1` gives hooks no standard input.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1151-to-v1152),
[0024-MADR](docs/decisions/0024-MADR-documentation-pass-after-v1-15-1.md) and
[0021-PLAN](docs/decisions/0021-PLAN-instance-race-and-ci-live-tests.md).

## v1.15.1 - 2026-10-11

### Fixed

- The Task Scheduler backend reads an exited program as gone. No API change.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1150-to-v1151)
and [0022-PLAN](docs/decisions/0022-PLAN-error-chain-and-process-liveness.md).

## v1.15.0 - 2026-10-11

### Added

- `ErrBatchFile`, exported; a disabled task that cannot be restarted is
  refused.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#15-from-v114-to-v115),
[0022-MADR](docs/decisions/0022-MADR-documentation-pass-after-v1-14-0.md) and
[0022-PLAN](docs/decisions/0022-PLAN-documentation-pass-after-v1-14-0.md).

## v1.14.0 - 2026-10-10

### Added

- The Task Scheduler backend; the library's Windows children start
  without a window, and batch files are refused.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#14-from-v113-to-v114)
and [0021-MADR](docs/decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md).

## v1.13.0 - 2026-10-09

### Added

- `ManagedOptions.ReplaceBeforeStop`, replacing a service's binary before
  the stop.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#13-from-v112-to-v113)
and [0020-MADR](docs/decisions/0020-MADR-precheck-gofmt-errors-and-replace-before-stop.md).

## v1.12.1 - 2026-10-08

### Fixed

- The Windows installer. No API change.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1120-to-v1121)
and [0017-PLAN](docs/decisions/0017-PLAN-verify-build-provenance-and-close-0015-open-items.md).

## v1.12.0 - 2026-10-08

### Added

- `selfupdate/verify/ghattest`, an opt-in build-provenance check; an
  interrupted update's backup is kept.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#12-from-v111-to-v112)
and [0017-MADR](docs/decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md).

## v1.11.1 - 2026-10-08

### Fixed

- The last archive differentials are closed; the module builds with a
  `toolchain go1.27.2` line.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1110-to-v1111),
[0017-PLAN](docs/decisions/0017-PLAN-verify-build-provenance-and-close-0015-open-items.md) and
[0018-MADR](docs/decisions/0018-MADR-move-toolchain-to-go-1-27-2.md).

## v1.11.0 - 2026-10-08

### Changed

- `ErrNotConstructed` for a zero value; a missing release is
  `ErrNoRelease`, cached as `no-release`.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#11-from-v110-to-v111)
and [0015-MADR](docs/decisions/0015-MADR-remediate-third-debugging-pass-findings.md).

## v1.10.1 - 2026-10-07

### Fixed

- The third debugging pass's findings. No API change.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v1100-to-v1101)
and [0015-MADR](docs/decisions/0015-MADR-remediate-third-debugging-pass-findings.md).

## v1.10.0 - 2026-10-07

### Added

- The release spec's `installer`: `install.sh` and `install.ps1`, rendered
  by the build workflow.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#10-from-v19-to-v110)
and [0014-MADR](docs/decisions/0014-MADR-shared-installer-templates.md).

## v1.9.0 - 2026-10-06

### Added

- `selfupdate/releasespec` and the build-and-stage workflow.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#9-from-v18-to-v19)
and [0013-MADR](docs/decisions/0013-MADR-build-and-stage-release-workflow.md).

## v1.8.0 - 2026-10-05

### Added

- `Config.Unpacker`, `selfupdate/archive` and `selfupdate/codesign`.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#8-from-v17-to-v18)
and [0012-MADR](docs/decisions/0012-MADR-archive-assets-and-macos-codesign.md).

## v1.7.0 - 2026-10-05

### Added

- `selfupdate/service`, with the systemd, launchd and Windows SCM
  backends and the hand-off.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#7-from-v16-to-v17)
and [0011-MADR](docs/decisions/0011-MADR-reference-service-lifecycles.md).

## v1.6.0 - 2026-10-04

### Changed

- An error after the update is a warning; the JSON result is schema 2; a
  stopped service stays stopped.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#6-from-v15-to-v16),
[0010-MADR](docs/decisions/0010-MADR-remediate-second-debugging-pass-findings.md) and
[0010-PLAN](docs/decisions/0010-PLAN-v1-6-0-owner-contracts.md).

## v1.5.1 - 2026-10-03

### Fixed

- Every failure writes the `--json` result. No API change.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#from-v150-to-v151)
and [0010-PLAN](docs/decisions/0010-PLAN-v1-5-1-contract-preserving-fixes.md).

## v1.5.0 - 2026-10-02

### Changed

- The first release under this module path, renamed from `go-core-lib`.

See [the guide](docs/guides/migrating-from-mcplib-selfupdate.md#2-the-go-import)
and [0009-MADR](docs/decisions/0009-MADR-rename-to-go-selfupdate-lib.md).

## v1.0.0 to v1.4.1

Published as `github.com/maccavelli/go-core-lib`. They never resolve under
this path, and `go.mod` retracts them; see the
[0009-MADR](docs/decisions/0009-MADR-rename-to-go-selfupdate-lib.md) for
the rename.
