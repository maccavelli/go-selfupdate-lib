---
status: accepted
date: 2026-12-19
decision-makers: owner
consulted: "this repository at fd82daf, read only; the fleet repositories' workflows that call publish-selfupdate-release.yml, read only; mcp-server-duckduckgo's uncommitted 0019 pair (record pass 3), read only"
informed: "the fleet programs that call this module's release workflows: mcp-server-duckduckgo, gobble-cli, magic-cli-remote and prepare-commit-msg"
---
# Accept an optional release notes file in the publish workflow

## Context and Problem Statement

**Accepted, 2026-12-19.** Owner ruling, quoted: "Accept 0048; build it (Recommended)". The option read: "Accept the record now and start the build. You create the scratch rehearsal repository before its rehearsal step, and tag v1.27.0 on your word." Rows N5 and N29 stand.

mcp-server-duckduckgo must put two statements into the notes of its `v1.5.0`
release as the release is created: the Windows crash risk of golang/go#81238
in a binary built with Go 1.27.5, and a breaking change since its `v1.4.0`
(mcp-server-duckduckgo
`docs/decisions/0019-MADR-move-fleet-to-magictools-and-adopt-go-mcp-lib-v0-2-0.md`,
rows L1, L2 and L8). That record's owner ruling L8, "Write the notes before
publishing (Recommended)", rules out editing the release after it is
published. It publishes through this module's reusable workflow, which
accepts no notes.

**Owner ruling, 2026-12-18**, quoted: "Add a notes input to
go-selfupdate-lib (Recommended)": "A go-selfupdate-lib record adds an
optional notes-file input to the publish workflow, then duckduckgo moves its
pin. Cost: a small record and change in go-selfupdate-lib (used by other
fleet repos), a release there, and a pin move here." This record is that
record. Row N3 records the ruling.

The question: what does the notes input look like, how does it combine with
the notes GitHub generates, what does the workflow refuse, and how does it
reach callers without changing what any existing caller gets?

**Evidence index.** Read on 2026-12-18 at HEAD `fd82daf`, on `main`, level
with `origin/main`, unless it says otherwise. The tree held one uncommitted
line that is not this record's: `.gitignore:19` `.gobble/` (row N31).

* **E1, the inputs [read].** `publish-selfupdate-release.yml:12-62` declares
  `artifact-name`, `products-json`, `platforms-json`, `extra-assets-json`
  (required), `prerelease-channels-json` (default `'[]'`), `sign` (default
  `false`), `note-verifier-key` (default `''`) and the secret
  `SELFUPDATE_NOTE_KEY`. A search of the file for "notes" finds the create
  step's `:358` alone, outside comments. There is no notes input.
* **E2, the create step [read].** `:345-378` builds
  `args=(--draft --verify-tag --generate-notes)` (`:358`), adds
  `--prerelease --latest=false` for a suffixed tag (`:359-361`) and
  `release-latest-flag.sh`'s flag for a backport (`:362-370`), runs
  `gh release create "$TAG" "${args[@]}"` (`:371`), then uploads every file
  under `staging/` (`:374-378`). `:385-405` publishes the draft with
  `gh release edit "$TAG" --draft=false` and the latest flag again;
  `:407-437` waits up to 120 s for immutability and `gh release verify`.
* **E3, the job never checks the caller out [read].** `:266-270`: "No
  checkout of the CALLING repository is added here. actions/checkout
  defaults to clean: true, which removes untracked files, and staging/
  holds the downloaded, validated release assets." The tools checkout goes
  to `.core-lib-release-tools` (`:217-226`). The first release mutation is
  `gh release create` (`:371`); every check before it runs on the tag ref,
  through `env:` (`:228-235`), after the tag check (`:236-248`) and the
  existing-release refusal (`:255-264`).
* **E4, the workflow's own tests [read].** CI's "Verify the workflow
  contract" step (`ci.yml:304-320`) runs `scripts/check-workflows.sh` (rules
  `expressions`, `gh-repo`, `permissions`, `pins`) and
  `scripts/workflow-shape_test.sh`, which reads the workflows as YAML with
  PyYAML in a hash-pinned venv and holds the publish workflow's step order and
  the sign job's shape. `actionlint` v1.7.12 runs at `ci.yml:252`. The full
  gate's script step runs every `scripts/*_test.sh` (`scripts/gate.sh:97-104`,
  `:173`), not `*_test.py`. `scripts/plant-copy.sh` makes a scratch copy with
  one planted break (AGENTS.md, Pre-add checks).
* **E5, the callers [read-only search of every `.github/workflows` file
  under the fleet's Go repositories for `publish-selfupdate-release.yml`].**

  | Caller | Line | Pin |
  | :--- | :--- | :--- |
  | mcp-server-duckduckgo | `ci.yml:56` (build workflow `:41`) | `70358cb2fdef26c66c2e7fb1d16d0829f44c409b`, `v1.26.4` |
  | gobble-cli | `ci.yml:205` | the same |
  | magic-cli-remote | `ci.yml:818` | the same |
  | prepare-commit-msg | `ci.yml:133` | the same |
  | mcp-server-magictools | `ci.yml:530` | mcplib's copy, `8d4d89f…`, mcplib `v1.4.1` |
  | mcp-server-recall | `ci.yml:351` | mcplib's copy, the same |
  | mcp-server-socratic-thinker | `ci.yml:353` | mcplib's copy, the same |

  This repository's own `build-selfupdate-release.yml:4` names the publish
  workflow in a comment only. Every caller pins a full commit SHA, so a new
  commit here reaches a caller only when it moves its pin.
* **E6, releases of this module [read].** The newest tag is `v1.26.4`
  (`70358cb`). `CHANGELOG.md` has one `## vX.Y.Z - date` section per release,
  newest first (`:11`). This module publishes no GitHub release: 0030-MADR
  was rejected (`0030-MADR-publish-github-release-on-tag.md:103-105`), so a
  release here is a tag, and no run of this repository ever exercises the
  publish workflow against GitHub. Its first live use is a caller's tag.
* **E7, what `--generate-notes` gives the fleet [read].**
  `0030-MADR-publish-github-release-on-tag.md:54-56`: the owner commits
  straight to `main`, so GitHub's generated notes list no pull requests and
  give only a "Full Changelog" compare link.
* **E8, how `gh` combines the flags ~~[not verified]~~ [read, 2026-12-19:
  PLAN Phase 0 confirmed it from `gh` v2.81.0 `create.go` and the REST page;
  see the PLAN's Execution Record].** GitHub's REST
  documentation for "Create a release" describes `generate_release_notes`
  as prepending a supplied `body` to the generated notes, and `gh release
  create` sends `--notes-file`'s text as that `body`. Neither was read or
  probed in this pass, and this host's `gh` was not run. The PLAN's Phase 0
  reads `gh`'s source at the workflow's minimum version (2.81.0, `:210`) and
  the REST documentation; row N32.
* **E9, the release body limit ~~[not verified]~~ [unconfirmed, not
  contradicted, 2026-12-19].** GitHub refuses a release
  body above a fixed character limit (125,000 characters is the commonly
  cited figure). ~~Not read here; Phase 0 reads it (row N32).~~ Phase 0 read
  GitHub's REST page for "Create a release": it states no limit, so the figure
  is neither confirmed nor contradicted. This is the coordinator's reading,
  reported to the owner on 2026-12-19; it is not an owner ruling. N10's
  65,536-byte cap is decided independently of E9 and stands. Row N32's stop
  condition is "a difference from E9"; an unconfirmed figure is not a
  difference, so it is not triggered.
* **E10, the runner's Python ~~[not verified here]~~ [read, 2026-12-19: PLAN
  Phase 0 read the `ubuntu-24.04` image readme, "Python 3.12.3"; holds].** The publish job runs on
  `ubuntu-24.04` (`:180`), whose `python3` is 3.12, the fleet's floor for
  scripts. Phase 0 re-reads the runner image's software list.

## Decision Drivers

* **No existing caller changes.** A caller that moves its pin and sets no
  notes gets byte-for-byte the release it gets today (E2).
* **Nothing is published or created before every check passes** (E3).
* **The notes are the caller's committed text at the tagged commit**, the
  same commit whose assets are released, not text from another ref.
* **No attacker-chosen text reaches a shell script** (0003-MADR D8;
  `check-workflows.sh` `expressions`).
* **The owner's L8 ruling in mcp-server-duckduckgo:** no edit after
  publication.
* **Python 3.12 standard library for new logic** (fleet rule); no new
  third-party action and no new module.
* **Tags are the owner's.**

## Considered Options

For the form of the input:

* **F1. `release-notes-file`, a path in the caller's repository, read at
  the tagged commit** (the owner's ruling).
* **F2. `release-notes`, the text itself as a string input.**
* **F3. A notes file inside the staged artifact.**

For how the file combines with `--generate-notes` (row N5, decided: C1):

* **C1. Prepend:** `--notes-file` with `--generate-notes`; GitHub puts the
  file's text above the generated notes (E8).
* **C2. Append:** fetch the generated notes first
  (`gh api repos/{repo}/releases/generate-notes`), write the file's text
  after them, and create with `--notes-file` alone.
* **C3. Replace:** a notes file drops `--generate-notes`.
* **C4. A mode input** choosing among C1 to C3, default C1.

## Decision Outcome

Chosen option: **"F1"**, because it is the owner's ruling and it keeps the
notes in the caller's history at the very commit the release is built from.
F2 puts each release's text into the caller's workflow file. F3 changes the
staged-set contract, which the verifier holds exactly (E2: every staged file
is uploaded as an asset).

For the combination, **C1** (row N5, the owner's ruling "Prepend the file
(Recommended)"). C1 is one flag on the existing command: the create step's
`args` line stays as it is, and the caller's statements come first. Under E7
the generated part is a compare link. C2 needs an extra API call and file
assembly. C3 loses the compare link. C4 adds a second input for a choice no
caller has asked for.

Under F1:

1. **Input.** `release-notes-file`, `type: string`, `required: false`,
   `default: ''`: a path relative to the caller's repository root.
2. **Read.** Only when the input is set, a step checks the caller out at the
   tag's commit (`ref: ${{ github.sha }}`, `fetch-depth: 1`,
   `persist-credentials: false`) into `.release-notes-source`, a sibling of
   `staging/` and `.core-lib-release-tools`. It is pinned to the same
   `actions/checkout` commit as the tools checkout. It runs after "Refuse an
   existing release" and before the artifact download, so E3's concern about
   `clean: true` does not arise: the checkout writes only its own directory.
3. **Check.** A step `id: notes` runs
   `python3 .core-lib-release-tools/scripts/release_notes.py` with the input
   through `env:`. The script applies rows N6 to N14, copies the file
   byte-for-byte to `$RUNNER_TEMP/release-notes/notes.md`, and writes
   `path=<that file>` to `$GITHUB_OUTPUT`. On a refusal it prints one line,
   `publish-selfupdate-release: release notes file <path>: <reason>`, and
   exits 1. Nothing has been created at that point.
4. **Create.** The create step reads `NOTES_PATH: ${{
   steps.notes.outputs.path }}`, which is empty when the steps were skipped,
   and adds `--notes-file "$NOTES_PATH"` to `args` only when `NOTES_PATH` is
   not empty. The `args=(--draft --verify-tag --generate-notes)` line and
   every other line of the step are unchanged (C1).
5. **Release.** `v1.27.0`: a new optional input is an addition, and no Go
   API changes. Tagged by the owner. mcp-server-duckduckgo then moves its pins
   (row N23).

### State table

| # | Input or condition | Status | Outcome and the check that pins it |
| :-- | :--- | :--- | :--- |
| N1 | the input absent or `''`: every caller that moves its pin and sets no notes | decided | the checkout and check steps are skipped by `if: inputs.release-notes-file != ''`; `NOTES_PATH` is empty; `gh release create` gets exactly today's arguments. Pinned by the shape test: the input is `required: false`, `type: string`, `default: ''`; both new steps carry that `if`; the `args=(--draft --verify-tag --generate-notes)` line is unchanged; `--notes-file` is added only under `[ -n "$NOTES_PATH" ]` |
| N2 | callers that stay on `70358cb`, and the mcplib callers (E5) | out of scope | they pin a commit; nothing here reaches them until they move. magictools, recall and socratic-thinker call mcplib's copy, not this workflow |
| N3 | the input's form | decided | F1, the owner's ruling of 2026-12-18 ("Add a notes input to go-selfupdate-lib (Recommended)"): a file path in the caller's repository, read at the tagged commit. Pinned by the shape test: the checkout's `ref` is `${{ github.sha }}` and its `repository` is `${{ github.repository }}` |
| N4 | where and when the file is read | decided | a shallow checkout to `.release-notes-source`, `persist-credentials: false`, the pinned `actions/checkout` commit, after "Refuse an existing release" and before "Download the staged release artifact"; not under `staging/`. Pinned by the shape test (step order, path, `persist-credentials`) and `check-workflows.sh --rule pins` |
| N5 | how the file combines with `--generate-notes` | decided | C1, the owner's ruling of 2026-12-18, quoted: "Prepend the file (Recommended)". The caller's notes come first, then the generated compare link. Phase 0 confirms that `gh` and GitHub prepend the body to the generated notes (E8, row N32); the phase stops if they do not. Pinned by the shape test (S1: the `args=(--draft --verify-tag --generate-notes)` line unchanged, `--notes-file` added beside it) and, live, by the N29 rehearsal reading the body back |
| N6 | the path's syntax: absolute; a `..`, `.` or empty component; a backslash; a character outside `A-Z a-z 0-9 . _ / -`; longer than 255 bytes | decided | refused, exit 1, one line naming the rule, before the checkout is read. Pinned by `release_notes_test.py` cases `absolute`, `dotdot`, `dot_component`, `empty_component`, `backslash`, `charset`, `too_long` |
| N7 | the path, or any directory on it, is a symbolic link | decided | refused, so no path leads outside the checkout. Pinned by cases `symlink_file`, `symlink_parent` |
| N8 | the file is missing at the tagged commit, or is not a regular file | decided | refused. Pinned by cases `missing`, `directory` |
| N9 | the file is empty, or holds only whitespace | decided | refused: a caller that names a file means its text to appear, and a silent empty prefix would publish without it. Pinned by cases `empty`, `blank` |
| N10 | the file is larger than 65,536 bytes | decided | refused; exactly 65,536 bytes is accepted. The cap leaves room for the generated part under GitHub's body limit (E9). Pinned by cases `over_limit`, `at_limit` |
| N11 | the file is not valid UTF-8, or holds a NUL byte | decided | refused. Pinned by cases `not_utf8`, `nul` |
| N12 | the file starts with a UTF-8 byte order mark | decided | refused, naming the mark, so the body never starts with an invisible character. Pinned by case `bom` |
| N13 | the file is a Git LFS pointer (first line `version https://git-lfs.github.com/spec/v1`) | decided | refused: the checkout does not fetch LFS objects, so the pointer's text would be published as notes. Pinned by case `lfs_pointer` |
| N14 | ordinary UTF-8 text, including non-ASCII and CRLF line ends | decided | accepted; copied byte-for-byte; `path=` written to the output file. Pinned by cases `copy_exact`, `crlf_kept`, `output_line` |
| N15 | the combined body exceeds GitHub's limit | out of scope | GitHub's own limit; N10 leaves headroom. `gh release create` is the job's first write, so a refusal there leaves no draft and publishes nothing |
| N16 | a refusal happens before any release is created | decided | the check step sits before the artifact download and the create step, with no `continue-on-error`. Pinned by the shape test (order; no `continue-on-error` on either new step) |
| N17 | attacker-chosen text in a script | decided | the input and the step output reach `run:` only through `env:`. Pinned by `check-workflows.sh --rule expressions` and its plant (Phase 2) |
| N18 | a prerelease tag; a backport below the latest release | decided | the notes apply the same way; the prerelease and latest-flag lines are unchanged. Pinned by the shape test's unchanged-lines check and the existing `release-latest-flag_test.sh` |
| N19 | `sign: true` | decided | the sign job gains no step and never reads the notes; the notes are the release body, not an asset, so they are neither signed nor attested. Pinned by the shape test: no step of the sign job names the input, and `.release-notes-source` is not under `staging/` |
| N20 | the publish step and the immutability wait | decided | unchanged: the body is set at creation, and `gh release edit --draft=false` passes no notes flag. Pinned by the shape test (the publish step's `args` carry no `--notes`) |
| N21 | a re-run after a failure | out of scope | unchanged: "Refuse an existing release" stops a re-run once a draft exists (`refuse-existing-release_test.sh`) |
| N22 | the release | decided | `v1.27.0`, a minor, because a new optional input is an addition and no Go API changes (`make apicheck` compatible with `v1.26.4`). A tag only: this module publishes no GitHub release (E6). The owner tags it; the PLAN stops before the tag. Pinned by `scripts/check-release-tag.sh v1.27.0` exit 0 and the tag's CI |
| N23 | the callers' pin moves | out of scope | mcp-server-duckduckgo moves both its pins (`ci.yml:41`, `:56`) in its 0019 PLAN's Phase 3 and passes its notes file. gobble-cli, magic-cli-remote and prepare-commit-msg need no move (N1) |
| N24 | docs and changelog | decided | `## Unreleased` with an `### Added` entry, renamed `## v1.27.0 - <date>` in the pre-tag commit; the migration guide gains `### From v1.26.4 to v1.27.0`; `docs/architecture.md`'s Release workflow section and `docs/guides/building-releases.md` sections 4 and 9 describe the input and its refusal lines; after the tag, the pointer commit moves the current-release pins from `v1.26.4` / `70358cb` to `v1.27.0` and its commit (0047-MADR row 23's shape). Pinned by `make docs-check`, `make check-records`, `make markdownlint` and `python3 scripts/check_versions.py .`, each exit 0 |
| N25 | where the new tests run | decided | `scripts/release_notes.py` and `scripts/release_notes_test.py` ~~(unittest)~~ (a plain script that runs each case and prints a `FAIL` line for a failure; amended 2026-12-19, build pass 2: the first wording was wrong, the harness never used `unittest`), Python 3.12 standard library only. CI's "Verify the workflow contract" step gains `python3 scripts/release_notes_test.py`; the shape test's additions run where it already runs. `scripts/gate.sh` is not changed: its glob is `scripts/*_test.sh`, and widening it would also wire `check_versions_test.py`, which 0047-MADR row 24 keeps out of gates. Pinned by the shape test asserting that the CI step runs `release_notes_test.py` |
| N26 | the experiment that each new test can fail | decided | plants through `scripts/plant-copy.sh` on scratch copies, never the tree: drop the `..` rule in `release_notes.py`; drop the `if:` from the check step; move the check step after the create step; put `${{ inputs.release-notes-file }}` in a `run:` script. Each must make its test exit non-zero naming the case. Pinned by the PLAN's Phase 2 record |
| N27 | local runs | decided | this macOS machine: `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- make gate`, ending `overall=0`. The Linux machine (native, not WSL), after `pick-host`: `run-on-host --need linux --` each of `scripts/workflow-shape_test.sh`, `scripts/check-workflows.sh`, `python3 scripts/release_notes_test.py`, because CI runs them on Linux. One heavy run per host at a time |
| N28 | Windows | out of scope | no Go file changes, and the script runs only on the `ubuntu-24.04` runner; symbolic-link cases need privileges on Windows that the runner never has. No native Windows run is planned |
| N29 | proof against GitHub before a caller relies on it | decided | the owner's ruling of 2026-12-18, quoted: "Rehearse in a scratch repository (Recommended)". A rehearsal tag in a scratch GitHub repository, which the owner sets up, calls the publish workflow at the candidate commit. The repository, the tag and the release each happen on the owner's word. The rehearsal must pass (the release's body read back with `gh release view <tag> --json body` holds the notes first, then the generated part) before any caller relies on the input. E6 is why: no run of this repository reaches GitHub. Pinned by the PLAN's Phase 5 step 5 and its execution record |
| N30 | rollback | decided | before the tag, a revert commit; after it, a further release. A caller is affected only when it moves its pin and sets the input |
| N31 | the uncommitted `.gobble/` line at `.gitignore:19` | decided | not this record's: never staged, edited or reverted by it; every stage is by path |
| N32 | E8 and E9, GitHub's and `gh`'s behaviour | decided | Phase 0 reads `gh`'s release-create source at v2.81.0 and GitHub's REST documentation for the prepend rule and the body limit, and records what it read. A difference from E8 or E9 is a deviation that stops the build for the owner |

### Consequences

* Good, because duckduckgo's L8 can be met: its notes go in at creation,
  with no edit of a published release.
* Good, because every existing caller, moved or not, keeps today's release.
* Good, because every refusal happens before anything is created.
* Bad, because the change needs a tag here, and a pin move in each caller
  that wants notes.
* Bad, because no run here exercises the input against GitHub; the N29
  rehearsal in a scratch repository covers it before any caller relies on it.
* Neutral, because the job gains a second checkout when the input is set.

### Confirmation

* **Before:** the workflow at `fd82daf` has no notes input (E1).
* **After:** `python3 scripts/release_notes_test.py` passes every case of N6
  to N14; the shape test passes and fails on each N26 plant;
  `check-workflows.sh` and `actionlint` exit 0; `make gate` ends
  `overall=0`.
* **Release:** the tag's CI passes. A caller's first release with notes,
  read back with `gh release view <tag> --json body`, holds the file's text
  above the generated part (C1, row N5). The N29 rehearsal reads the same
  before that first release.

## Pros and Cons of the Options

### F1. A file path in the caller's repository (chosen; the owner's ruling)

* Good, because the notes live in the caller's history beside the release.
* Good, because one input serves every release.
* Bad, because the job needs a checkout of the caller when the input is set.

### F2. The text as a string input

* Good, because it needs no checkout.
* Bad, because each release's text goes into the caller's workflow file.

### F3. A notes file in the staged artifact

* Good, because the build job could write it.
* Bad, because the verifier and the upload treat every staged file as an
  asset; both contracts would change.

### C1. Prepend (chosen; the owner's ruling)

* Good, because the create command gains one flag and nothing else changes.
* Good, because the caller's statements come first.
* Bad, because it rests on `gh` and GitHub combining the two (E8, row N32).

### C2. Append

* Good, because the generated part stays first.
* Bad, because it needs an extra API call and file assembly, which is more
  code to test.

### C3. Replace

* Good, because the caller fully owns the body.
* Bad, because the compare link is lost unless the caller writes it.

### C4. A mode input

* Good, because each caller chooses.
* Bad, because it is a second input that no caller has asked for, and it
  multiplies the cases.

## More Information

### Not verified

* ~~E8, E9 and E10: Phase 0 reads them.~~ (2026-12-19) Phase 0 read them: E8
  and E10 hold; E9 is unconfirmed, not contradicted (see E9 above).
* That GitHub renders the combined body as one Markdown document.

### Links

* mcp-server-duckduckgo
  `docs/decisions/0019-MADR-move-fleet-to-magictools-and-adopt-go-mcp-lib-v0-2-0.md`
  (rows L1, L2, L8) and
  `docs/decisions/0019-PLAN-move-fleet-to-magictools-and-adopt-go-mcp-lib-v0-2-0.md`
  (Phase 3).
* [0030-MADR](0030-MADR-publish-github-release-on-tag.md), rejected: this
  module publishes no GitHub release.
* [0047-MADR](0047-MADR-move-toolchain-to-go-1-27-5.md), whose row 23 is the
  model for the post-tag pointer commit.
* [0025-MADR](0025-MADR-align-with-go-sdk-design-practices.md) D10, the sign
  job this record leaves alone.
