# Migrating from `mcplib/selfupdate` to go-selfupdate-lib

For a program that imports `github.com/maccavelli/mcplib/selfupdate`, or that
publishes its releases through `mcplib`'s `publish-selfupdate-release.yml`.
The package and workflow here are `mcplib` `v1.6.0`'s, with the same Go API
and the fixes of a debugging pass, so the move is mechanical. Why they moved
is in [0002-MADR](../decisions/0002-MADR-rehome-selfupdate-from-mcplib.md);
the fixes, and the behaviour they change, are in
[0003-MADR](../decisions/0003-MADR-remediate-debugging-pass-findings.md).

Do the migration under your own repository's records. This guide is the
checklist, not the authorization.

## 1. Go 1.26.12 or later

go-selfupdate-lib requires `go 1.26.12` from `v1.26.4` (`go 1.26.11` from
`v1.26.3`, `go 1.26.10` from
`v1.17.2` to `v1.26.2`, `go 1.26.9` from `v1.16.0` to `v1.17.1`, and
`go 1.27.1` from `v1.5.0` to `v1.15.2`), so
`go get` raises your `go` directive to at least that. Move it
deliberately first, and run your full test suite before changing
anything else. Build and test with Go 1.27.5, a `toolchain go1.27.5`
line, as this module is: it fixes GO-2026-7049, -7051 and -7052, in
`net/http`, which 1.27.4 and 1.26.11 carry
([0047-MADR](../decisions/0047-MADR-move-toolchain-to-go-1-27-5.md)),
as 1.27.4 fixed GO-2026-6859, in `net/http`, which 1.27.3
and 1.26.10 carry
([0045-MADR](../decisions/0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md)),
as 1.27.3 fixed GO-2026-6809, which 1.27.2 and 1.26.9 carry
([From v1.17.1 to v1.17.2](#from-v1171-to-v1172)), and 1.27.2
fixed ten earlier standard-library advisories
([From v1.11.0 to v1.11.1](#from-v1110-to-v1111)). A program
that was on `go-core-lib` (`v1.4.1` and earlier) changes that import path
to this one too: the module was renamed, and the README says how.

## 2. The Go import

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.26.4` is the current release. `v1.5.1` changes no API; its fixes are
in [From v1.5.0 to v1.5.1](#from-v150-to-v151). `v1.6.0` changed a few
behaviours that `v1.5.x` had; they are listed in
[6. From v1.5 to v1.6](#6-from-v15-to-v16).
`v1.7.0`, `v1.8.0`, `v1.9.0` and `v1.10.0` only add to the API: see
[7. From v1.6 to v1.7](#7-from-v16-to-v17),
[8. From v1.7 to v1.8](#8-from-v17-to-v18),
[9. From v1.8 to v1.9](#9-from-v18-to-v19) and
[10. From v1.9 to v1.10](#10-from-v19-to-v110). `v1.10.1` changes no API;
its fixes are in [From v1.10.0 to v1.10.1](#from-v1100-to-v1101).
`v1.11.0` adds to the API and changes a few behaviours: see
[11. From v1.10 to v1.11](#11-from-v110-to-v111). `v1.11.1` changes no
API; its fixes are in [From v1.11.0 to v1.11.1](#from-v1110-to-v1111).
`v1.12.0` only adds to the API: see
[12. From v1.11 to v1.12](#12-from-v111-to-v112). `v1.12.1` changes no
API; its fix is in [From v1.12.0 to v1.12.1](#from-v1120-to-v1121).
`v1.13.0` only adds to the API: see
[13. From v1.12 to v1.13](#13-from-v112-to-v113).
`v1.14.0` adds a package and changes two Windows behaviours: see
[14. From v1.13 to v1.14](#14-from-v113-to-v114).
`v1.15.0` adds two errors, refuses more batch-file spellings, and refuses
a disabled task it cannot start again: see
[15. From v1.14 to v1.15](#15-from-v114-to-v115). `v1.15.1` changes no API;
its fix is in [From v1.15.0 to v1.15.1](#from-v1150-to-v1151). `v1.15.2`
changes no API either; its fixes are in
[From v1.15.1 to v1.15.2](#from-v1151-to-v1152).
`v1.16.0` adds to the API, lowers the Go floor to 1.26.9, and makes
release signing opt-in: see [16. From v1.15 to v1.16](#16-from-v115-to-v116).
`v1.17.0` adds a `before_uninstall` installer hook: see
[17. From v1.16 to v1.17](#17-from-v116-to-v117). `v1.17.1` changes no
API; its fixes are in [From v1.17.0 to v1.17.1](#from-v1170-to-v1171).
`v1.17.2` changes no API either, and raises the Go floor to 1.26.10: see
[From v1.17.1 to v1.17.2](#from-v1171-to-v1172).
`v1.18.0` adds `DefaultHTTPClient` and launchd's `Loaded` and `Status`:
see [18. From v1.17 to v1.18](#18-from-v117-to-v118).
`v1.19.0` adds Task Scheduler registration, comparison and `Status`, and
hands an update off as a one-shot task: see
[19. From v1.18 to v1.19](#19-from-v118-to-v119).
`v1.20.0` leaves the service manager's own variables out of a
handed-off update: see [20. From v1.19 to v1.20](#20-from-v119-to-v120).
`v1.21.0` adds Task Scheduler's `Enable` and `Disable`, and stops
reporting the task's switch as a definition change: see
[21. From v1.20 to v1.21](#21-from-v120-to-v121).
`v1.22.0` adds `service.NewSupervised`, a lifecycle for runit, s6,
OpenRC or any other supervisor: see
[22. From v1.21 to v1.22](#22-from-v121-to-v122).
`v1.22.1` changes no API: a failed stop under that lifecycle wants the
service up again; see [From v1.22.0 to v1.22.1](#from-v1220-to-v1221).
`v1.22.2` changes no API: systemd's and launchd's stops hold their bound
whatever your context does; see
[From v1.22.1 to v1.22.2](#from-v1221-to-v1222).
`v1.22.3` changes no API and no behaviour: only the module's own tests
changed; see [From v1.22.2 to v1.22.3](#from-v1222-to-v1223).
`v1.23.0` adds pinned update plans, `servicetest`, and an install that
resolves every name through the directory it locked: see
[23. From v1.22 to v1.23](#23-from-v122-to-v123).
`v1.23.1` changes no API and no behaviour: it requires newer
`golang.org/x/sys`, `x/term` and `x/mod`; see
[From v1.23.0 to v1.23.1](#from-v1230-to-v1231).
`v1.24.0` stops `fmt` and `log/slog` printing an environment's values
for four option types: see
[24. From v1.23 to v1.24](#24-from-v123-to-v124).
`v1.25.0` refuses, on Linux too, an update of a program started
through a symlink to its binary: see
[25. From v1.24 to v1.25](#25-from-v124-to-v125).
`v1.26.0` types the symlink refusal, and takes Go identifiers out of
the messages a program's user meets at run time: see
[26. From v1.25 to v1.26](#26-from-v125-to-v126).
`v1.26.1` changes no API: an error names the package once; see
[From v1.26.0 to v1.26.1](#from-v1260-to-v1261).
`v1.26.2` changes no API: a managed install's failure names its phrase
once; see [From v1.26.1 to v1.26.2](#from-v1261-to-v1262).
`v1.26.3` changes no API either, and raises the Go floor to 1.26.11 and
the toolchain to 1.27.4: see [From v1.26.2 to v1.26.3](#from-v1262-to-v1263).
`v1.26.4` changes no API either, and raises the Go floor to 1.26.12 and
the toolchain to 1.27.5: see [From v1.26.3 to v1.26.4](#from-v1263-to-v1264).

Replace every `github.com/maccavelli/mcplib/selfupdate` import with
`github.com/maccavelli/go-selfupdate-lib/selfupdate`. No identifier or signature
changes, and the package name is still `selfupdate`, so no call site
changes. Then:

```bash
go mod tidy
```

If `selfupdate` was your last `mcplib` import, `mcplib` and everything it
brought in (the MCP go-sdk among them) leave your `go.mod`.

### Behaviour you may notice

Each of these is a fix. None needs a code change unless your program relied
on the old behaviour.

- **Updating a running program on Windows works reliably.** A replacement
  that Windows refused with "Access is denied" while the old image was
  running is now retried.
- **`--version` is pinned.** If the release source returns a different tag
  than the one requested, `Run` fails with `ErrIntegrity` instead of
  installing it.
- **End of input at the `[y/N]` prompt is "no".** It used to be an `io.EOF`
  error and exit 1; now it is a decline, `Declined` with a nil error, exit
  0.
- **An installer that commits nothing is an error.** A custom `Installer`
  returning `Applied: false` with no error used to count as success.
- **`New` rejects nil and typed-nil collaborators,** including a nil element
  in `Verifiers`, which used to panic mid-update.
- **Unrelated release assets no longer matter.** Only the selected binary
  and `SHA256SUMS` are checked, so an extra asset that is large,
  still uploading, or zero-sized no longer blocks updates.
- **Redirects must stay on HTTPS,** except a plain-http hop to a loopback
  host from an API on loopback.
- **Events arrive in order:** `verified` before `transforming`, and
  `complete` only after the session (and its lock) is released. A local
  build's check mode says that apply needs `--force`.
- **Every error names the product** (`selfupdate: <product>: …`), and
  `errors.Is` still matches the sentinels.
- **`PendingBackup` is a path.** On Windows it was always the backup's full
  path; the documentation said "basename" and now says "path".

## 3. The release workflow

In the job that publishes your release, change the `uses:` line and delete
`bridge-release`:

```diff
-    uses: maccavelli/mcplib/.github/workflows/publish-selfupdate-release.yml@<mcplib SHA> # mcplib v1.x.y
+    uses: maccavelli/go-selfupdate-lib/.github/workflows/publish-selfupdate-release.yml@70358cb2fdef26c66c2e7fb1d16d0829f44c409b # v1.26.4
     with:
       artifact-name: …
       products-json: …
       platforms-json: …
       extra-assets-json: …
-      bridge-release: false
```

- **Pin the full commit SHA of a release tag, never the tag name.** The
  workflow is unchanged from `v1.3.0` to `v1.5.0`. `v1.5.1` refuses an
  empty binary, keeps a backport from becoming the latest release, and
  accepts only ASCII digits in a tag. `v1.6.0`, `v1.7.0` and `v1.8.0`
  change nothing in it. `v1.9.0` adds an optional `format` on the
  platform objects, for releases of archives, and changes nothing a
  current call passes. `v1.10.0` reads each tar.gz and gz asset to its
  end before publishing, and changes nothing a call passes either.
  `v1.10.1` runs one publish at a time per repository and names the
  immutable releases setting on a timeout. `v1.11.0` to `v1.15.2` change
  nothing in it, though from `v1.11.1` its release tools build with Go
  1.27.2, `go.mod`'s `toolchain` line, from `v1.17.2` with 1.27.3, from `v1.26.3` with 1.27.4, and from `v1.26.4` with 1.27.5. `v1.16.0` adds the optional `sign`
  and `note-verifier-key` inputs and the `SELFUPDATE_NOTE_KEY` secret
  ([16](#16-from-v115-to-v116)), and changes nothing a current call
  passes. `v1.17.0` changes nothing in it, `v1.17.1` only its
  comments, and `v1.17.2` to `v1.26.4` nothing; the example pins
  `v1.26.4`.
  Its check of a release of archives runs the pinned commit's own unpacker,
  though, which `v1.11.0` and `v1.11.1` tighten
  ([11](#11-from-v110-to-v111), [its `v1.11.1` part](#from-v1110-to-v1111)):
  an archive that passed under a `v1.10.1` pin can be refused under a
  later one.
  Tags are annotated, so the tag ref names a tag object, not the commit
  `uses:` needs. Resolve the commit with the peeled ref:
  `git ls-remote https://github.com/maccavelli/go-selfupdate-lib 'refs/tags/v1.26.4^{}'`.
- **`bridge-release` must go,** even when it is `false`. The workflow no
  longer declares it, and GitHub rejects an input the called workflow does
  not define. It only ever permitted `magic-cli-remote` `v0.16.0`, which is
  already published.
- `artifact-name`, `products-json`, `platforms-json` and
  `extra-assets-json` mean what they did. The job still needs
  `contents: write`, `id-token: write` and `attestations: write`. Two
  checks are stricter:
  - every extra asset name must match `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`.
    `install.sh`, `install.ps1` and `<product>-vX.Y.Z-arm64.apk` do; a name
    with a space, a glob character or a leading `-` does not;
  - `SHA256SUMS` must parse exactly as the client parses it: `\n` or
    `\r\n` line endings, and each line under 4096 bytes. `sha256sum`
    output always does.
- The staging artifact must hold regular files only; a symlink is refused.
- **`prerelease-channels-json` is new and optional.** Its default, `[]`,
  publishes strict `vX.Y.Z` tags only, as before. To publish prereleases,
  see [Offer a beta channel](extending-selfupdate.md#offer-a-beta-channel).

## 4. Check

- `go build ./...`, `go vet ./...` and your full `go test ./...` pass.
- `grep -rn 'mcplib/selfupdate' --include='*.go' .` finds nothing.
- `grep -rn 'maccavelli/mcplib/.github/workflows' .github` finds nothing.
- Your release job's `with:` block has no `bridge-release`.
- The first tag you push after the change produces a complete, immutable
  release. A tag-only job cannot be tested before a tag, so plan that tag
  as the check.

## 5. Adopt the canonical update command

Two packages, added in `v1.4.0` (when the module was `go-core-lib`), replace
each program's own update command
([0004-PLAN-v1-4-0-command-surface.md](../decisions/0004-PLAN-v1-4-0-command-surface.md)):

- `buildinfo` owns the build stamps, and decides release or local from them
  alone;
- `selfupdate/cli` is the command: the flags, the stream rule, the exit
  codes, signals and the timeout, in one call to `cli.Command`.

The steps below are prepare-commit-msg's, proven on a scratch copy of it at
`cfada6e`. Its `update --check` then printed this repository's
`selfupdate/cli/testdata/migration` files byte for byte, with exit codes 0,
10 and 1.

**`go.mod`.** Require go-selfupdate-lib `v1.26.4`, with `go 1.26.12`. The steps
were proven at `v1.5.0`; every later release only adds to the API, so
they still build. §6 to §19 list the behaviour later releases changed;
among them, the `--json` result is now `schema_version` 4 (§13). `mcplib` stays
only if something else still imports it; in prepare-commit-msg,
`llmprovider` and `wizard` do.

**`update.go`.** The stamp variables, the flag parsing, the contradiction
checks and `runUpdate` all go. What is left builds the updater:

```go
package main

import (
    "github.com/maccavelli/go-selfupdate-lib/buildinfo"
    "github.com/maccavelli/go-selfupdate-lib/selfupdate"
    "github.com/maccavelli/go-selfupdate-lib/selfupdate/cli"
)

const (
    archAMD64 = "amd64"
    archARM64 = "arm64"
)

// newUpdateUpdater builds the updater; tests replace it.
var newUpdateUpdater = defaultNewUpdateUpdater

// updateOptions are the update command's streams; tests replace them.
var updateOptions = cli.StdioOptions

func defaultNewUpdateUpdater() (*selfupdate.Updater, error) {
    src, err := selfupdate.NewGitHubSource(selfupdate.GitHubOptions{
        Repository: selfupdate.Repository{Owner: "maccavelli", Name: "prepare-commit-msg"},
        // Transport timeouts and no Client.Timeout: cli.Run's context
        // bounds the whole run, a large download included.
        Client:     selfupdate.DefaultHTTPClient(),
        UserAgent:  selfupdate.UserAgent(AppTitle, buildinfo.Identity().Current()),
        Limits:     selfupdate.DefaultLimits(),
    })
    if err != nil {
        return nil, err
    }
    selector, err := selfupdate.NewExactAssetSelector([]selfupdate.Platform{
        {OS: "linux", Arch: archAMD64},
        {OS: "linux", Arch: archARM64},
        {OS: "darwin", Arch: archAMD64},
        {OS: "darwin", Arch: archARM64},
        {OS: "windows", Arch: archAMD64},
        {OS: "windows", Arch: archARM64},
    })
    if err != nil {
        return nil, err
    }
    installer, err := selfupdate.NewStandaloneInstaller(selfupdate.InstallOptions{})
    if err != nil {
        return nil, err
    }
    // cli.Run supplies the reporter and the confirmer, on the right streams.
    return selfupdate.New(selfupdate.Config{
        Source:    src,
        Versions:  selfupdate.NewStrictVersionPolicy(),
        Assets:    selector,
        Installer: installer,
        Reporter:  selfupdate.DiscardReporter(),
        Confirmer: selfupdate.NonInteractiveConfirmer(),
        Limits:    selfupdate.DefaultLimits(),
    })
}
```

**`main.go`** and the **`Makefile`**:

```diff
diff --git a/Makefile b/Makefile
--- a/Makefile
+++ b/Makefile
@@ -22,3 +22,3 @@ build: ## Compiles the Go application for the local OS/Arch
     @mkdir -p $(DIST_DIR)
-    @CGO_ENABLED=0 go build -trimpath -tags netgo -ldflags "-extldflags '-static' -s -w -X main.Version=$(VERSION)" -o $(DIST_DIR)/$(BINARY_NAME)-$(shell go env GOOS)-$(shell go env GOARCH)$(if $(filter windows,$(shell go env GOOS)),.exe,) .
+    @CGO_ENABLED=0 go build -trimpath -tags netgo -ldflags "-extldflags '-static' -s -w -X github.com/maccavelli/go-selfupdate-lib/buildinfo.version=$(VERSION)" -o $(DIST_DIR)/$(BINARY_NAME)-$(shell go env GOOS)-$(shell go env GOARCH)$(if $(filter windows,$(shell go env GOOS)),.exe,) .
 
@@ -28,3 +28,3 @@ linux: linux-amd64 ## Alias for linux-amd64
 
-RELEASE_LDFLAGS := -s -w -X main.Version=$(VERSION) -X main.RawVersion=$(VERSION) -X main.RawBuildKind=release
+RELEASE_LDFLAGS := -s -w -X github.com/maccavelli/go-selfupdate-lib/buildinfo.version=$(VERSION) -X github.com/maccavelli/go-selfupdate-lib/buildinfo.kind=release
 
diff --git a/main.go b/main.go
--- a/main.go
+++ b/main.go
@@ -9,6 +9,4 @@ import (
     "os"
-    "os/signal"
     "slices"
     "strings"
-    "syscall"
     "time"
@@ -21,4 +19,5 @@ import (
 
+    "github.com/maccavelli/go-selfupdate-lib/buildinfo"
+    "github.com/maccavelli/go-selfupdate-lib/selfupdate/cli"
     "github.com/maccavelli/mcplib/llmprovider"
-    "github.com/maccavelli/mcplib/selfupdate"
 )
@@ -30,5 +29,2 @@ var osGetenv = os.Getenv
 
-// Version is overwritten by build flags during the compilation process.
-var Version = localVersionIdentity
-
 const (
@@ -89,3 +85,3 @@ func main() {
     case "version", "--version", "-V":
-        fmt.Printf("%s version %s (%s)\n", AppTitle, strings.TrimPrefix(displayVersion(), "v"), RawBuildKind)
+        fmt.Printf("%s version %s\n", AppTitle, buildinfo.Identity())
         return
@@ -101,11 +97,3 @@ func main() {
     case "update":
-        ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
-        defer stop()
-        ctx, cancel := context.WithTimeout(ctx, updateTimeout)
-        defer cancel()
-        res, err := runUpdate(ctx, args[1:])
-        if err != nil && !errors.Is(err, selfupdate.ErrUpdateAvailable) {
-            fmt.Fprintf(os.Stderr, "Update failed: %v\n", err)
-        }
-        osExit(selfupdate.ExitCode(res, err))
+        osExit(cli.Command(context.Background(), args[1:], AppTitle, buildinfo.Identity(), newUpdateUpdater, updateOptions()))
         return
@@ -117,9 +105,2 @@ func main() {
 
-func displayVersion() string {
-    if RawVersion != "" && RawVersion != localVersionIdentity {
-        return RawVersion
-    }
-    return Version
-}
-
 func runConfigure(args []string) error {
```

The `Makefile` writes out the two `-X` names that `buildinfo.VersionVar` and
`buildinfo.KindVar` hold, because make cannot read a Go constant. A test
that runs `make -n build-all` and counts both names keeps them right.

### What a user of the program will notice

- **Progress, prompts and the outcome go to stderr.** Stdout is empty
  unless `--json` is given ([0004-MADR](../decisions/0004-MADR-evolve-selfupdate-api-and-tui-support.md), owner decision 1). A script that read
  the old progress from stdout must read stderr.
- **The outcome is one line,** such as `prepare-commit-msg: update available:
  v1.2.0 -> v1.3.0`.
- **A failure is one line,** `update failed: <message>`. The old
  `Update failed:` is gone.
- **New flags:** `--dry-run`, `--json` and `--channel`.
- **Usage errors exit 1,** and print the flag list. `-h` and `--help` print
  help and exit 0.
- **`version`** prints `buildinfo.Identity()`, such as
  `v1.3.0 (release) 0123456789ab`. The revision is there when the build
  recorded one.

### With cobra

`cli.Command` uses the standard `flag` package. A cobra program binds the
same flags on its own command and calls `cli.Run` and `cli.Exit`, which fixes
[0004-MADR](../decisions/0004-MADR-evolve-selfupdate-api-and-tui-support.md)'s C3 (a spurious usage dump on exit 10) and C4 (ctrl+c not
cancelling):

```go
var flags cli.Flags
cmd := &cobra.Command{
    Use:  "update",
    Args: cobra.NoArgs,
    RunE: func(cmd *cobra.Command, _ []string) error {
        cmd.SilenceErrors, cmd.SilenceUsage = true, true
        req, err := flags.Request(product, buildinfo.Identity())
        o := cli.StdioOptions()
        o.JSON = flags.JSON
        if err != nil {
            os.Exit(cli.Exit(o.Stderr, selfupdate.Result{}, err))
        }
        u, err := newUpdater()
        if err != nil {
            os.Exit(cli.Exit(o.Stderr, selfupdate.Result{}, err))
        }
        ctx := cmd.Context()
        if ctx == nil { // not run with ExecuteContext
            ctx = context.Background()
        }
        res, err := cli.Run(ctx, u, req, o)
        if code := cli.Exit(o.Stderr, res, err); code != 0 {
            os.Exit(code)
        }
        return nil
    },
}
flags.Bind(cmd.Flags()) // pflag's flag set has BoolVarP, so -y works
```

Unlike `cli.Command`, this recipe writes no `--json` result object when the
request is refused or the updater cannot be built. The exit code and the
stderr line are the same. cobra checks `Args` before `RunE` runs, so a
positional argument still prints cobra's usage.

An MCP server that sends `os.Stdout` to stderr to protect JSON-RPC passes
the real stdout in `o.Stdout` when `--json` is given.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `<prog> update --check > /dev/null` still shows the outcome, on stderr.
- `<prog> update --check --json 2> /dev/null` prints only JSON lines, the
  last with `"kind":"result"`.
- `make -n build-all` names `buildinfo.version` and `buildinfo.kind`, once
  for each platform.

## 6. From v1.5 to v1.6

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

This takes the current release; what each later release adds is in §7
to §19, from [7. From v1.6 to v1.7](#7-from-v16-to-v17) on. Every
exported change is an addition, so a program that built on `v1.5.x` builds unchanged. These are
the behaviours that change, and what to do about each. Why, and how, is in
[0010-MADR](../decisions/0010-MADR-remediate-second-debugging-pass-findings.md)
§3 and its amendments A2 to A5.

### From v1.5.0 to v1.5.1

`v1.5.1` changes no API ([0010-MADR](../decisions/0010-MADR-remediate-second-debugging-pass-findings.md) §2). What a program
sees:

- **Every failure writes the `--json` result object,** once the flags are
  parsed (C4).
- **A rollback stops the service first,** once `Start` had succeeded
  (B4).
- **Credentials are resolved again on each run,** and each `Start`: a
  refused or missing credential is not kept (A2).
- **A plain-http redirect** is followed only to a loopback host, from an
  API on loopback (A10); a verifier's failure wraps `ErrIntegrity` (A8).

### An error after the update is a warning

Once a run has reported `complete`, a later error no longer fails it. Such an
error is a failed unlock, a failed report of `complete`, or an installer that
committed and still returned an error. Each is an `EventWarning` after
`complete`, and an entry in `Result.Warnings`, and `Run` returns no error.
The exit code is 0, where it was 1 with the binary already replaced.

- `Result.Warnings` is of type `Warnings`: `List()` returns the entries.
  `NewWarnings` builds one, for a test.
- `cli` prints `warning: <text>` on stderr for each one, in either mode.
- A reporter that switches on the event kind sees `warning` after
  `complete`. Treat it as advisory, as `rolled-back` is.

### The JSON result is schema 2

`Result.Document`, and so the `--json` result object, has `schema_version`
2. It adds `service_started`, and `warnings`, an array that is omitted when
there are none. A program that reads the document checks `schema_version`;
later releases raise it, to 4 at the current one (§11, §13).

A dry run's `complete` event has the `detail` `dry-run`. It was the sentence
"dry run: verified, nothing installed".

### An apply for another platform is refused

`Request.Platform` set to anything but the running platform is refused with
`ErrUnsupportedPlatform`, before any network call, unless the request is a
check or a dry run. Leave `Platform` zero to update the running program.
To ask about another platform, use `CheckOnly` or `DryRun`.

### A stopped service stays stopped

`ManagedInstaller` used to start a service after the update even when it had
been stopped. Now it starts one only when it was running, or when your
`Lifecycle` also implements `EnabledLifecycle` and `Enabled` reports it
configured to start. To keep starting a stopped service that is enabled,
implement `Enabled`: systemd `is-enabled`, launchd `RunAtLoad` or
`KeepAlive`, a Windows automatic start type. `InstallResult.ServiceStarted`,
`Result.ServiceStarted` and `service_started` say what happened.

### A setuid or setgid binary needs the policy

A target with the setuid or setgid bit is refused, where it used to be
replaced and lose the bit. Set `TargetPolicy.AllowSpecialModeBits` if the
program is installed that way: the new binary keeps the bits. The sticky
bit is always kept. On Unix the new binary also gets the old one's owner
and group, when the updater may give them.

### Smaller changes

- `CheckCached` also caches `ErrLatestOlder`, `ErrUnsupportedPlatform` and
  `ErrMutableRelease`, for `maxAge`, as `CheckRecord.Outcome`. A cached one
  returns an error that matches its sentinel. A check file written before
  `v1.6.0` loads as a miss: the first check after the upgrade asks the
  network once.
- `Begin` and `CleanupPending` remove what a crashed update left beside the
  target: staging files and backups that nothing else owns under the lock.
- A zero `ConfirmNeeded` or `CredentialNeeded`, such as one a UI test
  builds, can be answered: the call returns at once.
- `selfupdatetest.GitHubServer.RequireCredential(header, value)` requires a
  custom-header credential, and `RecordedRequest.CredentialHeaders` names
  the credential headers each request carried.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- A test or a script that reads the `--json` result accepts
  `schema_version` 2, and the later versions the current release writes
  (4).
- A managed service that is stopped but enabled is started after an update
  only if your `Lifecycle` implements `Enabled`.

## 7. From v1.6 to v1.7

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.7.0` only adds: `make apicheck` reports it compatible with `v1.6.0`, it
requires the same three modules, and the release workflow is unchanged. A
program that does not use the new packages behaves as it did. Why, and how,
is in
[0011-MADR](../decisions/0011-MADR-reference-service-lifecycles.md).

### What is new

- **`selfupdate/service`:** what the backends share: `PollHealthy`,
  `NewExecReconciler` for a program that owns its service definition, the
  typed errors, and the handoff (`HandOffFunc`, `ReportFunc`,
  `ReadHandOffResult`, `LoadHandOffEnv`).
- **`selfupdate/service/systemd`, `launchd` and `scm`:** a
  `selfupdate.Lifecycle`, `EnabledLifecycle`, `Reconciler` and
  `service.Detacher` each, for a systemd unit, a launchd job and a Windows
  service, and `systemd.Notify` with its helpers. Each recognises its binary
  by file identity too, so a definition that names it through a symlinked
  directory or by a Windows 8.3 short name is not a mismatch.
- **`cli.Options.HandOff`:** an update started from inside the service, such
  as by an agent the service spawned, runs detached from it. The command
  prints `update handed off: …` and exits 0; under `--json` the result
  object gains `handed_off`.

### Adopting it

- If your program hand-wrote a `Lifecycle` for one of these managers,
  replace it with the backend's `New`, and pass the result to
  `NewManagedInstaller` as both the `Lifecycle` and the `Reconciler`.
- To update from inside the service, call `service.ReportFunc()` first in
  `main`, and set `Options.HandOff` from `service.HandOffFunc` and that
  function. See
  [Run as a service](extending-selfupdate.md#run-as-a-service).

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 8. From v1.7 to v1.8

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.8.0` only adds. `make apicheck` reports it compatible with `v1.7.0`, it
requires the same three modules, and the release workflow is unchanged. A
program that does not use the new pieces behaves as it did: nothing new
runs unless you configure it. Why, and how, is in
[0012-MADR](../decisions/0012-MADR-archive-assets-and-macos-codesign.md).

### What is new

- **In `selfupdate`:**
  - an extract stage, `Config.Unpacker`, for a selection the selector marks
    `Packed`. It runs after the `Verifiers` and before the transform, and
    reports the new event `unpacking`;
  - `CheckImage`, the image check `NewImageVerifier` makes, on any reader;
  - `ChainTransformers`, to run several transforms in order.
- **`selfupdate/archive`:** `NewSelector` and `NewUnpacker`, to update
  from a release whose asset is a `.tar.gz`, `.zip` or `.gz` holding the
  program, in this module's naming or GoReleaser's.
- **`selfupdate/codesign`,** for a publisher who signs macOS binaries:
  - `NewSigner` re-signs the staged binary with your identity under a fixed
    identifier;
  - `NewChecker` refuses a binary whose signature is missing, invalid, or
    does not meet your requirement.

  It is opt-in, and nothing runs it by default.

### Adopting it

- **To ship archives,** set `Config.Assets` to `archive.NewSelector` and
  `Config.Unpacker` to `archive.NewUnpacker`. See
  [Ship an archive](extending-selfupdate.md#ship-an-archive). Since
  `v1.9.0` this repository's workflows build and publish archives too,
  from a spec whose platforms set `format`: see
  [the building guide, §7](building-releases.md#7-archives).
- **If you re-sign on update** with your own `Transformer`, as
  magic-cli-remote's `codesignTransformer` does, replace it with
  `codesign.NewSigner`, with an `Identifier`. That fixes two defects: the
  identifier taken from the staging file's name, and a `codesign` found on
  `PATH`. See [Sign on macOS](extending-selfupdate.md#sign-on-macos).
- **A JSON or event consumer** that switches on event kinds sees
  `unpacking` only from a run with an `Unpacker`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 9. From v1.8 to v1.9

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.9.0` only adds. `make apicheck` reports it compatible with `v1.8.0`,
and it requires the same three modules. A program and a release workflow
that use none of the new pieces behave as they did. Why, and how, is in
[0013-MADR](../decisions/0013-MADR-build-and-stage-release-workflow.md).

### What is new

- **`selfupdate/releasespec`:** a release spec, `selfupdate-release.json`,
  that your program embeds and the build workflow reads: products,
  platforms, packaging, extras and prerelease channels, in one file. It
  gives your updater its asset selector and unpacker, and refuses a
  product name the spec does not list.
- **`build-selfupdate-release.yml`,** a new reusable workflow: it builds
  every product for every platform with a fixed recipe, checks each binary,
  runs your identity command on each platform's runner, packs archives,
  writes `SHA256SUMS` and stages the release. Off a tag it rehearses.
- **`publish-selfupdate-release.yml` publishes archives:** a `format` on
  every `platforms-json` object, which the build workflow writes for you,
  makes the release one of archives, checked with the client's own
  unpacker before anything is published. Without a `format`, nothing
  changes.

### Adopting it

- **Nothing is required.** Your current pin of the publish workflow keeps
  working, and so does moving the pin to `v1.9.0` with the same inputs.
- **To build with the new workflow,** follow
  [Building releases](building-releases.md): write the spec, embed it,
  configure the updater from it, and replace your build, checksum and
  staging jobs with the build workflow. If you stamp your own variables,
  move to `buildinfo` first.
- **To ship archives,** set `"packaging": "archive"` in the spec.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.
- A pull request runs the build workflow as a rehearsal, and it passes.

## 10. From v1.9 to v1.10

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.10.0` only adds. `make apicheck` reports it compatible with `v1.9.0`,
and it requires the same three modules. A spec without `installer`
stages exactly what `v1.9.0` staged. Why, and how, is in
[0014-MADR](../decisions/0014-MADR-shared-installer-templates.md).

### What is new

- **The spec's `installer` field:** present, even empty, it makes the
  build workflow render `install.sh` and `install.ps1` into every release
  from this repository's templates, with the program's products,
  platforms, formats, channels, repository and tag. Each installer
  installs its own release, checks every file against `SHA256SUMS`, checks
  the identity, keeps the previous binary, and can run hooks of your
  products before and after the install. `releasespec` gains the
  `Spec.Installer` field, the `Installer` and `Hook` types,
  `InstallerScripts`, `InstallerName` and `InstallerEnvPrefix`, and the
  constants `InstallerScript`, `InstallerPowerShell`, `HookBeforeInstall`
  and `HookAfterInstall`.
- **With `installer` present,** `install.sh` and `install.ps1` are
  reserved extra names, and hook arguments and `identity_args` keep to
  `[A-Za-z0-9._:=/,+@%-]`, because the installers embed them.
- **The publish workflow's archive check** also reads each tar.gz and gz
  asset to its end, and refuses one that is cut, has a wrong checksum or
  has data after it, as `gzip` and `tar` would. The build workflow never
  writes one; an archive you stage yourself must be whole.

### Adopting it

- **Nothing is required.** A spec without `installer`, and your
  hand-written installers, keep working.
- **To use the generated installers,** follow
  [step 12 of the building guide](building-releases.md#12-installers):
  add `installer`, with `name` and `env_prefix` set to what your scripts
  used; delete your scripts and their extras; move any product-specific
  step into a subcommand and a hook. The one-liners' URLs stay the same.
- **Move both to `v1.10.0` together:** your program's module, so that
  `releasespec.Parse` reads the spec it embeds, and the build workflow's
  pin, so that it renders the installers. `v1.9.0` refuses a spec with
  `installer` as an unknown field, in your program and in the workflow.
  Until `v1.11.0`, the build workflow does not check this; since then its
  plan step refuses a module whose requirement is too old for the spec.

### From v1.10.0 to v1.10.1

Only if you stop at `v1.10.1`; the section's `go get` above already takes the
current release, and this command would move you back:

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.10.1
```

`v1.10.1` fixes the third debugging pass's findings and changes no API:
`make apicheck` reports it compatible with `v1.10.0`. What changed, and
why, is in
[0015-MADR](../decisions/0015-MADR-remediate-third-debugging-pass-findings.md).

**Behaviour changes:**

- **A backup the run could not restore** is kept as
  `.<base>.selfupdate-kept-<n>`, and no later session's sweep removes it;
  restore or remove it yourself, as `Result.PendingBackup` says. A dry
  run sweeps nothing.
- **A second `Commit` or `Rollback`** of one replacement is refused.
- **A target replaced during the update,** by a package manager or with a
  symlink, fails the install with `ErrConcurrentUpdate` instead of being
  overwritten.
- **A release without the platform's asset** fails as
  `unsupported-platform`, and `CheckCached` caches the answer.
- **A stop that fails after the service stopped,** such as a wait that
  timed out, starts the service again. The stop waits by the service
  manager's own kill bound, whatever your context does.
- **The archive unpacker** also refuses names outside printable ASCII or
  with an element ending in a dot or a space, a zip local header that
  disagrees with its central record, an Info-ZIP Unicode Path field, a
  directory that is not named as one or that holds data, and encrypted
  zip entries. `releasespec.Parse` refuses, under archive packaging, an
  archive name over 128 characters and a tar.gz program name over 100.
- **A codesign `Requirement`** is checked in its own `codesign --verify`
  run, after the identifier's.
- **The generated installers:** a product named twice installs once; an
  empty `--product` is refused; hooks and identity commands run with no
  standard input (`install.sh`'s; `install.ps1`'s since `v1.15.2`); a
  relative install folder is made absolute; checksums
  verify in a folder whose name holds `\`; a `--version` holding a newline
  is refused; a failed identity check restores only what this run moved
  aside; and a directory where a program goes is refused.
- **The publish workflow** runs one publish at a time per repository
  (group `go-selfupdate-lib-publish-<owner>/<repo>`), names the immutable
  releases setting when it times out, and accepts a repository whose
  current latest release is not `vX.Y.Z`.

**Check,** if you stopped at `v1.10.1`: `go list -m
github.com/maccavelli/go-selfupdate-lib` gives `v1.10.1`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.
- A pull request's rehearsal stages `install.sh` and `install.ps1`, and a
  dry run of the released one-liner (`… | sh -s -- --dry-run`) names the
  assets you expect.

## 11. From v1.10 to v1.11

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.11.0` settles the contracts the third debugging pass left open.
`make apicheck` reports it compatible with `v1.10.1`: every exported change
is an addition. Some behaviours change, and a program that relies on them
may need a change. Why, and how, is in
[0015-MADR](../decisions/0015-MADR-remediate-third-debugging-pass-findings.md).

### What changes

- **Zero values:** an `Updater` or a `Checker` that its constructor did
  not make, such as a zero value or a nil pointer, returns
  `ErrNotConstructed` instead of panicking; a zero `Stream`'s `Cancel`
  does nothing.
- **No such release:** a 404 for the latest release, or for a tag, is
  `ErrNoRelease`. `CheckCached` caches it as `CheckNoRelease`
  (`no-release`) for `maxAge`, so a repository with no stable release yet
  is asked once per interval, not on every start.
- **The JSON result is schema 3:** `rolled_back` says the previous binary
  was restored after the new one was installed, and `probes_skipped` that
  a dry run for another platform did not run the probes. `Result` has
  `RolledBack` and `ProbesSkipped`. A reader that checks `schema_version`
  must accept 3, and 4 from `v1.13.0` (§13).
- **Handoffs:** an update from inside a service without `--yes` is refused
  with `ErrConfirmationRequired` (exit 1), since the detached run cannot
  ask; and a run with nothing to install is not handed off.
- **Reconcile warnings:** `ReconcileResult.Warnings` reaches
  `Result.Warnings` and a `warning` event after `complete`, on an update
  that applied. `ExecReconciler` fills it from the receipt, and warns
  when a definition was rewritten without the service manager being
  reloaded.
- **Poll options:** the service backends' `New` refuses `Options.Poll`
  whose settle window is not shorter than its timeout, launchd's settle
  at least 10 s (`PollOptions.Validate`).
- **Dependents:** with `StopDependents`, the SCM backend starts the
  dependents it stopped again after the service.
- **Special mode bits:** a previous binary kept beside the target, by
  `KeepPrevious` or after a failed restore, loses setuid and setgid.
- **Back-off:** a rate limit with requests left waits its `Retry-After`,
  not the primary window's reset.
- **The spec:** `null` for any value is refused: leave the field out.
- **Archives:** a tar.gz from `git archive` unpacks: its PAX global header
  is skipped, unless it sets an entry's path, link, size or sparse map.
- **The build workflow:** its plan step checks that the module at
  `module-dir` requires a release of this library that reads every field
  the spec uses, such as `installer` (`v1.10.0`).

### Adopting it

- **A zero `Updater` or `Checker`** that used to panic now returns an
  error: build them with `New` and `NewChecker`.
- **Read `schema_version` 3,** and the two new keys, if you parse the
  result object; the current release writes 4 (§13).
- **Pass `--yes`** to an update an agent runs inside a service; it already
  had to, since the detached run never asked.
- **Check `Options.Poll`:** a short `Timeout` needs a shorter `Settle`, or
  a negative one for no window.
- **Restore setuid or setgid yourself** when you put a kept `.previous`
  back.
- **A spec with `null`** fails to parse: remove the key.
- **Move both to `v1.11.0` together:** your program's module and the
  workflows' pins. The build workflow now refuses a module whose
  requirement is too old for the spec.

### From v1.11.0 to v1.11.1

Only if you stop at `v1.11.1`; the section's `go get` above already takes the
current release, and this command would move you back:

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.11.1
```

`v1.11.1` closes the last two archive differentials and changes no API:
`make apicheck` reports it compatible with `v1.11.0`. What changed, and
why, is in
[0017-MADR](../decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md).

**Behaviour changes:**

- **A zip whose records do not account for every byte** is refused:
  bytes before its first entry, between entries or after its end record;
  slack in its central directory; a zip64 end record that disagrees with
  the end record; and a data descriptor that reads two ways, or not as
  its central record says. A streaming reader, such as macOS's `ditto`,
  would extract an entry no central record names. Archives this module's
  build workflow packs, and those Go, Python and Info-ZIP write, pass.
- **A name Windows reserves is refused on every host,** not only on
  Windows: an element holding one of `< > : " | ? *`, or naming a device
  (`CON`, `PRN`, `AUX`, `NUL`, `CONIN$`, `CONOUT$`, `COM0`–`COM9`,
  `LPT0`–`LPT9`, before its first dot, in any case). `UnpackOptions.Member`
  follows the same rules, so `NewUnpacker` refuses one no entry could
  have. A product named after a device, such as `aux`, cannot be packed
  as an archive.
- **Go 1.27.2:** `go.mod` gains `toolchain go1.27.2`, and keeps `go 1.27.1`
  as your floor. CI and the publish workflow's release tools build with
  1.27.2, which fixes ten advisories in 1.27.1's standard library. Build
  your program with 1.27.2 too: your `go.mod`'s `toolchain` line, or your
  hosts' Go
  ([0018-MADR](../decisions/0018-MADR-move-toolchain-to-go-1-27-2.md)).

**Check,** if you stopped at `v1.11.1`: `go list -m
github.com/maccavelli/go-selfupdate-lib` gives `v1.11.1`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.
- A pull request's rehearsal passes the plan step's module check.

## 12. From v1.11 to v1.12

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.12.0` adds a build-provenance check, and keeps the previous binary of
an update that was interrupted. `make apicheck` reports it compatible with
`v1.11.1`: every exported change is an addition. Why, and how, is in
[0017-MADR](../decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md).

### What is new

- **`selfupdate/verify/ghattest`:** an opt-in check that a release was
  built by your release workflow. `NewManifestVerifier` runs `gh attestation
  verify` on the release's `SHA256SUMS`, before any binary is downloaded:
  the attestation must name your repository and the release's tag, and be
  signed by this module's publish workflow on a GitHub-hosted runner.
  `NewVerifier` checks the asset itself instead. Every failure fails the
  update with `ErrIntegrity`, a missing or logged-out `gh` included.
- **An interrupted update keeps the previous binary:** an update writes
  `.<base>.selfupdate.pending` before it replaces the target, and removes
  it once the replacement is committed or rolled back. The next session,
  such as `CleanupPending` at startup, keeps the backup it names as
  `.<base>.selfupdate-kept-<n>` instead of removing it. An update refuses
  to start while a journal it could not resolve is still there, and names
  it.
- **`KeptBackups`:** `StandaloneInstaller.KeptBackups` and
  `ManagedInstaller.KeptBackups` list the kept backups beside the target,
  each with its path, size and time.

### Adopting it

- **To check provenance,** add the manifest verifier, with `gh`'s absolute
  path and your own repository:

  ```go
  v, err := ghattest.NewManifestVerifier(ghattest.Options{
      Policy: ghattest.Policy{Repository: selfupdate.Repository{Owner: "example", Name: "relay"}},
      GH:     "/usr/local/bin/gh",
  })
  if err != nil {
      return err
  }
  cfg.ManifestVerifiers = append(cfg.ManifestVerifiers, v)
  ```

  `gh` must be logged in on the machine that updates, even for a public
  repository, so the check suits a developer's machine more than a
  service. Restrict who can create `v*` tags in your repository (the
  building guide's step 4): the check does not stop a malicious tag pushed
  through your workflow.
- **After `CleanupPending`, look for kept backups,** and tell the user, or
  restore or remove them:

  ```go
  kept, err := inst.KeptBackups(ctx)
  ```

- **Nothing else changes:** the journal is written whatever you adopt, and
  a program that adopts neither keeps working.

### From v1.12.0 to v1.12.1

Only if you stop at `v1.12.1`; the section's `go get` above already takes the
current release, and this command would move you back:

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.12.1
```

`v1.12.1` fixes the Windows installer and changes no API: `make apicheck`
reports it compatible with `v1.12.0`. What changed, and why, is in
[0017-MADR](../decisions/0017-MADR-verify-build-provenance-and-close-0015-open-items.md), amendment A3.

**Behaviour change:**

- **`install.ps1`, when the identity check fails** for a product with no
  earlier copy, no longer leaves the new binary installed. Windows can
  keep the image of a program that has just run mapped for a moment, and
  the one silent delete could fail. The installer now waits up to 2 s for
  it, and if it is still held, renames it to `<name>.exe.bad-<guid>`. The
  installers from `v1.10.0` to `v1.12.0` carry the defect; move both
  workflows' pins to `v1.12.1` so your releases ship the fixed one.

**Check,** if you stopped at `v1.12.1`: `go list -m
github.com/maccavelli/go-selfupdate-lib` gives `v1.12.1`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 13. From v1.12 to v1.13

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.13.0` lets a managed install replace the binary before it stops the
service, and adds a key to the JSON result. `make apicheck` reports it
compatible with `v1.12.1`: every exported change is an addition. Why, and
how, is in
[0020-MADR](../decisions/0020-MADR-precheck-gofmt-errors-and-replace-before-stop.md).

### What is new

- **`ManagedOptions.ReplaceBeforeStop`,** through
  `NewManagedInstallerWith(inner, life, rec, opts)`: the binary of a
  running service is replaced while the old instance still runs, then the
  service is stopped, reconciled, started and checked. A failed replace or
  post-install probe then costs no downtime. The default order is
  unchanged: `NewManagedInstaller` and `NewManagedInstallerFor` stop
  first, as before.
- **The JSON result is schema 4:** `replaced_before_stop` says the binary
  was replaced while the service ran. `Result.ReplacedBeforeStop` and
  `InstallResult.ReplacedBeforeStop` say the same. The new key is the only
  change.

### Adopting it

- **Turn the option on only for a service that never starts its own
  executable while it runs, and whose stop hooks do not run it.** The
  extending guide's
  [Replace before the stop](extending-selfupdate.md#replace-before-the-stop)
  has the conditions and what recovery does.
- **Read `schema_version` 4** if you parse the result and check the
  version; a reader of schema 3 that ignores unknown keys needs no change.
- **If you copied `scripts/go-precheck.sh`:** since this release's tree,
  its gofmt step fails when gofmt itself fails, such as on a file it
  cannot read or parse, and a tracked file deleted from the work tree is no
  longer handed to gofmt. Take the same change into your copy.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 14. From v1.13 to v1.14

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.14.0` adds a Task Scheduler backend, starts the library's own Windows
children without a console window, and refuses to start a batch file.
`make apicheck` reports it compatible with `v1.13.0`: the only exported
change is the new package. Why, and how, is in
[0021-MADR](../decisions/0021-MADR-task-scheduler-lifecycle-and-windowless-children.md).

### What is new

- **`selfupdate/service/taskscheduler`:** a `Lifecycle`,
  `EnabledLifecycle`, `Reconciler` and `service.Detacher` for one task
  your setup registered, such as a per-user task started at logon. It
  disables the task before it stops it, so a repeating trigger cannot
  restart the program mid-update, and can ask the program to exit first
  through `Options.RequestStop`. Off Windows, `New` returns
  `service.ErrUnsupported`.
- **No console window from the library's children.** On Windows, a
  process the library starts from a program with no console, such as the
  version probe of the new binary or `service.NewExecReconciler`'s
  command, starts with `CREATE_NO_WINDOW`. The handoff's detached run
  gets a console with no window, in place of `DETACHED_PROCESS`, so the
  console programs it starts do not open one either. Nothing changes for
  a program that already has a console.
- **Batch files are refused.** On Windows, the version probe,
  `service.ExecRunner`, and so `service.NewExecReconciler`, `ghattest`,
  `codesign` and the backends' tools, and the handoff refuse a `.bat` or
  `.cmd` file, including one Windows would find for a path with no
  extension, with an error that names BatBadBut (CVE-2024-24576). A
  `gh.cmd` given as `ghattest.Options.GH` is refused too. Before,
  `cmd.exe` would have run it. `v1.15.0` exports the error as
  `selfupdate.ErrBatchFile`, and refuses the spellings `v1.14.0` let
  through ([15](#15-from-v114-to-v115)).

### Adopting it

- **A program with its own Task Scheduler adapter** can construct
  `taskscheduler.New` in its place, pass it as the managed install's
  lifecycle and reconciler, and to `service.HandOffFunc` for updates from
  inside the task. Its setup keeps registering the task, with a
  repeating time trigger as the watchdog: the extending guide's
  [Task Scheduler](extending-selfupdate.md#task-scheduler) says what the
  backend needs and what it does.
- **If a target, a staged binary or a reconciler command is a `.bat` or
  `.cmd` file,** point it at the `.exe` it runs.
- **If your detached update run checked for a missing console,** it now
  has one, with no window.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 15. From v1.14 to v1.15

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.15.0` exports the batch-file refusal and closes the spellings that
passed it, makes the Task Scheduler backend refuse a disabled task it
cannot start again, and corrects the documentation. `make apicheck`
reports it compatible with `v1.14.0`: the only exported changes are two
new errors. Why, and how, is in
[0022-MADR](../decisions/0022-MADR-documentation-pass-after-v1-14-0.md).

### What is new

- **`selfupdate.ErrBatchFile`:** the error a refused `.bat` or `.cmd`
  program wraps, from the version probe, `service.ExecRunner`,
  `service.DetachProcess` and so the handoff. Before, it lived in an
  internal package, and a program could match it only by its text.
- **More batch-file spellings refused.** On Windows the check now reads
  the name Windows will run. `x.bat.` and `x.cmd.`, with a trailing dot,
  put an argument under `cmd.exe`'s parser, and `x.bat` with a trailing
  space ran the script; `v1.14.0` let all of them through. They, and an
  alternate data stream such as `x.bat::$DATA`, are refused.
- **`taskscheduler.ErrTaskDisabled`.** Task Scheduler refuses to run a
  disabled task, so a task you disabled while its program runs could not
  be started again after an update: `v1.14.0` ended the program, replaced
  the binary, failed to start it, and left it stopped. `Stop` now refuses
  such a task before it changes anything, with `ErrTaskDisabled`, and the
  program keeps running. `Start` on a disabled task returns it too.
- **Documentation:** the guides, `go doc` and the records index were
  checked against the code, and 50 errors fixed. `make gate` now fails
  when `docs/architecture.md`'s file counts differ from the tree.

### Adopting it

- **To tell a refused batch file from other failures,** test
  `errors.Is(err, selfupdate.ErrBatchFile)`.
- **If a Task Scheduler update now fails with `ErrTaskDisabled`,** the
  task is disabled while its program runs: enable it, or stop the
  program, and update again. Nothing was changed.
- **If a path you give the library ends in a dot or a space,** remove
  it: Windows reads it as the name without them.

### From v1.15.0 to v1.15.1

`v1.15.1` is a fix, and changes no API: `make apicheck` reports it
compatible with `v1.15.0`. §15's `go get` above takes the current
release. What changed,
and why, is in
[0022-MADR](../decisions/0022-MADR-documentation-pass-after-v1-14-0.md),
Amendment A2.

- **Task Scheduler reads an exited program as gone.** `Stop` waited for
  the program's process by its creation time, which Windows keeps for as
  long as any process holds a handle to it, so a monitor or an antivirus
  that held one could make `Stop` wait to its timeout and fail with
  `ErrTimeout`, or make `Start` skip its run. Both now wait on the
  process itself, which Windows signals when it exits (measured). The
  handoff's wait for its hop uses the same check.
- **Tests:** `errors.Is(err, selfupdate.ErrBatchFile)` is now held at
  each entry point a program calls, on every OS.

### From v1.15.1 to v1.15.2

`v1.15.2` changes no exported API: `make apicheck` reports it compatible
with `v1.15.1`. §15's `go get` above takes the current release. What
changed, and why, is in [0024-MADR](../decisions/0024-MADR-documentation-pass-after-v1-15-1.md), D4-A and its amendments.

- **Task Scheduler's stop grace.** `Options.StopGrace`, the wait for a
  program asked to exit by `Options.RequestStop`, is spent inside
  `Options.Poll.Timeout`; a grace as long as the timeout ended `Stop`
  without ending the task. `New` now refuses a `StopGrace` you set that
  is not shorter than the timeout, when `RequestStop` is set, and a
  default grace is the shorter of 10 s and half the timeout.
- **A failed stop leaves the task enabled.** `Stop` disables the task
  before it ends the program; a `Stop` that then failed with the program
  still running left the task disabled, so its triggers no longer
  started the program. It now enables the task again before it returns.
- **`selfupdatetest.FakeSource`** wraps `selfupdate.ErrNoRelease` for a
  missing release, as `GitHubSource` does, so a test takes the same
  `ErrNoRelease` and `CheckNoRelease` paths as a real run. Its messages
  keep their text, with `: selfupdate: no such release` after it.
- **`install.ps1`'s hooks and identity check** get the `NUL` device as
  their standard input, as `install.sh`'s get `/dev/null`, so they cannot
  read what the user types; and Windows PowerShell 5.1 no longer loses a
  hook's exit code when the hook exits at once. The installers ship with
  the workflows: move your workflow pins to `v1.15.2` to take it.
- **Documentation:** a second pass checked the guides, `go doc` and the
  records against the code and fixed 91 findings, and each service
  backend, `buildinfo` and `selfupdatetest` gained an `Example`.

Adopting it:

- **If `taskscheduler.New` now fails** naming `Options.StopGrace`, set a
  grace shorter than `Options.Poll.Timeout`: it could never be waited out.
- **A test that compared `FakeSource`'s error text** for a missing release
  should test `errors.Is(err, selfupdate.ErrNoRelease)` instead.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 16. From v1.15 to v1.16

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.16.0` aligns the module with the Go SDK design practices the owner
adopted: it adds API, lowers the Go floor, makes the signing design
optional and real, and writes down the contracts. `make apicheck` reports
it compatible with `v1.15.2`: every exported change is an addition. Why,
and how, is in
[0025-MADR](../decisions/0025-MADR-align-with-go-sdk-design-practices.md)
and its amendments; what each change does is in the
[changelog](../../CHANGELOG.md).

### What is new

- **`NewGitHubUpdater`** builds a standalone program's `Updater` in one
  call, from the repository, product and running version, with every other
  part at its safe default. Its default HTTP client bounds the dial, TLS and
  response headers, and not the whole request.
- **Typed errors:** `selfupdate.HTTPError` for a status no sentinel names,
  and `service.CommandError` for a failed `systemctl`, `systemd-run`,
  `launchctl` or exec-reconciler command. Both work with `errors.As`, and
  every message is unchanged.
- **Contexts on the hand-off:** `service.HandOffHopContext` and
  `service.LoadHandOffEnvContext` stop the real run's wait for the hop when
  the context ends.
- **Seams:** `Clock` and `ClockFunc`, with `Config.Clock` and
  `CheckerConfig.Clock`, for check-record ages and the progress throttle;
  `NewVersionProberWith`, whose `Run` replaces how the probe starts the
  binary; and `NewSlogReporter`, which logs events to a `log/slog` logger.
- **`selfupdatetest.VerifyReleaseSource`** checks a `ReleaseSource` of
  another host against the contract the updater relies on.
- **Release signing, opt-in:** `selfupdate/verify/signednote` checks a
  signed release statement, `SHA256SUMS.note`, against keys your program
  embeds. The publish workflow signs when called with `sign: true`; see
  [the building guide, step 13](building-releases.md#13-sign-a-release-opt-in).
- **Documentation:** each type's concurrency contract, an "Errors"
  paragraph on the entry points, the [API evolution](../architecture.md#api-evolution)
  policy, the [trust model](../architecture.md#trust-model),
  [SECURITY.md](../../SECURITY.md) and the
  [changelog](../../CHANGELOG.md).

### Behaviour you may notice

- **The Go floor is 1.26.9.** The module's `go` line moves down from
  `1.27.1`; it is still built and tested with 1.27.2, and CI also tests it
  with 1.26.9. A program on Go 1.26 can now adopt it.
- **Secrets no longer print.** `fmt` and `log/slog` print `Credential`,
  `GitHubOptions` and `*GitHubSource` with the secret as `<redacted>`.
  `encoding/json` still carries a `Credential`'s value, so a
  `CredentialObserver` can save it; slog's JSON handler on a struct that
  holds a `Credential` therefore prints it, so log the `Credential` itself.
- **On Windows,** the cleanup receipt's retries take the session's
  `LockTimeout`, not a fixed 5 s, and at session start they stop when the
  context ends.
- **`go list -m -versions`** no longer offers `v1.0.0` to `v1.4.1`, which
  were published as `go-core-lib` and never resolve under this path:
  `go.mod` retracts them.
- **`SHA256SUMS.note` is reserved:** a release spec and the publish
  workflow refuse it as an extra asset.

Adopting it:

- **Nothing is required.** Move your workflow pins to `v1.16.0` to get the
  `sign` input; a caller that does not set it publishes as before.
- **A test that compared the printed form** of a `Credential`,
  `GitHubOptions` or `GitHubSource` should compare its fields instead.
- **To sign,** follow the building guide's step 13, then add
  `signednote.New` to `Config.ManifestVerifiers` with `RequiredFrom` at
  your first signed tag.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 17. From v1.16 to v1.17

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.17.0` adds a third installer hook time, `before_uninstall`, which
[issue #1](https://github.com/maccavelli/go-selfupdate-lib/issues/1) asked
for. `make apicheck` reports it compatible with `v1.16.0`: its one exported
change, `releasespec.HookBeforeUninstall`, is an addition. Why, and how,
is in [0026-MADR](../decisions/0026-MADR-before-uninstall-installer-hook.md);
what each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **`before_uninstall`** runs the installed copy of a selected product
  before `--uninstall` / `-Uninstall` removes it: for example, to remove
  the service it registered. It keeps the install hooks' rules: the same
  argument characters, no standard input, and skipped by `--no-hooks` or
  `<PREFIX>_NO_HOOKS=1`. See
  [the building guide's hooks](building-releases.md#hooks).
- **A failed hook removes nothing,** and the installer exits 1.
  **`--force`** / **`-Force`**, with `--uninstall` only, runs every hook,
  removes the binaries anyway and exits 3.
- **`--uninstall --dry-run`** lists the hooks it would run, as
  `would run <product> <args>`.

### Behaviour you may notice

- **The plan step's floor:** a spec with a `before_uninstall` hook needs a
  module that requires `v1.17.0`. Below it, the plan step stops and names
  `go get github.com/maccavelli/go-selfupdate-lib@v1.17.0`. When a module
  misses more than one floor, the message names the highest; before, it
  named the first, which could be too low.
- **Nothing changes without the hook.** An installer from a spec with no
  `before_uninstall` hook uninstalls as before. The usage line for
  `--no-hooks` now reads "skip the release's hooks", and `--force` is a
  new option: before, it was an unknown one, also exit 1.

### Adopting it

- **Nothing is required.**
- **To add the hook,** in this order:
  1. require `v1.17.0` in your program's module;
  2. pin both workflows to `v1.17.0`;
  3. add the hook to the spec.

  The plan step refuses the spec in a module that requires an older
  release, and a program built against one would refuse the spec it
  embeds at start-up.
- **A script that uninstalls your program** can now get exit 1, when a hook
  fails. `--force` removes the program anyway; `--no-hooks` skips the
  hooks.

### From v1.17.0 to v1.17.1

`v1.17.1` changes no exported API: `make apicheck` reports it compatible
with `v1.17.0`. §17's `go get` above takes the current release. What
changed, and why, is in
[0027-MADR](../decisions/0027-MADR-documentation-pass-after-v1-17-0.md).

- **An uninstall that cannot remove a program says so.** On Windows a
  running program cannot be deleted; `install.ps1` reported it removed
  and exited 0. Both installers now print `install: could not remove
  …`, remove the others, leave the folder on PATH while a program
  remains, and exit 3. The installers ship with the workflows: move your
  workflow pins to `v1.17.1` to take it.
- **`Checker` on a nil `*Updater`** returns a `Checker` whose methods
  return `ErrNotConstructed`, instead of panicking.
- **A managed session serializes its methods.** A `Close` called while
  `Install` runs waits for it.
- **Documentation:** a third pass checked the guides, `go doc` and the
  records against the code and fixed 123 findings, most of them
  `v1.16.0` API the guides did not yet describe. `NewSlogReporter`,
  `NewVersionProberWith`, `CleanupPending` and `VerifyReleaseSource`
  gained an `Example`.

Adopting it:

- **A script that uninstalls your program** can now get exit 3 when a
  program could not be removed. Stop the program first, for example
  with a `before_uninstall` hook, and run the uninstall again.
- Nothing else is required.

### From v1.17.1 to v1.17.2

`v1.17.2` changes no exported API: `make apicheck` reports it compatible
with `v1.17.1`. What changed, and why, is in
[0029-MADR](../decisions/0029-MADR-move-toolchain-to-go-1-27-3-and-floor-to-1-26-10.md).

- **The floor is Go 1.26.10.** Go 1.26.9 and 1.27.2 carry GO-2026-6809,
  in `crypto/x509`, which `govulncheck` reaches through the manifest
  check. `go get` of `v1.17.2` raises a `go 1.26.9` line to
  `go 1.26.10`.
- **The toolchain is Go 1.27.3,** the `toolchain` line. CI builds with
  it, and so do the publish workflow's release tools for a caller that
  pins `v1.17.2`.
- **CI skips a change to Markdown alone,** and a docs workflow checks it
  ([0028-MADR](../decisions/0028-MADR-skip-full-ci-for-docs-only-pushes.md)). Nothing a program calls changes.

Adopting it:

- **Build your program with Go 1.27.3 or 1.26.10.** The fix reaches your
  binary only through your own toolchain: a `toolchain go1.27.3` line,
  or your build host's Go.
- **Move your workflow pins to `v1.17.2`,** so that the publish workflow
  builds its release tools with 1.27.3.
- Nothing else is required.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.
- With the hook, a rehearsal's staged `install.sh` holds a
  `before_uninstall` line in its `HOOKS` block, and `install.ps1` one in
  its `$Hooks` list.

## 18. From v1.17 to v1.18

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.18.0` adds what
[issue #5](https://github.com/maccavelli/go-selfupdate-lib/issues/5) and
[issue #4](https://github.com/maccavelli/go-selfupdate-lib/issues/4) asked
for. `make apicheck` reports it compatible with `v1.17.2`: every exported
change is an addition. Why, and how, is in
[0031-MADR](../decisions/0031-MADR-export-default-http-client-and-launchd-status.md);
what each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **`selfupdate.DefaultHTTPClient()`** returns the client the library
  recommends for `GitHubOptions.Client`, and the one `NewGitHubUpdater`
  uses when its `Client` is nil: transport timeouts (30 s to dial, 10 s
  for TLS, 30 s for response headers) and no `Client.Timeout`, so a
  context bounds a large download. Each call returns a new client and a
  new `*http.Transport`, which are yours to adjust.
- **`launchd.Job.Loaded`** reports whether launchd knows the job in its
  domain, with the probe `Running` uses: exit 113 is "not loaded", and
  any other failure is an error.
- **`launchd.Job.Status`** returns a `launchd.Status` with the job's
  `Installed`, `Loaded`, `Enabled`, `Running` and `PID`, from one launchd
  probe. Its JSON keys are `installed`, `loaded`, `enabled`, `running`
  and `pid`. A job whose plist is gone can still be loaded; `Status`
  reports it, with `Enabled` false.

### Behaviour you may notice

- **A nil `GitHubOptions.Client` is still refused,** and the error now
  names the fix: `selfupdate: github client is required; use
  selfupdate.DefaultHTTPClient()`. A test that compared the old text
  exactly no longer matches.
- **This guide's §5 `update.go`** passes `DefaultHTTPClient()`. It passed
  `&http.Client{Timeout: 15 * time.Minute}`, under which a request that
  stalls before its headers waits the whole 15 minutes.

### Adopting it

- **Nothing is required.**
- **If you pass `&http.Client{Timeout: …}`** as `GitHubOptions.Client`,
  pass `selfupdate.DefaultHTTPClient()` and bound the run with a context
  instead; `cli.Run` already does. `Client.Timeout` bounds the whole
  download too, so a slow large one is cut off.
- **A launchd status command** that runs `launchctl print` itself can
  call `Job.Status`, or `Job.Loaded` for that state alone.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 19. From v1.18 to v1.19

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.19.0` adds what
[issue #3](https://github.com/maccavelli/go-selfupdate-lib/issues/3) and
[issue #6](https://github.com/maccavelli/go-selfupdate-lib/issues/6) asked
for. `make apicheck` reports it compatible with `v1.18.0`: every exported
change is an addition. Why, and how, is in
[0032-MADR](../decisions/0032-MADR-task-scheduler-registration-and-one-shot-handoff.md);
what each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **Registering a task.** `taskscheduler.Task.Register`, `Definition` and
  `Delete` register, read and delete the definition your setup renders,
  through the COM API: no `schtasks.exe`, no UTF-16 file.
  `DiffDefinitions` and `SameDefinition` compare a stored definition with
  yours, as values. See
  [Task Scheduler](extending-selfupdate.md#task-scheduler).
- **`taskscheduler.Task.Status`** reads a task's state in one call, in
  place of a PowerShell `Get-ScheduledTask`.
- **The handoff is a one-shot task.** `taskscheduler.Task.Detach`
  registers and runs `<Name>.selfupdate.<id>`, which Task Scheduler
  starts outside your program's jobs. `Task.CleanupHandOffs` removes
  finished ones. `Options.HopDetach` keeps the old hop, and
  `Options.HandOffDir` moves the environment file.
- **`service.ArgHandOffEnv`** is the first argument of such a run, naming
  its environment file; `service.LoadHandOffEnv` applies and removes it.

### Behaviour you may notice

- **The default handoff changed.** An update handed off from inside a
  Task Scheduler task now runs as a one-shot task, not a detached
  process. It survives a job of your program's that kills its processes
  when it closes; the hop did not. A one-shot task shows in Task
  Scheduler while it runs and until the next cleanup, and a console
  window shows for about 50 ms while its hop starts the update.
- **Only an interactive-token task hands off by default.** For a task
  that logs on another way, `Detach` returns an error naming
  `Options.HopDetach`.
- **`service.LoadHandOffEnv` reads `os.Args[1]`.** When it is
  `--selfupdate-handoff-env=<path>`, it applies that file and removes the
  argument, before the hop check.
- **`service.WriteHandOffEnv` makes its directory private on Windows,**
  with an access list of your account, SYSTEM and Administrators only:
  the directory under `%LOCALAPPDATA%` it inherited from can grant others
  access.

### Adopting it

- **Call `service.ReportFunc` or `service.LoadHandOffEnv` first in
  `main`,** before you parse flags, as the guide already asks: a
  one-shot run's first argument is the handoff's.
- **Call `Task.CleanupHandOffs` at start-up,** if you want finished
  one-shot tasks gone before the next handoff.
- **If your setup runs `schtasks.exe`,** use `Register`, `Definition`,
  `DiffDefinitions` and `Delete`; if it reads a task's state through
  PowerShell, use `Status`.
- **If you need the old handoff,** set `Options.HopDetach`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 20. From v1.19 to v1.20

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.20.0` fixes what [issue #7](https://github.com/maccavelli/go-selfupdate-lib/issues/7) reported: a
handed-off update inherited the service's own variables from the service
manager. `make apicheck` reports it compatible with `v1.19.0`: every
exported change is an addition. Why, and how, is in
[0033-MADR](../decisions/0033-MADR-scrub-service-manager-environment-from-handoffs.md);
what each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **`service.ManagerEnvNames`** lists the variables a service manager
  sets for one unit or job: systemd's that describe the unit's run, its
  channels to the manager, the manager and why it ran, its runtime and
  credentials directories, and launchd's `XPC_SERVICE_NAME` and
  `XPC_FLAGS`.
- **`service.ScrubManagerEnv`** returns an environment without them, for
  the processes your program starts itself.

### Behaviour you may notice

- **A handed-off update no longer inherits them.** The systemd, launchd,
  SCM and Task Scheduler handoffs, and `service.DetachProcess`, leave
  them out of the run's environment. On systemd the run now has its own
  transient unit's `INVOCATION_ID` and `JOURNAL_STREAM`, so what reads
  them reads the update's and not your service's, and it has no
  `NOTIFY_SOCKET`, so a `systemd.Ready` or `sd_notify` in it sends
  nothing. On launchd its `XPC_SERVICE_NAME` is its own job's label.
- **`service.ExecReconciler`'s command no longer inherits them** either.
- **Windows sets none of them,** so the SCM and Task Scheduler runs see no
  change unless your service set one itself.
- **Your own process is unchanged:** the library does not unset them in
  it.

### Adopting it

- **If the run needs one of them,** name it in `HandOff.Env`, or in
  `ExecOptions.Env` for the reconcile command: a variable you name there
  passes on whatever its name.
- **If your program starts processes of its own** that should not act for
  your unit, pass them `service.ScrubManagerEnv(os.Environ())`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 21. From v1.20 to v1.21

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.21.0` adds what [issue #8](https://github.com/maccavelli/go-selfupdate-lib/issues/8) asked for:
`taskscheduler.Task.Enable` and `Disable`. `make apicheck` reports it
compatible with `v1.20.0`: every exported change is an addition. One
function returns less than before, below. Why, and how, is in
[0034-MADR](../decisions/0034-MADR-export-task-scheduler-enable-and-disable.md);
what each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **`taskscheduler.Task.Enable` and `Disable`** set a task's switch,
  through the COM API. With them, a setup that uses this package needs
  no `schtasks.exe`. See
  [Task Scheduler](extending-selfupdate.md#task-scheduler).
- **`taskscheduler.Status.Disabled`** (JSON `disabled`) is the task's
  switch, off. `Status.State` cannot tell you, because a task disabled
  while its program runs has the state `running`.

### Behaviour you may notice

- **`DiffDefinitions` no longer reports `Settings/Enabled`.** Task
  Scheduler writes the switch into the stored definition, so after any
  `Stop` or `Disable` it reported `<Enabled>false` against your
  definition's `true`. A setup that re-registers when the definitions
  differ re-enabled the task, and its watchdog restarted a program that
  was stopped on purpose. A difference in the switch is now not
  reported, and `SameDefinition` follows. Read the switch with
  `Status.Disabled`.
- **`Start` is unchanged.** It still enables only a task its own
  `Task`'s `Stop` disabled. After a `Stop` in another process, it still
  returns `ErrTaskDisabled`. Call `Enable` first.

### Adopting it

- **Replace `schtasks /change /enable`** with `task.Enable(ctx, product)`,
  and `/disable` with `task.Disable(ctx, product)`.
- **A setup's start command** calls `Enable`, then `Start`. **Its stop
  command** calls `Stop`, which leaves the task disabled. Call `Disable`
  only to switch the task off without stopping its program.
- **If your setup renders `<Enabled>false</Enabled>`** to ship a task
  disabled, `DiffDefinitions` no longer tells you when someone enabled it.
  Check `Status.Disabled`, and call `Disable` after `Register`, which sets
  the switch from the definition.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 22. From v1.21 to v1.22

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.22.0` answers [issue #2](https://github.com/maccavelli/go-selfupdate-lib/issues/2), which asked for runit,
s6 and OpenRC backends, with one adapter for any supervisor.
`make apicheck` reports it compatible with `v1.21.0`: every exported
change is an addition. Why, and how, is in
[0035-MADR](../decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md), with the review
behind it in
[0035-REPORT](../reports/0035-REPORT-library-backends-or-consumer-api-for-runit-s6-and-openrc.md).
What each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- **`service.NewSupervised`** builds a `Lifecycle`, an
  `EnabledLifecycle`, a `Reconciler` and a `Detacher` from three
  functions you supply: `State`, `Up` and `Down`. It runs on Linux. See
  [Runit, s6, OpenRC and other supervisors](extending-selfupdate.md#runit-s6-openrc-and-other-supervisors).
- **`service.SupervisedOptions`** also take `Kill` and `KillAfter`, an
  escalation for a stop the program does not finish; `Poll`; `Probe`;
  and `DetachCheck`, which refuses a handoff the supervisor would kill.
- **`service.SupervisedState`** is the state your `State` returns, and
  `Supervised.Status` reads, JSON-tagged.
- **`service.ErrNoSupervisor`** reports a service that exists but that
  nothing supervises, such as after a logout.

### Behaviour you may notice

- Nothing changes for a program that does not call `NewSupervised`.
  The other backends, and `service.ProcessDetacher`, are unchanged.

### Adopting it

- **If your program has its own backend** for runit, s6 or OpenRC, as
  magic-cli-remote's `scriptBackend` is, move its state reads and its
  commands behind `State`, `Up` and `Down`, and delete:
  - its inside walk;
  - its stop poll;
  - its health wait.

  The adapter gives the handoff, `ctx`, the typed errors and the
  application probe.
- **Run your tools by absolute path through a `service.Runner`,** with
  your context, and capture their output rather than printing it.
- **Leave `Ready` nil** unless the service reports readiness.
- **Return `ErrNoSupervisor`** when nothing supervises the service, and
  start your session's supervisor in `Up` if your program owns one.
- **Set `Kill` on runit** (`sv kill <dir>`), whose `sv down` sends TERM
  only.
- **Set `DetachCheck` for an OpenRC system service** whose
  `rc_cgroup_cleanup` is on.

### From v1.22.0 to v1.22.1

`v1.22.1` changes no exported API: `make apicheck` reports it compatible
with `v1.22.0`. §22's `go get` above takes the current release. What
changed, and why, is in
[0035-MADR](../decisions/0035-MADR-serve-supervisors-through-a-supervised-adapter.md)'s Amendment A3.

- **A failed stop wants the service up again.** When `Supervised.Stop`
  failed with the process still running, it called your `Up` on the
  stop's context, which its wait had already spent, so a command your
  `Up` ran never started, and the supervisor was left not wanting the
  service up. `Up` now gets a context of its own, `Poll.Timeout` long.
- **The stop's bound counts from before `Down`.** `Poll.Timeout` and
  `KillAfter` count from before your `Down`, as the stop's context
  already did, so a `Down` that blocks, as `rc-service stop` does, leaves
  `Kill` inside the bound. A stop that times out reports its last
  observation.

Adopting it:

- **A `Stop` that fails can take up to twice `Poll.Timeout`:** the wait,
  then `Up`. If your program bounds the update with a deadline of its
  own, allow for that.
- Nothing changes for a program that does not call `NewSupervised`.

### From v1.22.1 to v1.22.2

`v1.22.2` changes no exported API: `make apicheck` reports it compatible
with `v1.22.1`. §22's `go get` above takes the current release. What
changed, and why, is in
[0037-MADR](../decisions/0037-MADR-honour-contexts-in-backend-fakes-and-stop-commands.md).

- **systemd's stop holds its bound.** `Stop` ran a blocking `systemctl
  stop`, on a context neither yours nor the bound could end. Under
  `TimeoutStopSec=infinity`, a program that ignores TERM held `Stop` for
  as long as it ran. `Stop` now queues the job with `--no-block`, and
  returns `ErrTimeout` at its bound, the longer of `Options.Poll.Timeout`
  and `TimeoutStopUSec` plus 30 s, with the unit still stopping.
- **launchd's stop outlives your context from `bootout` on.** A
  cancellation during `bootout` killed `launchctl`, and `Stop` returned at
  once while launchd could still be letting the job go. `bootout` now runs
  to the stop's bound, and `Stop` waits for the job, then returns your
  context's error.
- **launchd's `Start`** returns `ErrTimeout` for a `bootstrap` that its
  bound ends mid-run, as its documentation said.
- **Task Scheduler's stop timeout** says `<path> still runs after it was
  stopped` in every case. When the stop's context ran out first, it said
  `context deadline exceeded`. The class, `ErrTimeout`, is unchanged.

Adopting it:

- **A unit with `TimeoutStopSec=infinity`** whose program can hang on stop
  now fails the update with `ErrTimeout`, and the update rolls back,
  rather than holding it. Give the program a stop it can finish, or set a
  finite `TimeoutStopSec`.
- **A test that matched Task Scheduler's timeout text** should test
  `errors.Is(err, service.ErrTimeout)`.

### From v1.22.2 to v1.22.3

`v1.22.3` changes no exported API and no behaviour: `make apicheck`
reports it compatible with `v1.22.2`, and there is nothing to adopt. It
changes how the module tests itself: the service backends' timing tests
run in `testing/synctest` bubbles on the production clock, and
`selfupdate`'s test seams are no longer package state, so most of its
tests run in parallel. What changed, and why, is in
[0038-MADR](../decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md)
D3-A.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 23. From v1.22 to v1.23

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.23.0` adds a pinned update plan, a conformance check for a service
lifecycle, and an install that resolves every name through the directory
it locked. `make apicheck` reports it compatible with `v1.22.3`: every
exported change is an addition. Why, and how, is in
[0038-MADR](../decisions/0038-MADR-pinned-plans-lifecycle-conformance-and-bubble-tests.md),
executed by [0038-PLAN](../decisions/0038-PLAN-pinned-plans-lifecycle-conformance-and-bubble-tests.md).
What each change does is
in the [changelog](../../CHANGELOG.md).

### What is new

- **Plans.** `Updater.Plan` resolves a request without installing
  anything, as a `Plan`: the request, the release, its assets and the
  binary's `SHA256SUMS` entry. `Updater.Apply` installs exactly that
  release later, whatever has been published since, or fails with
  `ErrPlanStale`. `StartApply` is `Start` for it. `Plan.Document`,
  `PlanDocument`, `AssetDocument`, `PlanSchema` and `ParsePlan` are its JSON
  form. A plan carries no approval. See
  [Show an update banner](extending-selfupdate.md#show-an-update-banner).
- **The handoff carries the plan:** `service.HandOffPlanFunc`,
  `service.LoadHandOffPlan` and `service.EnvHandOffPlan`, and
  `cli.HandOff`'s `DetachPlan` and `Planned`. See
  [Updating from inside the service](extending-selfupdate.md#updating-from-inside-the-service).
- **`selfupdate/service/servicetest`** checks a `Lifecycle`
  (`VerifyLifecycle`, `LifecycleCase`, `Lab`) and a `Runner`
  (`VerifyRunner`), and has `FakeService`. See
  [Check your Lifecycle](extending-selfupdate.md#check-your-lifecycle).
- **`selfupdatetest`:** `FakeSource.Publish` and `GitHubServer.Publish`.

### Behaviour you may notice

- **The install resolves every name through the directory it locked.**
  The staging file, the backup and the journal are made in the locked
  directory's `os.Root`, and on Unix the rename is `Root.Rename`: a
  directory swapped in after the lock is never written to, and the update
  rolls back in the locked one with `ErrConcurrentUpdate`. Before, a swap
  between the check and the rename sent the new binary into the swapped-in
  directory. The new binary's owner and mode are set through a descriptor,
  not by name. A rollback that leaves the backup as the target's own file
  removes it. The names keep their forms, so an earlier release's sweep
  still recognises them. On Windows, the rename is unchanged.
- **The backends do what they document:**
  - launchd's `Stop`: `bootout` and the wait after it share one bound;
    each had it, so a stop could take twice as long;
  - launchd's `Start` on a missing property list is `ErrNotInstalled` at
    once, before any `launchctl` call; it retried a refused `bootstrap`
    to its bound, and left an `enable` override behind;
  - launchd's `Installed` is documented as ignoring its context, as it
    did;
  - the SCM's `Start` on an ended context starts nothing; it started the
    service, then returned `ErrTimeout` wrapping the context's error;
  - `service.Supervised`'s `Start` is `ErrNotInstalled` when your `State`
    reports the service not installed; it ran your `Up`;
  - systemd's `Start` of a `Type=notify` unit whose program exits before
    it is ready also wraps `service.ErrUnhealthy`; the
    `*service.CommandError` is still in the chain.
- **`selfupdatetest.VerifyReleaseSource`** also requires `ByTag` of the
  latest tag to return `Latest`'s release ID and asset IDs. A source that
  numbers its answers rather than its releases fails it now, and would
  fail every `Apply`.
- `Run`'s events, call order and output are as in `v1.22.3`.

### Adopting it

- **A banner, then an update:** plan when the user asks, show
  `Plan.TargetVersion`, and call `Apply` with `p.Request()` and `Yes`
  once they accept. A banner from `CheckCached` can plan for its tag, with
  `Request.TargetVersion`.
- **A program that hands off from inside its service:** set `DetachPlan`
  and `Planned` in `cli.HandOff`, from `service.HandOffPlanFunc` and
  `service.LoadHandOffPlan`. `DetachPlan` replaces `Detach`. Keep
  `service.ReportFunc()` first in `main`.
- **A `Lifecycle` of your own,** or a `Supervised` adapter: run
  `servicetest.VerifyLifecycle` over it with a `Lab` for your fake, and
  in a live test over your real supervisor.
- **A `ReleaseSource` for another host:** keep `Release.ID` and the asset
  IDs stable, and run `VerifyReleaseSource` again.
- **A test that matched launchd's or `Supervised`'s `Start` result for a
  service that is not installed** should test
  `errors.Is(err, service.ErrNotInstalled)`; one that matched systemd's
  crashed start can test `errors.Is(err, service.ErrUnhealthy)`.

### From v1.23.0 to v1.23.1

`v1.23.1` changes no exported API and no behaviour: `make apicheck`
reports it compatible with `v1.23.0`, and there is nothing to adopt. It
requires `golang.org/x/sys v0.49.0`, `golang.org/x/term v0.47.0` and
`golang.org/x/mod v0.42.0`, so a program's `go.mod` may gain those
versions when it takes `v1.23.1`. No identifier this module uses changed
in them. Why it moved them is in
[0039-MADR](../decisions/0039-MADR-refresh-golang-x-requirements.md).

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 24. From v1.23 to v1.24

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.24.0` stops `fmt` and `log/slog` printing an environment's values when
a program formats one of four option types. `make apicheck` reports it
compatible with `v1.23.1`: its one exported change is 16 added methods.
Why, and how, is in
[0040-MADR](../decisions/0040-MADR-close-four-open-items-after-v1-23-1.md)
D2, executed by
[0040-PLAN](../decisions/0040-PLAN-redact-env-in-formatted-values.md).
What each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- `String`, `GoString`, `Format` and `LogValue` on `service.Command`,
  `service.HandOff`, `service.ExecOptions` and `ghattest.Options`.

### Behaviour you may notice

- **`fmt` prints these four types in a new form.** Each `Env` entry
  prints as its name and `<redacted>`, as `<empty>` for an empty value,
  or as `<redacted>` alone for an entry with no `=`; a nil `Env` prints
  as `<nil>`. `%v` of a `service.Command` now prints, for example,
  `Command{Path:"/usr/bin/gh" Args:["attestation"] Env:["GH_TOKEN=<redacted>"] Stdin:<nil>}`.
  `Command.Stdin` prints as its length, and functions and runners as
  `<set>` or `<nil>`. Every verb prints the same, `%#v` and `%x`
  included.
- **`log/slog` logs them as a group** of the same fields, with `Env`
  redacted the same way. slog's JSON handler can now log an
  `ExecOptions`, which it could not encode before.
- **`encoding/json` is unchanged.** It prints `Env` whole, and slog's JSON
  handler encodes one of these values held inside another, such as a
  struct field, with `encoding/json`. Log the value itself.
- `Run`'s events, call order and output are as in `v1.23.1`.

### Adopting it

- Nothing is required.
- A test that matched the old `%v` output of these types, which no
  document offered, matches the new form.
- A `Runner` of your own that logs its `Command` now logs it without its
  environment's values.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 25. From v1.24 to v1.25

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.25.0` refuses, on Linux too, an update of a program started through a
symlink to its binary, as `v1.24.0` and earlier already did on macOS and
Windows (issue #9). `make apicheck` reports it compatible with `v1.24.0`:
its one exported change is the added `ErrSymlinkInvocation`. Why, and how,
is in
[0041-MADR](../decisions/0041-MADR-refuse-symlink-invocation-on-every-platform.md),
executed by
[0041-PLAN](../decisions/0041-PLAN-refuse-symlink-invocation-on-every-platform.md).
What each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- `ErrSymlinkInvocation`, which the refusal wraps, so
  `errors.Is(err, selfupdate.ErrSymlinkInvocation)` tells it from any
  other failure.
- The `failed` event's class `symlink-invocation`, where this refusal was
  `error`.

### Behaviour you may notice

- **On Linux, a program started through a symlink is refused.** Before,
  Linux's `os.Executable` returned the resolved path, so the check never
  saw the link, and the link's target was replaced. The path in
  `os.Args[0]` is now checked too: made absolute when it has a separator,
  and searched on `PATH` when it has none. The update is refused only when
  that path is a symlink to the running binary. A symlinked directory on
  the way is still followed. On macOS and Windows the result is as in
  `v1.24.0`.
- **The message names the link and its target,** and says what to do:
  `selfupdate: refusing to update through a symlink: <link> links to <target>; run <target>, or set TargetPolicy.ExecutablePath to it`.
  It keeps the old text as its prefix.
- **The `failed` event's detail** for this refusal is
  `symlink-invocation`, not `error`.

### Adopting it

- Nothing is required by a program whose users run the binary itself.
- A Linux program whose users start it through a link, from a shell, a
  unit file or a launcher, now fails its update there. Tell them to run
  the target the message names. To update through the link on purpose,
  set `TargetPolicy.ExecutablePath` to the resolved path, such as
  `filepath.EvalSymlinks` of `os.Executable()`'s result; `os.Args[0]` is
  then not read.
- A program that matched the refusal's text keeps matching its prefix.
  Match `ErrSymlinkInvocation` instead.
- A consumer of the JSON Lines events that treated this refusal's
  `error` class as its own case gets `symlink-invocation`.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.

## 26. From v1.25 to v1.26

```bash
go get github.com/maccavelli/go-selfupdate-lib@v1.26.4
```

`v1.26.0` makes two changes, both from issue #10. It types the symlink
refusal, rewords it, and stops it failing startup maintenance; and it
takes Go identifiers and record citations out of every message a
program's user can meet at run time, giving each refusal whose remedy
left the message a sentinel. `make apicheck` reports it compatible with
`v1.25.0`: its nine exported changes are additions. Why, and how, is in
[0041-MADR](../decisions/0041-MADR-refuse-symlink-invocation-on-every-platform.md)
Amendment A1, executed by
[0041-PLAN](../decisions/0041-PLAN-type-the-symlink-refusal-and-spare-startup-maintenance.md),
and in
[0042-MADR](../decisions/0042-MADR-keep-go-identifiers-out-of-run-time-messages.md),
executed by
[0042-PLAN](../decisions/0042-PLAN-keep-go-identifiers-out-of-run-time-messages.md).
What each change does is in the [changelog](../../CHANGELOG.md).

### What is new

- `*SymlinkInvocationError`, which the symlink refusal now is. Its
  `Link` and `Target` are absolute paths, and `Target` is empty when the
  link does not resolve. Its `Source` is a `SymlinkSource`:
  `SymlinkSourceExecutable` when `os.Executable` returned the link
  (macOS, Windows), `SymlinkSourceInvocation` when `os.Args[0]` named it
  (Linux), and `SymlinkSourcePolicy` when `TargetPolicy.ExecutablePath`
  is it. The fields carry JSON tags, and `Source` marshals as
  `"executable"`, `"invocation"` or `"policy"`. It unwraps to
  `ErrSymlinkInvocation`, so `errors.Is` matches as before:

  ```go
  var link *selfupdate.SymlinkInvocationError
  if errors.As(err, &link) && link.Target != "" {
      fmt.Fprintf(os.Stderr, "%s is a link to %s; start the program by %s\n",
          link.Link, link.Target, link.Target)
  }
  ```

- Four sentinels, each wrapped by the refusals below:

  | Sentinel | Its text | Returned when |
  | :--- | :--- | :--- |
  | `selfupdate.ErrSpecialModeBits` | `selfupdate: refusing to replace a setuid or setgid target` | the target has the setuid or setgid bit, and `TargetPolicy.AllowSpecialModeBits` is false |
  | `selfupdate.ErrNoAllowedRoot` | `selfupdate: no allowed self-update root` | no home directory is usable, and `TargetPolicy.AllowedRoots` is empty |
  | `service.ErrBinaryMismatch` | `selfupdate: service: binary mismatch` | a service's definition, or the process a `Supervised` service ran, names another binary than the one being updated |
  | `taskscheduler.ErrLogonType` | `selfupdate: taskscheduler: unsupported logon type` | a task's principal is not an interactive token, for the one-shot handoff or a rewrite |

- The `failed` event's classes `special-mode-bits` and `no-allowed-root`.

### Behaviour you may notice

- **`CleanupPending` and `KeptBackups` succeed for a program started
  through a link.** In `v1.25.0` both failed with the symlink refusal,
  on every start through a link, on Linux as on macOS and Windows. Now,
  when the link was found by `os.Executable` or `os.Args[0]`:
  - `CleanupPending` returns nil, takes no lock and touches no file. A
    leftover beside the target, such as the old image a direct update
    left on Windows, waits for the next start by the target's own path,
    or the next update.
  - `KeptBackups` resolves the target again, with
    `TargetPolicy.ExecutablePath` set to the link's target, so the
    regular-file, setuid and allowed-root checks still apply, and lists
    the backups beside it. When the link does not resolve, it returns
    the refusal.

  A link in `TargetPolicy.ExecutablePath` is a configuration error, and
  both still refuse it. `ResolveTarget`, `Begin` and the update refuse
  every link as before.
- **The symlink refusal's text** after its unchanged prefix,
  `selfupdate: refusing to update through a symlink`:

  | Case | `v1.25.0` | `v1.26.0` |
  | :--- | :--- | :--- |
  | started through the link | `: <link> links to <target>; run <target>, or set TargetPolicy.ExecutablePath to it` | `: <link> links to <target>; start <target> itself to update it` |
  | `ExecutablePath` is the link | as above | `: the configured executable path <link> links to <target>` |
  | the link does not resolve | `: <link>` | `: <link> is a symlink` |

- **Ten run-time messages state the fact, and name no Go identifier or
  record.** The first nine wrap a sentinel. A backend's prefix, such as
  `selfupdate: scm:` and a space, is left out of the table and is
  unchanged.

  | Message | `v1.25.0` | `v1.26.0` | Sentinel |
  | :--- | :--- | :--- | :--- |
  | setuid or setgid target | `selfupdate: target <p> has the setuid or setgid bit; TargetPolicy.AllowSpecialModeBits permits replacing it` | `selfupdate: refusing to replace a setuid or setgid target: <p>` | `ErrSpecialModeBits` |
  | no allowed root | `selfupdate: no allowed self-update root: the home directory is unavailable, and TargetPolicy.AllowedRoots is empty` | `selfupdate: no allowed self-update root: the home directory is unavailable` | `ErrNoAllowedRoot` |
  | `launchd` binary mismatch | `<plist> runs <current>, not <executable>; Options.RewritePath allows rewriting it` | `<plist> runs <current>, not <executable>: selfupdate: service: binary mismatch` | `service.ErrBinaryMismatch` |
  | `systemd` binary mismatch | `<unit> runs <current>, not <executable>; Options.RewritePath allows a drop-in` | `<unit> runs <current>, not <executable>: selfupdate: service: binary mismatch` | `service.ErrBinaryMismatch` |
  | `scm` binary mismatch | `<name> runs <current>, not <executable>; Options.RewritePath allows rewriting it` | `<name> runs <current>, not <executable>: selfupdate: service: binary mismatch` | `service.ErrBinaryMismatch` |
  | `taskscheduler` binary mismatch | `<path> runs <current>, not <executable>; Options.RewritePath allows rewriting it` | `<path> runs <current>, not <executable>: selfupdate: service: binary mismatch` | `service.ErrBinaryMismatch` |
  | `Supervised` binary mismatch | `the service ran <a>, not <b>; a program whose service runs another binary passes service.NewExecReconciler` | `the service ran <a>, not <b>: selfupdate: service: binary mismatch` | `service.ErrBinaryMismatch` |
  | `taskscheduler` handoff logon type | `<path> logs on with <type>; the one-shot handoff is measured only for an interactive token, and Options.HopDetach starts a hop instead (0032-MADR D8-A)` | `<path> logs on with <type>, and the one-shot handoff is supported only for an interactive token: selfupdate: taskscheduler: unsupported logon type` | `taskscheduler.ErrLogonType` |
  | `taskscheduler` rewrite logon type | `<path> logs on with <type>; a rewrite is measured only for an interactive token (0021-MADR Amendment A1, Q6)` | `<path> logs on with <type>, and a rewrite is supported only for an interactive token: selfupdate: taskscheduler: unsupported logon type` | `taskscheduler.ErrLogonType` |
  | `taskscheduler` stop request | `Options.RequestStop: <the program's error>` | `the program's stop request: <the program's error>` | none; it wraps the program's error |

- **The S4U refusal**, a configuration error that `taskscheduler` returns
  for a non-administrator, drops its record citation: `logon type S4U is
  refused to a user who is not an administrator`.
- **The `failed` event's detail** for a setuid or setgid target is
  `special-mode-bits`, and for no allowed root `no-allowed-root`, where
  both were `error`.

### Adopting it

- Nothing is required by a program that matches no message's text.
- A program that matched any text above, past the symlink refusal's
  prefix, loses the match. Match the sentinel instead, with `errors.Is`,
  and word the remedy for your users: each sentinel's godoc names it.
  For the symlink refusal, `<link> links to <target>` still appears when
  the target resolves.
- A program that started through a link, and treated the failure of
  `CleanupPending` or `KeptBackups` as its sign, gets nil from the first
  and a listing from the second. Call `ResolveTarget`, which still
  refuses, or read `SymlinkInvocationError`.
- A program that reads `TargetPolicy.ExecutablePath` from its own
  setting can wrap the `SymlinkSourcePolicy` refusal with that setting's
  name.
- A consumer of the JSON Lines events that treated `error` as the class
  of a setuid target, or of a missing root, gets the new classes.

### From v1.26.0 to v1.26.1

`v1.26.1` changes no exported API: `make apicheck` reports it compatible
with `v1.26.0`. §26's `go get` above takes the current release. What
changed, and why, is in
[0043-MADR](../decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md).

- **An error names the package once.** A run's error put
  `selfupdate: <product>:` in front of an error that already began with
  the `selfupdate:` prefix, and a wrapped sentinel added one more. Each wrap now
  drops the wrapped error's own leading `selfupdate:` prefix:

  | Case | `v1.26.0` | `v1.26.1` |
  | :--- | :--- | :--- |
  | a refused confirmation | `selfupdate: demo: selfupdate: pass --yes to apply without prompting: selfupdate: confirmation required` | `selfupdate: demo: pass --yes to apply without prompting: confirmation required` |
  | a staged digest the manifest does not list | `selfupdate: demo: selfupdate: staged digest does not match SHA256SUMS: selfupdate: integrity check failed` | `selfupdate: demo: staged digest does not match SHA256SUMS: integrity check failed` |
  | a program started through a link | `selfupdate: demo: selfupdate: refusing to update through a symlink: <link> links to <target>; …` | `selfupdate: demo: refusing to update through a symlink: <link> links to <target>; …` |

  The same holds for every error this module wraps behind a literal
  prefix, such as `selfupdate: archive: …` and `selfupdate: service: …`,
  and for `ErrCheckDeferred`, which reads `selfupdate: check deferred by
  an earlier rate limit: rate limited`. The `--json` result's `error`
  field changes with it.
- **What stays.** A sentinel printed alone keeps its prefix, and
  `errors.Is` and `errors.As` match every sentinel and
  `*SymlinkInvocationError` as before. A wrap whose prefix holds text it
  computes keeps its wrapped text whole, so a backend's binary-mismatch
  refusal still ends `: selfupdate: service: binary mismatch`. A joined
  error drops the prefix of its first part only.

Adopting it:

- Nothing is required by a program that matches errors with `errors.Is`
  or `errors.As`.
- A program, or a test, that matched a whole message's text, or a
  repeated `selfupdate:` prefix in it, loses the match. Match the sentinel
  instead.

### From v1.26.1 to v1.26.2

`v1.26.2` changes no exported API: `make apicheck` reports it compatible
with `v1.26.1`. §26's `go get` above takes the current release. What
changed, and why, is in
[0043-MADR](../decisions/0043-MADR-name-the-package-once-in-wrapped-errors.md)
Amendment A1.

- **A managed install's failure names its phrase once.** `v1.26.1` left
  `managed install failed` twice in the error of a managed install that
  failed and was recovered, and three times when a stop failed under
  `ReplaceBeforeStop`. A line break in the error is shown here as ` ⏎ `:

  | Case | `v1.26.1` | `v1.26.2` |
  | :--- | :--- | :--- |
  | the health check fails | `selfupdate: demo: managed install failed: managed install failed ⏎ unhealthy ⏎ unhealthy` | `selfupdate: demo: managed install failed ⏎ unhealthy ⏎ unhealthy` |
  | with `ReplaceBeforeStop`, the stop fails and the service still runs | `selfupdate: demo: managed install failed: managed install failed ⏎ selfupdate: stop service: managed install failed ⏎ stop refused` | `selfupdate: demo: managed install failed ⏎ selfupdate: stop service: stop refused` |

  A reconcile failure, and a stop that fails after the service went
  down, change the same way. The `--json` result's `error` field changes
  with it.
- **What stays.** `errors.Is` matches `ErrManagedInstall` and each cause
  as before. A stop that fails while the service still runs, with
  nothing replaced, keeps its text:
  `selfupdate: demo: stop service: managed install failed ⏎ <cause>`.

Adopting it:

- Nothing is required by a program that matches errors with `errors.Is`.
- A program, or a test, that matched a managed install's whole message
  loses the match. Match `ErrManagedInstall` instead.

### From v1.26.2 to v1.26.3

`v1.26.3` changes no exported API: `make apicheck` reports it compatible
with `v1.26.2`. §26's `go get` above takes the current release. What
changed, and why, is in
[0045-MADR](../decisions/0045-MADR-move-toolchain-to-go-1-27-4-and-floor-to-1-26-11.md).

- **The floor is Go 1.26.11.** Go 1.26.10 and 1.27.3 carry GO-2026-6859,
  in `net/http`, which `govulncheck` reaches through `GitHubSource`'s
  client. `go get` of `v1.26.3` raises a `go 1.26.10` line to
  `go 1.26.11`.
- **The toolchain is Go 1.27.4,** the `toolchain` line. CI builds with
  it, and so do the publish workflow's release tools for a caller that
  pins `v1.26.3`. CI's `go126` job tests the floor, 1.26.11.

Adopting it:

- **Build your program with Go 1.27.4 or 1.26.11.** The fix reaches your
  binary only through your own toolchain: a `toolchain go1.27.4` line,
  or your build host's Go.
- **A program on exactly Go 1.26.10** with `GOTOOLCHAIN=local` moves to
  1.26.11 or later to build against `v1.26.3`; the `go` command
  otherwise selects it.
- **Move your workflow pins to `v1.26.3`,** so that the publish workflow
  builds its release tools with 1.27.4.
- Nothing else is required.

### From v1.26.3 to v1.26.4

`v1.26.4` changes no exported API: `make apicheck` reports it compatible
with `v1.26.3`. §26's `go get` above takes the current release. What
changed, and why, is in
[0047-MADR](../decisions/0047-MADR-move-toolchain-to-go-1-27-5.md).

- **The floor is Go 1.26.12.** Go 1.26.11 and 1.27.4 carry GO-2026-7049,
  GO-2026-7051 and GO-2026-7052, in `net/http`, which `govulncheck`
  reaches through `GitHubSource`'s client. `go get` of `v1.26.4` raises a
  `go 1.26.11` line to `go 1.26.12`.
- **The toolchain is Go 1.27.5,** the `toolchain` line, which also fixes
  GO-2026-7037, GO-2026-7038 and GO-2026-7039 in the standard library. CI
  builds with it, and so do the publish workflow's release tools for a
  caller that pins `v1.26.4`. CI's `go126` job tests the floor, 1.26.12.

Adopting it:

- **Build your program with Go 1.27.5 or 1.26.12.** The fix reaches your
  binary only through your own toolchain: a `toolchain go1.27.5` line, or
  your build host's Go.
- **A program on exactly Go 1.26.11** with `GOTOOLCHAIN=local` moves to
  1.26.12 or later to build against `v1.26.4`; the `go` command otherwise
  selects it.
- **Move your workflow pins to the commit of `v1.26.4`,** so that the
  publish workflow builds its release tools with 1.27.5.
- Nothing else is required.

### From v1.26.4 to v1.27.0

`v1.27.0` changes no exported API: `make apicheck` reports it compatible
with `v1.26.4`. §26's `go get` above takes the current release. What
changed, and why, is in
[0048-MADR](../decisions/0048-MADR-accept-release-notes-in-the-publish-workflow.md).

- **The publish workflow takes an optional `release-notes-file` input,**
  a path in your repository. The file is read at the tagged commit,
  checked before any release is created, and put at the top of the
  release's notes, above the notes GitHub generates. A caller that sets
  nothing gets the release it gets today.

Adopting it:

- **Move your workflow pins to the commit of `v1.27.0`** to use the new
  input; a caller that does not need it may stay on its pin.
- Nothing else is required.

### Check

- `go build ./...`, `go vet ./...` and `go test ./...` pass.
- `go list -m github.com/maccavelli/go-selfupdate-lib` gives `v1.26.4`.
