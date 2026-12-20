---
status: in-progress
date: 2026-12-19
associated-madr: "0048-MADR-accept-release-notes-in-the-publish-workflow.md"
---
# Implement the publish workflow's release notes file input

Associated MADR: [0048-MADR-accept-release-notes-in-the-publish-workflow.md](0048-MADR-accept-release-notes-in-the-publish-workflow.md)

**Owner rulings, 2026-12-18:** "Add a notes input to go-selfupdate-lib
(Recommended)" (MADR row N3); "Prepend the file (Recommended)" (row N5: C1,
the caller's notes first, then the generated compare link); "Rehearse in a
scratch repository (Recommended)" (row N29). No row is open. The MADR stays
`proposed` until the owner accepts it.

**Order in the program.** This repository builds and the owner tags
`v1.27.0`. Then mcp-server-duckduckgo's 0019 PLAN, Phase 3, moves its pins
and passes its notes file. Nothing here depends on another repository.

Nothing runs until the MADR is `accepted` with no open row, this plan is
approved, and the owner says `proceed`.

**Approved, 2026-12-19.** Owner ruling, quoted: "Accept 0048; build it (Recommended)". The MADR is `accepted`; this plan is approved and `in-progress`. The owner's scratch rehearsal repository and the tag `v1.27.0` are not yet authorised: each happens on the owner's word.

## Goal

* `publish-selfupdate-release.yml` takes an optional `release-notes-file`.
  When it is set, the file is read at the tag's commit, checked, and passed
  as `--notes-file`. When it is not set, the release is created exactly as
  today.
* `v1.27.0` is ready for the owner to tag.

## Scope

In scope: `.github/workflows/publish-selfupdate-release.yml`; the new
`scripts/release_notes.py` and `scripts/release_notes_test.py`;
`scripts/workflow-shape_test.sh` (new assertions); `.github/workflows/ci.yml`
("Verify the workflow contract" gains one line); `CHANGELOG.md`;
`docs/architecture.md`; `docs/guides/building-releases.md`; the migration
guide's new section; `README.md`'s workflow bullet (`:148`) if it lists the
inputs; and the post-tag pointer commit (MADR row N24).

Out of scope: `scripts/gate.sh` (MADR row N25); the sign job; the build
workflow; every caller's pin (row N23); Go code; Windows runs (row N28); the
uncommitted `.gitignore:19` line (row N31); the tag and every push, which
are the owner's.

## Rules

* One heavy run per host at a time.
  `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- <cmd>` runs on
  this macOS machine; `run-on-host --need linux -- <cmd>` runs on the Linux
  machine after `pick-host`. Linux means native, not WSL.
* Edits are made by Python script, each asserting its old string's count;
  the result is read back. No shell scripting, no `shell=True`.
* Stage by path; never stage `.gitignore` (row N31).
  `git commit --no-edit` only, after `make check-records` and
  `make markdownlint`. No push, no tag.
* Nothing committed names a host, account or real absolute path.

## Implementation Steps

### Phase 0: re-ground

1. Re-read at HEAD every line the MADR cites:
   `publish-selfupdate-release.yml:12-62`, `:175-180`, `:210`, `:217-226`,
   `:228-264`, `:266-275`, `:345-378`, `:385-405`; `ci.yml:252`, `:304-320`;
   `scripts/gate.sh:97-104`, `:173`; the E5 caller lines. Any difference is a
   deviation.
2. Row N32: read `gh`'s `release create` source at v2.81.0 (how
   `--notes-file` and `--generate-notes` build the request) and GitHub's REST
   documentation for "Create a release" (`generate_release_notes` with a
   `body`) and the body limit. Record the URLs and the quoted sentences. A
   difference from MADR E8 or E9 stops the build for the owner. For row N5,
   this step confirms that `gh` and GitHub prepend the supplied body to the
   generated notes; if they do not, the phase stops.
3. Read the `ubuntu-24.04` runner image's software list for its `python3`
   version (E10). Below 3.12 is a deviation.
4. Confirm `git status` shows only `.gitignore` modified (row N31). Any
   other change stops the build.
5. Exit: every cited line matches or is recorded; N32's reading is pasted in.

### Phase 1: the input, the script and the workflow (one commit)

1. `scripts/release_notes.py` (Python 3.12, standard library only):
   `release_notes.py --root DIR --path REL --out FILE --github-output FILE`.
   It applies rows N6 to N14 in that order and prints one refusal line
   `publish-selfupdate-release: release notes file <path>: <reason>`, exit 1.
   On success it copies byte-for-byte to `--out`, appends `path=<out>` to
   `--github-output`, exit 0. Usage errors exit 2.
2. The workflow: the input of MADR Decision Outcome item 1; the checkout
   step (item 2) and the check step `id: notes` (item 3), both under
   `if: inputs.release-notes-file != ''`, placed between "Refuse an existing
   release" and "Download the staged release artifact"; the create step's
   `NOTES_PATH` env and the one conditional `args+=(--notes-file
   "$NOTES_PATH")` after the `:358` line (item 4). Comments cite 0048-MADR.
3. `scripts/workflow-shape_test.sh`: the header lists the new assertions,
   and its Python adds them (the table below, S-rows).
4. `ci.yml` "Verify the workflow contract": add
   `python3 scripts/release_notes_test.py`.
5. Docs (row N24): `CHANGELOG.md` `## Unreleased` / `### Added`;
   `docs/architecture.md` Release workflow (the input list at `:679-683`
   and the ordered steps); `docs/guides/building-releases.md` section 4
   (the input, with a two-line example) and section 9 (one table row per
   refusal reason); the `docs/README.md` rows are already present.

Exit: no blocker; rows N1, N3, N4, N6 to N14, N16 to N20, N24 and N25 each
have their change; `git diff --stat` names only in-scope files.

### Phase 2: tests, and each seen to fail

| Row | Test | Plant (scratch copy through `scripts/plant-copy.sh`) |
| :-- | :--- | :--- |
| N1 | S1: input `required: false`, `type: string`, `default: ''`; both new steps carry the `if`; the `:358` `args` line unchanged; `--notes-file` only under `[ -n "$NOTES_PATH" ]` | drop the check step's `if:`; the shape test fails naming it |
| N3 | S2: the checkout's `repository` is `${{ github.repository }}`, `ref` is `${{ github.sha }}` | set `ref` to `main` |
| N4 | S3: checkout path `.release-notes-source`, `persist-credentials: false`, order after "Refuse an existing release", before the download; `check-workflows.sh --rule pins` | move the checkout after the download |
| N6 | cases `absolute`, `dotdot`, `dot_component`, `empty_component`, `backslash`, `charset`, `too_long` | remove the `..` rule from `release_notes.py`; `dotdot` fails |
| N7 | cases `symlink_file`, `symlink_parent` | remove the link check |
| N8 | cases `missing`, `directory` | accept a directory |
| N9 | cases `empty`, `blank` | strip nothing before the empty test |
| N10 | cases `over_limit`, `at_limit` | cap set to 65,537 |
| N11 | cases `not_utf8`, `nul` | decode with `errors="replace"` |
| N12 | case `bom` | remove the BOM check |
| N13 | case `lfs_pointer` | remove the LFS check |
| N14 | cases `copy_exact`, `crlf_kept`, `output_line` | normalise line ends on copy |
| N16 | S4: the check step precedes the create step; neither new step has `continue-on-error` | add `continue-on-error: true` to the check step |
| N17 | `check-workflows.sh --rule expressions` | put `${{ inputs.release-notes-file }}` in the check step's `run:` |
| N18 | S1's unchanged-lines check; `release-latest-flag_test.sh` | change `--latest=false` on the prerelease line |
| N19 | S5: no sign-job step names the input; `.release-notes-source` is not under `staging/` | add a notes step to the sign job |
| N20 | S6: the publish step's `args` carry no `--notes` | add `--notes-file` to the publish step |
| N25 | S7: CI's "Verify the workflow contract" runs `python3 scripts/release_notes_test.py` | remove that line from a copy of `ci.yml` |
| N22 | `scripts/check-release-tag.sh v1.27.0` exit 0 (Phase 5 step 1); the tag's CI | — (existing test) |
| N24 | `make docs-check`, `make check-records`, `make markdownlint`, `python3 scripts/check_versions.py .`, each exit 0 (Phases 3 and 5) | — (existing checks) |
| N26 | this table's plants, all run | — |
| N27 | Phase 3 steps 1 and 2, exit statuses pasted | — |
| N30 | Rollout and Rollback below; nothing to test before a tag | — |
| N31 | Phase 0 step 4 and Phase 4: `git diff --cached --name-only` does not list `.gitignore` | — |
| N32 | Phase 0 step 2's quoted reading | — |

The unit cases run against temporary directories that the test builds. Every
failed case prints `FAIL <case>: <want>, got <got>` and the run goes on to the
next case. Each plant is applied to a scratch copy, never the tree. The
execution record pastes each failure line.

Exit: `python3 scripts/release_notes_test.py` and
`scripts/workflow-shape_test.sh` exit 0 on the tree; every plant exits
non-zero naming its case.

### Phase 3: gates

1. This macOS machine:
   `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- make gate`
   ends `overall=0` (row N27).
2. The Linux machine, after `pick-host`, one at a time:
   `run-on-host --need linux -- scripts/workflow-shape_test.sh`,
   `run-on-host --need linux -- scripts/check-workflows.sh`,
   `run-on-host --need linux -- python3 scripts/release_notes_test.py`, with
   PyYAML from `scripts/requirements-workflow-check.txt` as CI installs it.
3. `actionlint`, `scripts/check-workflows_test.sh`, `make check-records`,
   `make markdownlint`, `make docs-check`, `make disclosure-check`,
   `python3 scripts/check_versions.py .`. Capture each exit status before any
   filter.

Exit: no blocker; every decided row tested; every plant caught.

### Phase 4: stage and hand to the owner

Stage by path (never `.gitignore`); show `git diff --cached --stat`. The
owner commits and pushes. CI on that push is the final check: "Verify the
workflow contract" runs the new test and the shape test; every job passes.

### Phase 5: the release (on the owner's word only)

1. **Pre-tag commit:** `## Unreleased` becomes `## v1.27.0 - <date>`; the
   guide gains `### From v1.26.4 to v1.27.0` (no exported API change;
   `make apicheck` compatible with `v1.26.4`; the new input; a caller moves
   its pins to the new commit to use it). `scripts/check-release-tag.sh
   v1.27.0` exit 0 (row N22).
2. The owner tags `v1.27.0`. If the tag date differs from the heading's,
   the heading changes in the same commit as step 3.
3. **Post-tag pointer commit** (row N24), with the tag's commit from
   `git ls-remote origin 'refs/tags/v1.27.0^{}'`: the current-release
   pointers to `v1.26.4` / `70358cb` in `README.md`, `docs/architecture.md`,
   `docs/guides/building-releases.md` and the migration guide, re-grounded
   at HEAD, move; history stays. Exit: `git grep` for `v1.26.4` outside the
   records finds only history; `check_versions.py`, `make docs-check`,
   `make check-records` and `make markdownlint` exit 0.
4. The tag's CI passes. Tell the coordinator the tag's commit SHA for
   mcp-server-duckduckgo's pin move.
5. Row N29, the owner's ruling "Rehearse in a scratch repository
   (Recommended)": the owner sets up a scratch GitHub repository; a
   rehearsal tag there calls the publish workflow at the candidate commit
   (the post-tag pointer commit's parent or the tagged commit, as the owner
   names it). The repository, the tag and the release each happen on the
   owner's word, in that turn. The rehearsal must pass, the body read back
   with `gh release view <tag> --json body` holding the notes first and the
   generated part after, before any caller (including mcp-server-duckduckgo)
   relies on the input. Tell the coordinator the result.

## Verification

* **V1:** the workflow at HEAD has no notes input (MADR E1).
* **V2:** every unit case and shape assertion passes; every plant is
  caught.
* **V3:** `make gate` `overall=0`; the Linux runs exit 0; `actionlint` and
  `check-workflows.sh` exit 0.
* **V4:** CI on the owner's push passes.
* **V5:** open until the owner tags; then the tag's CI and the N29
  rehearsal.

## Rollout and Rollback

Callers pin commits, so nothing changes for any caller until it moves its
pin. Before the tag, revert by a new commit; after it, fix in a further
release. No history is rewritten.

## Execution Record

~~Nothing executed.~~ Build pass 1, 2026-12-19: Phases 0 to 3 executed; Phase 4
(staging), Phase 5 and the N29 rehearsal not started.

* **Phase 0 (re-ground), 2026-12-19.** Every cited line of
  `publish-selfupdate-release.yml` matches HEAD (`:12-62`, `:175-180`,
  `:210`, `:217-226`, `:228-264`, `:266-275`, `:345-378`, `:385-405`);
  `ci.yml` and `gate.sh` read as cited. `git status` held `.gitignore` and
  `docs/README.md` (the 0048 index rows, this record's own).
  * **N32, E8, read.** `gh` v2.81.0 `pkg/cmd/release/create/create.go`
    (`https://raw.githubusercontent.com/cli/cli/v2.81.0/pkg/cmd/release/create/create.go`):
    `--notes-file` sets `opts.Body` to the file's text; `createRun` sets
    `params["body"] = opts.Body` and, with `--generate-notes`,
    `params["generate_release_notes"] = true`; the `--notes` help reads
    "Additional release notes can be prepended to automatically generated
    notes by using the `--notes` flag." GitHub's REST page
    (`https://docs.github.com/en/rest/releases/releases#create-a-release`):
    "If `body` is specified, the body will be pre-pended to the
    automatically generated notes." E8 and N5 hold. The HTTP encoding of
    `params` was not read.
  * **N32, E9, read.** The same REST page states no limit on the release
    body, and has no "125,000" or "too long" text. E9's figure is therefore
    unconfirmed, not contradicted; N10's 65,536-byte cap is below it and
    stands. Reported to the owner as a decision.
  * **E10, read.** The `ubuntu-24.04` image readme
    (`https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2404-Readme.md`),
    image version 20261129.29.1: "Python 3.12.3". Holds.
* **Phase 1, 2026-12-19.** Built: `scripts/release_notes.py`,
  `scripts/release_notes_test.py`, the workflow's input, notes checkout,
  `id: notes` check step and the create step's `NOTES_PATH` and one
  conditional `--notes-file`; the shape test's new assertions; the one line
  in CI's "Verify the workflow contract"; `CHANGELOG.md`
  (`## Unreleased`, `### Added`), `docs/architecture.md`,
  `docs/guides/building-releases.md` (section 4 bullet, 16 refusal rows in
  section 9) and the `README.md` paragraph.
  * **Amendment (changelog).** `scripts/check_versions.py` requires the
    newest `CHANGELOG.md` section, `## Unreleased` included, to state
    "requires Go 1.26.12," and "tested with Go 1.27.5,". The Unreleased
    section gains an `### Unchanged` line that says so, and goes with the
    section when it is renamed at the pre-tag commit.
* **Phase 2, 2026-12-19.** `python3 scripts/release_notes_test.py`: 23 cases
  pass. Every plant of the table was applied to a scratch copy and failed;
  the failure lines are in the hand-back's evidence log
  (N6 `FAIL dotdot`, N7 `FAIL symlink_parent`, N8 `FAIL directory`,
  N9 `FAIL blank`, N10 `FAIL over_limit`, N11 `FAIL not_utf8`,
  N12 `FAIL bom`, N13 `FAIL lfs_pointer`, N14 `FAIL crlf_kept`; shape test
  `FAIL` naming the check for N1, N3, N4, N16, N18, N19, N20, N25;
  N17 `check-workflows.sh --rule expressions`: "${{ }} inside a run script
  (use env:)", exit 1).
* **Phase 3, 2026-12-19.** `make gate` ended `overall=0` on the Linux
  machine (the brief routed it there; the plan names this macOS machine).
  On the Linux machine, each exit 0: `scripts/workflow-shape_test.sh`,
  `scripts/check-workflows.sh`, `python3 scripts/release_notes_test.py`.
  On this macOS machine, each exit 0: `actionlint`,
  `scripts/check-workflows_test.sh`, `make check-records`,
  `make markdownlint`, `make docs-check`, `make disclosure-check`,
  `python3 scripts/check_versions.py .`.
* **Deviation (Phase 3 host), 2026-12-19.** Phase 3's `make gate` ran on the
  Linux machine, not this macOS machine as the plan names, because the
  coordinator routed it there for host contention (other streams' heavy runs
  held this macOS machine). The gate's result does not depend on the host.
* **Build pass 2, 2026-12-19 (fix pass after code review).**
  * `scripts/release_notes.py` `check_file` now catches `NotADirectoryError`
    with `FileNotFoundError`: a path through a regular file is the one-line N8
    refusal, not a traceback. New case `parent_is_file`.
  * `scripts/release_notes_test.py`: each case is guarded; an exception in a
    case prints `FAIL <case>: raised ...` and the run goes on.
  * MADR: N25's "(unittest)" wording corrected; E8 and E10 marked read; E9
    marked unconfirmed, not contradicted (N32 not triggered).
  * The CHANGELOG `### Unchanged` line is kept: `check_versions.py` requires
    it (the coordinator's default, already recorded as the Phase 1
    amendment above).
* **Phase 4, 2026-12-19.** Code review of pass 1 (FIX REQUIRED, one Important:
  `NotADirectoryError`, row N8) closed by build pass 2. Committed `b22992b` by
  the coordinator under the owner's session grant, `.gitignore` left out, and
  pushed to `main` (`fd82daf..b22992b`); the Docs workflow passed on it.
* **N29 rehearsal, 2026-12-19.** Owner: "proceed with creating
  go-selfupdate-lib-rehearsal", then "push both rehearsal tags when it's
  ready". The coordinator created the public scratch repository
  `maccavelli/go-selfupdate-lib-rehearsal` and enabled immutable releases
  through the REST endpoint `PUT /repos/{owner}/{repo}/immutable-releases`
  (read back `{"enabled":true}`). Its `main` (`f09440c`) holds a minimal
  caller: two workflows calling `build-selfupdate-release.yml` and
  `publish-selfupdate-release.yml` pinned to `b22992b`, `sign: false`.
  * Case A, tag `v0.0.1` with `release-notes-file:
    docs/release-notes/v0.0.1.md` (first line `REHEARSAL-NOTES-MARKER 0048`):
    run passed. `gh release view v0.0.1 --json body,isImmutable` read the
    marker line and the caller's paragraph first, then GitHub's generated
    `**Full Changelog**` line; `isImmutable` true, not a draft;
    `gh release verify v0.0.1` exit 0 (two assets attested). N5 (prepend) is
    confirmed on GitHub.
  * Case B, tag `v0.0.2`, no `release-notes-file`: run passed. The body is the
    generated `**Full Changelog**` line alone; `isImmutable` true;
    `gh release verify v0.0.2` exit 0. Callers that pass no input keep
    today's behaviour.
  * The rehearsal ran at `b22992b`, not at the post-tag pointer commit's
    parent named by Phase 5 step 5: the pre-tag commit changes only
    `CHANGELOG.md` and the guide. Phase 5 confirms
    `git diff b22992b <tagged commit> -- .github/workflows/` is empty before
    the tag; a non-empty diff reruns the rehearsal on a new tag name.
* **Phase 5 step 1, 2026-12-19.** Owner: "Pre-tag commit; tag when CI green
  (Recommended)". The pre-tag commit (`3bc0f45a663c5b2b0a476de0c707054725a09640`)
  changes `CHANGELOG.md` (`## v1.27.0 - 2026-12-19`) and the migration guide
  (`### From v1.26.4 to v1.27.0`) only. `git diff b22992b -- .github/workflows/`
  is empty; `scripts/check-release-tag.sh v1.27.0` exits 0.
* **Phase 5 steps 2 to 4, 2026-12-19.** Owner: "Pre-tag commit; tag when CI
  green (Recommended)". The tag `v1.27.0` is annotated: tag object
  `9771c5eaa682ddf0fd3a50eae6730a05d4ff9db1`, peeled commit
  `3bc0f45a663c5b2b0a476de0c707054725a09640` (`git ls-remote origin
  'refs/tags/v1.27.0^{}'`). The tag's CI run `50573561830` is green. Step 3
  (the post-tag pointer commit, row N24) moves the current-release pointers
  to `v1.27.0` / `3bc0f45`; the history lines stay.

* **Record pass 1, 2026-12-18.** Records only. Rows N5 and N29 are open and
  put to the owner.
* **Record pass 2, 2026-12-18.** Records only. The owner ruled N5 ("Prepend
  the file (Recommended)") and N29 ("Rehearse in a scratch repository
  (Recommended)"). No row is open.
