# Physical Gate-B handoff

This is the shortest supported path from green host CI to the first real-device
Gate-B acceptance run. It deliberately stops at owner-controlled boundaries.
Repository automation does **not** deploy, accept pairing, issue grants, reload
SpringBoard, unlock the phone, or send physical UI input.

## 1. Start from the verified main-branch source artifact

Use the artifact from a successful `main` CI run named:

`device-bridge-native-source-<main-commit>`

Inside the GitHub artifact wrapper, use only:

- `device-bridge-build.tar.gz`
- `SHA256SUMS`

The ZIP wrapper digest is not the source trust boundary. Verify the inner archive
against `SHA256SUMS`, and preserve the 40-character main commit associated with the
workflow run. The archive was built twice from the exact pinned `ios-mcp` commit and
compared byte-for-byte by CI before upload.

Known successful source example (2026-09-29): `main` workflow run
`36532512796`, commit `4e2e06923d266243030bc2e22de7cb027c2cf36b`.
Its retained `device-bridge-build.tar.gz` has SHA-256
`d92fd8cb2fb92ee5e5dd2fdfd168b546311da00de496b2f00634304b19eb7038`.
Check CI run status and artifact association before relying on it. A downloaded
archive with a self-consistent sidecar **does not cryptographically prove**
which GitHub commit produced it. Do not substitute an artifact from a failed run.

For the host-only, non-extracting handoff check, put the CI source archive and
its supplied `SHA256SUMS` in the local, Git-ignored `incoming/` folder. Run from
the Device Bridge repository root:

```sh
python3 scripts/handoff_preflight.py \
  --repository-commit 4e2e06923d266243030bc2e22de7cb027c2cf36b
```

If a separate Mac-built package trio is available, report it without placing it in
`incoming/` or treating it as the owner build:

```sh
python3 scripts/handoff_preflight.py \
  --repository-commit 4e2e06923d266243030bc2e22de7cb027c2cf36b \
  --host-candidate-dir build/host-build-20261009-DeviceBridgeUI-0.1.1
```

The report labels this `host_built_and_reviewed_not_owner_candidate`; the overall
state remains `awaiting_owner_candidate`, and native build, installation and Gate B
remain unverified. The host trio is reviewed offline only and cannot replace the
owner-built package required for the physical handoff.

The report validates the archive's outer and complete inner SHA-256 manifests,
canonical regular-member paths, size bounds, candidate version and current
reviewed upstream pins. It reports `awaiting_owner_candidate` until the mobile
build outputs arrive. The command neither extracts source nor contacts the
phone. Symlinked `incoming/` and host-candidate directories are refused. Do not
include `incoming/` in commits or support bundles.

## 2. Owner builds the native candidate without installing it

Transfer the exact verified `device-bridge-build.tar.gz` over an owner-trusted
channel. On the test phone, extract it into a **fresh mobile-owned directory** and,
as the non-root mobile user with the already verified Theos environment, run:

```sh
./package-candidate.sh
```

The script verifies all source hashes, refuses stale output, builds only the
restricted UI package, reviews the resulting `.deb` offline, and emits:

- the single candidate `.deb`
- `candidate-review.json`
- `CANDIDATE_SHA256SUMS`

It does not install or activate the package.

Return those three files through the trusted owner channel. Do not rename the
candidate `.deb` or `candidate-review.json`; the host handoff intentionally binds
SHA sidecar basenames as well as bytes.

After placing all three in `incoming/`, rerun `handoff_preflight.py`. It checks
the sidecars and independently re-reviews the six-file candidate package.
Without current-package evidence it returns `awaiting_current_preflight`.
After separately obtaining the owner's reviewed current-package preflight,
rerun the command with the extra option:

To produce that report, the owner may choose to run the read-only checker locally
on the phone. Transfer `scripts/capture_current_package_preflight.py`,
`scripts/review_ui_package.py`, and the exact owner-retained previous `.deb` over
the owner's trusted channel. Keep the two Python files together, then run from
their directory (substitute the actual package path):

```sh
umask 077
python3 capture_current_package_preflight.py \
  --package /owner/chosen/path/previous-reviewed.deb \
  > /owner/chosen/path/current-package-preflight.json
```

This only queries the installed package database and reads the six installed
files; it does not install, change permissions, reload, or contact a network.
The owner should inspect the report and transfer it back through the same trusted
channel. If any check fails, no report is produced. Do not run this checker from
the host against the phone or treat a host fixture as phone evidence.

Then rerun the host command with the extra option:

```sh
python3 scripts/handoff_preflight.py \
  --repository-commit 4e2e06923d266243030bc2e22de7cb027c2cf36b \
  --current-preflight build/current-package-preflight.json
```

The current-package report must explicitly state `"installed": true` and list
the live package's version and all six installed-file hashes. The repository's
historical `evidence/package-preflight.json` states `"installed": false`; it
describes a package artifact, not an installed package, and must not be used as
the current state. The handoff fails closed for that report.

The result `ready_to_prepare_pack` means **offline inputs checked only**: it
does not establish that the previous package is still installed, the new
package is installed, or any UI control works. Live current-device state must
be verified through the approved owner procedure before replacement.

## 3. Host creates the immutable physical-test pack

Place the returned native outputs beside the retained source artifact and run:

```sh
python3 scripts/prepare_physical_test.py \
  --source-bundle incoming/device-bridge-build.tar.gz \
  --source-sums incoming/SHA256SUMS \
  --candidate incoming/dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb \
  --review incoming/candidate-review.json \
  --candidate-sums incoming/CANDIDATE_SHA256SUMS \
  --current-preflight build/current-package-preflight.json \
  --expected-current-version 0.1.0-2+debug \
  --expected-version 0.1.1 \
  --repository-commit <main-commit> \
  --output-dir build/physical-test-0.1.1
```

Preparation fails closed if source/candidate sidecars contain extra or missing
entries, any bytes changed, the candidate review is stale, package identity/version/
architecture/payload changed, current-package evidence differs, the repository SHA
is malformed, or the output directory already exists.

The pack generator independently re-inspects the source archive even if an
earlier handoff preflight passed: it verifies inner source hashes, safe archive
members, candidate version and reviewed upstream pins. An archive is **not**
trusted merely because someone regenerated its outer checksum after changing it.
Checksum sidecars must be ordinary non-symlink files no larger than 4 KiB with
plain filenames (no directory prefixes). The manifest records source-validation
state and the number of verified source files. This remains **offline evidence**;
the commit SHA is operator-supplied and is not cryptographically proven by the
archive's checksums.

A successful output directory contains:

- `owner-ui-upgrade.py` — hash-bound owner installer; **not executed**
- `owner-ui-upgrade-plan.json` — current/candidate package and payload hashes
- `physical-test-manifest.json` — source/candidate/installer binding and safety state
- `gate-b-evidence.json` — initialized hardware evidence template, verdict `not_run`
- `CHECKLIST.md` — artifact-specific owner handoff

The output state is `physical_test_prepared_not_deployed`, not a Gate-B pass.

## 4. Owner approval, replacement, and activation

Review the exact hashes in `physical-test-manifest.json` and
`owner-ui-upgrade-plan.json`. The previous reviewed `.deb` required by the generated
installer must be available for protected retention/recovery.

Only after specific owner approval, the owner executes the generated installer in
an independently authenticated root terminal with the exact candidate and previous
reviewed packages. The installer verifies live current version/files, both package
hashes, performs a no-action package-manager preflight, installs with triggers
suppressed, verifies every resulting candidate file, and records its outcome.

The installer does **not** reload SpringBoard, clear STOP, change credentials, issue
a grant, launch the fixture, or send input. Required activation/reload remains a
separate owner-approved action under the existing recovery procedure.

## 5. Run Gate B physically

After successful replacement and separately approved activation:

1. Owner is present and watches the entire run.
2. Unlock locally. Never automate passcode or biometric entry.
3. Confirm recovery/STOP works before enabling a new test session.
4. Issue only the fresh, time-bounded fixture grant required by `docs/SMOKE.md`.
5. Run the Gate-B sequence in `docs/SMOKE.md`: environment/auth boundaries, session,
   fixture launch and observation, observed-reference tap, Unicode input, stale/lock
   negative cases, cancellation/local STOP, then revocation/recovery.
6. Never automatically retry a mutation whose outcome is uncertain.
7. Record concrete evidence in `gate-b-evidence.json`.

Validate the completed evidence file with:

```sh
python3 scripts/physical_test_evidence.py --validate \
  build/physical-test-0.1.1/gate-b-evidence.json
```

`verdict: pass` is possible only when every required Gate-B category is explicitly
`pass`, each pass has non-empty evidence, the device/source identifiers and hashes
are complete, the owner was present, and the forbidden safety conditions remain
false. `blocked`, `fail`, `incomplete`, and `invalid` are never promoted to a pass.

## Ready-to-test definition

The repository is **physically test-ready** when all of the following are true:

- successful `main` CI produced the retained deterministic source artifact;
- owner produced the native candidate using the bundled package-only path;
- candidate `.deb`, review JSON and sidecar returned unchanged;
- `prepare_physical_test.py` produced a clean immutable test pack;
- owner reviewed and explicitly approved the exact replacement/activation scope;
- recovery/STOP remains independently available.

Only the subsequent real-device run can close Gate B.
