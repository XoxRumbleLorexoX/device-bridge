# Plan
A. Inspect and pin candidates; choose UI executor; threat model and contracts.
B. Implement stdio gateway, SSH transport, independent policy helper, restricted
   ios-mcp UI build, benign fixture; run unit/simulated integration tests.
   Hardware gate: pair, observe, fixture launch/tap/Unicode verification, cancel/revoke.
C. Only after B: authenticated host-assisted cross-network test, reconnect and
   direct-backend rejection. Evaluate phone-originated connectivity separately.
D. Only after B: calibrate gestures, approve scoped development and demonstrate rollback.
E. Complete guided setup and failure coverage; operator page only with an actual
   supported agent runtime connected. No disconnected chat-box substitute.

## DB-23 fail closed on malformed native state and partial AX payload — 2026-10-10

- Enforce stable fixture state before saving observations or permitting
  taps/Unicode: strictly true consistency, nonempty epoch, positive integer PID,
  finite positive capture timestamp, and finite positive screen geometry.
  Reject invalid native state with `RECOVERY_REQUIRED` before input.
- Native Objective-C observer must downgrade any AX callback with an error,
  even when partial elements are present, to a screenshot-free `state_only`
  observation. Add targeted malformed-state and pre-input refresh regressions.
- Verified Mac-only: **122/122 Node**, **134/134 permitted Python**, **39/39
  parent Node** tests PASS; nested/parent check and whitespace PASS. Restricted
  `tests/test_transport.py` excluded. Native Objective-C not compiled or
  hardware-tested in this slice.
- Prepare and independently review offline owner-helper setup v6, SHA-256
  `7ff673e4e4729ac0491105ef29effcac6d1b20a7f512322939d275477789355e`;
  mark v5 stale. This host setup is neither an iOS UI `.deb` nor device proof.
- Next: acquire the owner-built native `dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb`,
  `candidate-review.json`, `CANDIDATE_SHA256SUMS` and truthful fresh installed
  report; compare exact bytes offline. A separately authorized supervised
  fixture observation/input/cancel/STOP/recovery gate remains. **Gate B OPEN;
  C/D gated. GOAL ACTIVE / INCOMPLETE.** No phone contact, commit or push.

## DB-22 fail closed when accessibility drops during fixture input — 2026-10-10

- Validate `full`/AX-available and strictly empty screenshot-free degraded
  `state_only` observations in the helper and Mac validator. Preserve the mode
  in the short-lived observation precondition and require **full both before
  and during the pre-action refresh** for tap and Unicode input. Degraded or
  contradictory data cannot supply clickable targets or verified AX text.
- Add Python regressions for state-only input rejection, forged AX targets and
  downgrade between observe and act; Node regressions for malformed modes,
  forbidden degraded image/AX fields, text verification and valid fixture launch.
- Verified with host-only full permitted suites: **122 Node + 131 Python PASS**;
  nested and parent source checks PASS; parent **39 Node PASS**. Restricted
  `tests/test_transport.py` remained excluded. No native/physical acceptance.
- Refreshed owner-only setup v5 and independent current-source review in the
  ignored build directory. v4 is stale. Neither is approval to install.
- Next: receive `dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb`,
  `candidate-review.json`, `CANDIDATE_SHA256SUMS`, and a fresh truthful
  `installed: true` report; review exact hashes offline and seek separate
  owner permission for physical observe/launch/tap/Unicode/STOP/recovery.
  **Gate B OPEN; C/D gated. Goal ACTIVE / INCOMPLETE.**

## DB-21 reject contradictory text-baseline acknowledgements and refresh handoff — 2026-10-10

- Mac transport requires `precondition_text_absent: true` for any successful
  tap/insertion reply that carries `expected_text`, including unverified
  `dispatched`/`executed`; reject contradictory `false` as uncertain, attempt
  one independent cancel and never replay. Helper rejects blank expectations.
- Host regression proves invalid unverified acknowledgement cannot count as
  success; existing positive dispatch/verified cases remain valid.
- Regenerate the owner-only helper setup v4 from current source and independently
  review byte-for-byte; keep it local and **not executed/installed**. Historical
  v3 is stale and fails current-source review.
- Verified: **121 Node and 128 permitted Python host tests**; narrow **24 Node,
  31 Python helper, 6 setup**; nested checks and parent **39 Node** and check
  pass. Restricted `tests/test_transport.py` excluded. No physical acceptance.
- Next: review owner-built exact `0.1.1` native UI package trio and fresh truthful
  installed-state inventory, then separately authorize supervised device tests.
  Gate B OPEN; C/D gated. The offline setup v4 is not a native UI candidate.

## DB-20 prevent pre-existing AX text from counting as a new result — 2026-10-10

- Before dispatching a fixture tap or insertion with `expected_text`, inspect
  the fresh pre-action AX observation. If the text is already visible, reject
  with `PRECONDITION_NOT_MET` **without input**. Only accept a `verified` text
  response when the helper reports the exact text absent-before/present-after
  transition and the Mac validates the matching flag, evidence and new AX text.
- Reject text expectations on fixture launch (foreground evidence only).
  Preserve existing uncertain-outcome cancellation and never-replay semantics;
  executed/dispatched remains distinct from verified. Add Python helper, Node
  transport and simulated MCP-to-real-helper regression coverage.
- Mac checks: focused **23 Node + 30 Python PASS**; full Device Bridge
  **120 Node + 132 Python PASS**, checks and whitespace PASS. Parent AI-JB
  **39 Node PASS** and check PASS. No native or physical iOS test.
- Next: owner-built `0.1.1` package trio, exact hash and installed-state review;
  then explicit owner authority for supervised iPhone input and recovery
  acceptance. **Gate B OPEN; C/D gated; setup v3 stale**.

## DB-19 verified-action postconditions — 2026-10-10

- Host acceptance of `verified` for insertion or element tap now requires an
  exact AX element text match to the caller's `expected_text` and the expected
  helper evidence string. Fixture launch without a text expectation requires
  foreground evidence. Other acknowledgements stay `executed`/`dispatched`.
- Reject unsupported `verified` as transport uncertainty; existing cancel and
  never-replay protections apply. New regressions cover false verification,
  exact matches, missing expectations and simulated helper integration.
- Mac tests: focused **23/23 PASS**; full **120 Node + 129 Python PASS**;
  Device Bridge and parent checks PASS, parent **39 Node PASS**. Physical
  action, stop and recovery remain unverified.
- Next: independently review current owner-built native package and installed
  state; request separate approval for physical acceptance. **B OPEN**, C/D gated.

## DB-18 method-specific reply contracts — 2026-10-10

- Validate successful Mac-facing helper replies against the expected method:
  capability/status shape, session grant, live fixture observation, action
  evidence tied to the originating observation, STOP acknowledgement and journal
  lookup. Historical action records intentionally omit `after` image content.
- Reject false-success placeholder objects and mismatched journal lookup IDs.
  Preserve bounded typed errors and non-replay/independent cancellation for
  uncertain action outcomes. Run real Python helper replies through the same
  validator in the simulated stdio integration.
- Host: focused **21/21 PASS**, full Device Bridge **118 Node + 129 Python
  PASS**, both source checks PASS, parent **39/39 Node PASS**. No physical test.
- Next: exact owner-built device package trio + fresh truthful installed-state
  report; review hashes offline, then separately authorize Gate B on-device
  fixture observe/input, STOP, revoke and recovery. **B OPEN; C/D gated**.

## DB-17 strict response envelope — 2026-10-10

- Require identity-matched, structurally complete helper replies on the Mac:
  success contains an object payload; denial contains a bounded typed error.
- Refuse incomplete success and malformed denial as transport uncertainty; for
  an in-flight action, do not retry, perform the existing independent cancel and
  require device-state reconciliation before further input.
- Host process-double regression **15/15 PASS**; full host checks pass. Only
  separately authorized iPhone testing can establish genuine action results,
  STOP/recovery behavior or clear physical Gate B.
- Next: owner supplies hash-reviewed device-built `0.1.1` UI trio and fresh
  installed-state report; run offline verification, then request independent
  physical-test authorization. No owner-helper setup candidate is current.

## DB-16 SSH output pipe failures — 2026-10-09

- Handle stdout and stderr stream errors from the Mac-side SSH child as ordinary
  bounded transport failures; keep the gateway process running.
- On a failed observation return `DEVICE_OFFLINE`. On an attempted mutation
  preserve `OUTCOME_UNKNOWN`, attempt existing session cancellation once, and
  never replay the input. Do not forward SSH diagnostic output or credentials.
- Host process simulations and complete host suites pass; real network
  failures, uncertain cancellation, and physical STOP/recovery still need
  separately owner-authorized Gate B/C observations.
- Next: owner returns the exact current `0.1.1` device-built candidate trio and
  fresh truthful `installed: true` report for offline review; independently
  authorize and carry out device fixture/STOP/recovery tests afterward.

## DB-15 current-source owner setup review — 2026-10-09

- Make `scripts/prepare_helper_setup.py` regenerate the self-contained helper
  handoff deterministically and verify any candidate **byte-for-byte** against
  the current `helper.py`, `owner.py`, `LICENSE` and reviewed installer template.
- Refuse stale, tampered, symlinked, non-regular and oversized candidate files;
  include source/template SHA-256, candidate SHA-256 and explicit not-installed
  /not-tested status in a new, non-overwriting offline review report.
- Prepare a fresh v3 candidate and report in ignored `build/` without running
  it or touching the phone. Retain historical v2 as **obsolete**.
- Next: independently approve a specific device install only after checking
  current source and recovery prerequisites. Gate B still requires a separate
  owner-built UI candidate and live hardware fixture/STOP/revocation evidence.

## DB-14 verify cancellation ownership before acknowledging STOP — 2026-10-09

- `cancel` now returns a successful `stopped` result only for a session owned
  by the authenticated principal. Unknown IDs and other operators' sessions
  are denied; malformed IDs return an argument error. An already-stopped,
  still-recorded session owned by the operator remains safe to cancel again.
- A failed cancel cannot remove another session's observations or disable its
  published control lease. A valid active-session cancel still disables that lease.
- The no-grant owner setup cannot verify a successful session cancel; it now
  checks that an invented ID is rejected, and separately checks independent STOP
  and revoke. The existing valid-session tests cover cancel without a UI.
- Host coverage: helper ownership/idempotency, real simulated stdio integration,
  SSH transport rejected-acknowledgement handling, and owner setup recovery.
- Next: separately owner-authorized Gate B physical fixture cancellation, STOP,
  revocation and recovery after reviewed owner-built candidate/current-state
  evidence. Host results alone do not clear the gate.

## DB-13 source validation at final pack preparation — 2026-10-09

- Reuse the exact offline source-archive validator during both handoff inspection
  and physical-test pack preparation. A matching outer checksum is insufficient:
  check every inner hash, member safety/size, candidate version and reviewed pins.
- Require flat, bounded, non-symlink checksum sidecars; refuse checksum entries
  that masquerade as expected filenames via directory prefixes.
- Host regressions prove a rehashed but modified source archive cannot generate
  an owner test pack. Next: obtain owner-built native package and current-device
  report before preparing the exact pack; Gate B remains unverified.

## DB-11 refuse redirected handoff directories — 2026-10-09

- Offline handoff now rejects symlinked `incoming/` and optional host-candidate
  roots before inspecting artifact paths; existing non-directory paths are errors.
- Regression tests cover redirected roots, in addition to package/sidecar symlink
  and digest checks. The check remains read-only and never contacts the device.
- Next: owner returns the exact package-only device candidate and fresh current
  installed-state report; continue with offline review until then.

## DB-10 distinguish isolated host candidate from owner handoff — 2026-10-09

- `handoff_preflight.py --host-candidate-dir` optionally verifies a separate
  Mac-built candidate trio while preserving `awaiting_owner_candidate`.
- The report labels host evidence `host_built_and_reviewed_not_owner_candidate`;
  it cannot promote native/device build, installation or Gate B.
- Tests cover valid separate host evidence and tampered package rejection. No
  installation, phone contact or physical claim is involved.
- Next: owner returns the exact package-only on-device candidate trio and fresh
  current-package report; then rerun preflight and prepare the immutable test pack.

All gates require recorded evidence, not just source. See STATUS.md.

## DB-07 require installed-state evidence — 2026-10-09

- `current_package_from_preflight()` now requires top-level `installed: true`;
  package artifact inventories marked false cannot be used to generate an upgrade
  plan or pass the handoff.
- The checked-in `evidence/package-preflight.json` is historical and explicitly
  says `installed: false`; it is not valid current-state evidence. Documentation
  examples now use a separately collected `build/current-package-preflight.json`.
- Added positive fixtures for installed state and negative tests through both
  upgrade generation and handoff preflight.
- Next: obtain a truthful owner-observed current package inventory. The installer
  continues to verify live package version and file hashes again before mutation.

## DB-08 owner-local current-package evidence — 2026-10-09

- Added `scripts/capture_current_package_preflight.py`: bounded fixed-argv package
  query, offline review of the owner-retained `.deb`, and no-follow checks of all
  six installed files. It emits the `installed: true` report required by DB-07.
- Six unit tests use mocked package-manager output and temporary files only.
  Owner-controlled usage is documented in `docs/PHYSICAL_TEST.md`.
- Next: owner may run it locally and return its report; host validates report and
  exact artifacts before preparing a physical-test pack.

## DB-09 reject symlinked installed-file path components — 2026-10-09

- The installed-file reader now opens each parent directory relative to the
  previous directory descriptor with `O_DIRECTORY|O_NOFOLLOW`, then opens the
  final file with `O_NOFOLLOW`. This blocks parent-directory symlink traversal
  and narrows path-replacement races.
- Added a fixture that redirects an expected parent directory to an outside
  location containing otherwise matching bytes; the checker must reject it.
- Next: owner-run evidence remains optional and unavailable; continue host-side
  review of the candidate and physical test pack while Gate B stays open.

## DB-06 host native candidate compile — 2026-10-09

- The retained verified source archive compiled on Mac with local Theos for the
  universal arm64/arm64e UI tweak and arm64 fixture app; a FINALPACKAGE `.deb`
  was generated in an isolated scratch build and independently reviewed.
- Host package/review/checksum and build evidence are retained under ignored
  `build/host-build-20261009-DeviceBridgeUI-0.1.1/`, separate from the owner
  handoff's `incoming/` folder.
- This is host-built source/package evidence with SDK 26.2 and minimum iOS 15.0;
  it is not the on-device Theos build or iPhone 16.2 runtime evidence.
- Next: obtain a qualifying `installed: true` current-package report, then prepare
  the exact host-candidate pack only after owner review of its toolchain provenance.

## DB-05 bounded owner upgrade inputs — 2026-10-09

- The generated installer now caps each staged package read at 64 MiB, opens
  package and installed files without following final-component symlinks, and
  verifies descriptor metadata, exact size and digest while reading.
- Current-package preflight metadata is rejected if any payload file exceeds
  32 MiB, aggregate payload exceeds 64 MiB, hashes are malformed, or the package
  size exceeds 64 MiB. These limits align with the offline candidate reviewer.
- Tests exercise malformed/oversized current-package metadata and the generated
  installer's bounded, no-follow reader. Installer execution remains owner-only.
- Next: obtain the missing owner-built candidate trio, then prepare a test pack;
  no package replacement or activation is inferred from these host checks.

## DB-04 bounded native-package review — 2026-10-09

- Bound the offline `.deb` reader to 64 MiB and refuse symlinks/non-regular files;
  cap each compressed archive at 32 entries, each extracted file at 32 MiB, and
  aggregate extracted bytes at 64 MiB. The outer Debian ar container accepts only
  its exact three expected members. Check declared member sizes before reading.
- The handoff preflight also verifies the candidate bytes still match the supplied
  sidecar after reading and rejects review JSON larger than 1 MiB.
- Added sparse oversized-package and declared tar-entry regression fixtures.
- Full validation is recorded in the current `STATUS.md` section. This improves
  host package review only; no native candidate or device acceptance is implied.
- Next: owner returns the missing package-only candidate trio; rerun offline
  preflight and prepare the immutable test pack from exact reviewed bytes.

## DB-02 owner handoff preflight — 2026-10-09

- Retained the successful `main` CI source artifact for commit
  `4e2e06923d266243030bc2e22de7cb027c2cf36b` (run `36532512796`)
  locally under ignored `incoming/`; source archive/sidecar SHA-256 agrees and
  all 56 source files pass offline inner digest, metadata, version and pin checks.
- Added `scripts/handoff_preflight.py` for read-only source, native-candidate and
  current preflight inspection, including fail-closed handling of altered bytes,
  incomplete files and symlinks. Commit identity is operator-supplied and is
  deliberately *not* claimed as cryptographically proven by the sidecar.
- Regression tests cover source tampering, traversal, malicious symlinks, partial
  candidates, stale reviews and false readiness. Full host suite passes
  107 Node + 95 Python tests; `npm run check` passes.
- **Next:** owner builds `0.1.1` non-root/package-only from the verified source
  and returns the three reviewed outputs. Inspect these plus the current
  package preflight, then generate the hash-bound physical-test pack. Separate
  owner approval and actual-device Gate B pass remain mandatory. C–D gated.

## Host verification / parent cockpit integration — 2026-10-09

- Parent AI-JB Security Lab exposes the existing `bridge readiness` A–E source
  report as a local read-only UI card. Each host/native/installation/physical/
  remote evidence level remains independently `not_checked` by that endpoint;
  no shared device-control authority was added.
- Repaired a dated Git CLI fixture query and an HTML/CSS number collision in two
  tests. `npm test` now passes 107 Node and 82 Python tests; `npm run check` passes.
- Gate B is still awaiting the exact owner-reviewed 0.1.1 candidate and approved
  physical fixture acceptance. Obtain the verified `main` CI source archive,
  candidate `.deb`, candidate review and sidecars, then prepare the hash-bound
  physical-test pack before requesting any new device operation. C–D remain gated.

## Progress 2026-09-19

- A: comparison, pins, notices, architecture, threat model and capability contract
  recorded. Native/Go baseline blockers and mobile-mcp test-runner failure recorded.
- B independent portions: implemented and 36 host unit/simulated integration tests
  pass. Real SDK negotiation/config validation done. Native adapter and fixture
  source prepared, not compiled. Actual hardware gate remains open.
- Owner provided phone address; SSH is reachable. Do not accept its key or log in
  before local fingerprint verification and username/authentication are available.
- C–E remain gated as described above; no production/remote/fidelity claims.

- Cancellation follow-up: closed the MCP-abort/SSH-session gap with awaited
  authenticated cancellation and a tested native peer guard. Full suite: 46 host
  tests pass. No hardware or remote gate advanced on the strength of these tests.

- Owner setup/recovery follow-up: preflight before state creation, ordinary-error
  cleanup, serialized owner writes, symlink rejection, fail-closed journal failure
  and fresh-grant-only resume implemented. Fourteen isolated lifecycle tests added;
  full host suite is 60 passes. Real installation/uninstallation remains unverified.

- Blocked audit: actual-device prerequisites remained unresolved across at least
  three consecutive goal turns and were rechecked. Independent gate-B work is
  tested; advancing the required native/device gate needs owner identity/access
  information and an iPhoneOS build environment. Goal blocked, not completed;
  resume with read-only device inventory and native compilation/preflight.

Pairing follow-up: owner accepted saved ECDSA pin with unknown trust history; strict-pinned mobile SSH authentication failed. Obtain inventory through existing owner SSH terminal or owner-provisioned key access; no device execution or hardware gate passed.

Owner supplied partial device inventory (root terminal, iPhone14,3, 20C65, /var/jb tools). Next verify Python runtime modules and actual SDK/Theos availability; keep owner-reported findings distinct from bridge-tested hardware.

Runtime follow-up: owner reports required Python imports passing; validate Theos/SDK paths using Python directory inspection (avoid zsh unmatched glob aborts). On-device compilation remains unverified and optional; host build is still preferred.

Next: owner transfers prepared v2 source bundle using existing SSH credentials; verify archive hash, extract in a fresh mobile-owned directory, compile as mobile. Do not package/install/activate until compilation and bootstrap/package preflight succeed.

Owner requested public GitHub publication at XoxRumbleLorexoX/device-bridge. Publish reviewed integration sources/notices/tests; preserve local-only artifacts. Resume native compile after publication.

Native compile reached fixture under mobile; fixed UIKit window property attributes. Retry build, then address any subsequent native errors before packaging or installation.

Fixture owner-build succeeded for both architectures; executor fixes prepared. Retry executor compilation before any device installation.

Retry existing v3 build with upstream unused-function warning flag; native linking remains unverified.

Authenticated on-device native build passed for both architectures. Next prepare package contents/entitlements and independent helper recovery preflight before owner-approved installation. No installation or activation authorized in this build-only session.

Package preflight complete; owner approval required for the concrete fixture-only install in docs/INSTALLATION_REVIEW.md. UI executor activation still requires independent privileged recovery setup and verification.

While fixture-install approval is pending, closed CLI ECDSA pairing gap with strict pinning/parser tests. Continue owner installation/recovery gate after explicit approval.

Blocked approval audit: same unanswered specific fixture-install request across three turns; current artifacts/access revalidated read-only. Resume with explicit owner fixture-install approval; full goal remains incomplete.

Fixture-only approval received. Installer ready and staged; owner sudo authentication needed. Do not ask for approval again for this exact action. Verify actual install/registration after owner executes it.

Owner installer reports fixture files verified and registered; triggers-awaited remains. Next inspect exact trigger fields and test manual fixture launch; reconnect owner SSH for independent verification. Do not reinstall or drain global triggers.

Fixture manual launch failed per owner. Restore phone reachability, collect only fixture crash diagnostics, fix evidence-backed cause and missing icon, then build/review replacement before deployment.

Crash summaries collected. Arm64-only fixture with icon built/reviewed as a hypothesis test; request specific replacement approval before upgrade. Keep prior package and distinguish build success from runtime success.

Fixture0.1.1 approval received and scoped upgrade staged/preflighted. Owner runs hash-pinned sudo command; next verify installed files/registration then manual launch once.

Fixture0.1.1 installed hashes verified via SSH. Next owner opens app once and checks Ready, target counter and Unicode echo; if crash recurs collect fresh fixture-only report before further changes.

Owner can see0.1.1 UI/icon. Clarify target buttons; verify typed/tapped feedback.0.1.2 source fixes dark-appearance contrast and labels, pending build evidence/review before any replacement. Screen observation service remains undeployed.

Independent helper setup prepared/preflighted; owner runs reviewed sudo setup to install and test stop/revoke with control disabled. Next provision restricted runtime transport before any UI activation.

## Progress 2026-09-23

- Diagnosed a source-level resilience gap behind the latest hardware blocker: the
  restricted executor converted any bounded compact-accessibility timeout into
  `RECOVERY_REQUIRED` before preserving otherwise stable fixture foreground state.
- Added a fail-safe `state_only` observation mode. It requires an unchanged epoch,
  fixture PID/app, lock and screen state before/after the bounded AX query; it emits
  no elements or screenshot and therefore cannot authorize a blind element tap.
- Added simulation-only regression coverage for fixture launch verification and
  fail-closed tap behavior, plus host CI for `npm test` and `npm run check`.
- CI exposed and fixed an existing macOS-only `/private/tmp` assumption in the
  AF_UNIX test harness. PR CI then passed **21 Node + 59 Python = 80 tests** and
  `npm run check` on Ubuntu.
- Contract and evidence distinguish full AX observations from state-only foreground
  verification. Host/source verification is green; native iPhone verification is
  still separately gated and must not be inferred from CI.
- Added a machine-readable `bridge readiness` report and regression coverage so
  host/simulated success cannot be promoted to hardware or remote gate completion.
- Added an offline fail-closed UI `.deb` reviewer for the next native replacement.
  Follow-up inspection corrected it to match the actual `iphoneos-arm64` Theos
  package and exact six-file payload: dylib/filter plist plus four license/notice
  files. It rejects maintainer scripts and non-regular or extra entries and emits
  package/payload hashes without installation.
- Added an artifact-bound UI replacement generator. It re-reviews the candidate,
  binds the generated owner script to exact current and candidate package/file
  hashes, requires the prior reviewed `.deb` as a protected rollback artifact,
  verifies live current state before mutation, suppresses triggers, verifies the
  resulting candidate files, and performs no reload/respring/grant/input. PR #4
  final CI run `35855254311` passed and the change was merged as `9e3d548e`.
- Versioned the observation-resilience restricted UI candidate as `0.1.1` and added
  a deterministic source-bundle/package-review handoff. The archive normalizes
  tar/gzip metadata and includes source hashes, candidate version, compile-only and
  package-only scripts, plus the offline reviewer. `package-candidate.sh` verifies
  the source manifest, runs a non-root `FINALPACKAGE=1` package build, requires
  exactly one `.deb`, reviews its six-file payload and emits candidate hashes. It
  contains no install, package-manager, reload/respring, SSH, grant or input step.
- PR #5 final-head CI run `35856620785` passed `npm ci`, the full `npm test`, and
  `npm run check`; the change was merged as `ff194d08455c133fb926ddcd9320233757a97463`.
- Added pinned-upstream integration CI for the deterministic candidate bundle. PR #6
  run `35856906069` asserted the source URL/commit still match `upstreams.json`,
  fetched only `ios-mcp@38cafd5fbda7a4dcb3821b94cbb3523fc905c0b2`, generated the
  source archive twice, required byte-identical output, and verified required bundle
  entries plus normalized/safe archive metadata. The ordinary tests and checks also
  passed. This is source reproducibility evidence only, not native/device evidence.
- Next gate-B step: create the deterministic 0.1.1 source archive from the pinned
  checkout; the owner verifies/transfers/extracts it into a fresh mobile-owned
  directory and runs `package-candidate.sh`; return the exact `.deb`, review JSON
  and hashes; generate the hash-bound replacement; obtain specific deployment and
  activation approval; then re-run observe → fixture launch → observe → tap →
  Unicode verification → cancel. Do not advance C–E until that hardware sequence
  is evidenced.

## Progress 2026-09-24

- Main CI now retains the exact deterministic source archive and inner `SHA256SUMS`
  after pinned-upstream reproducibility verification, removing the need to recreate
  the handoff archive manually.
- Added `scripts/prepare_physical_test.py` to bind the retained source archive,
  source sidecar, returned native candidate `.deb`, candidate review/sidecar,
  current package evidence, repository commit and generated immutable owner upgrade
  into one fresh physical-test pack. Extra/missing sidecar entries, changed bytes,
  stale reviews, wrong package identity/version/architecture/payload, malformed
  commit IDs and existing output directories fail closed.
- Added `scripts/physical_test_evidence.py` with a computed Gate-B verdict. A pass
  requires all nine physical categories to pass with concrete evidence plus complete
  source/device identity, owner presence, no passcode/biometric automation and no
  uncertain mutation replay. Blocked/failed/incomplete/invalid records are never
  promoted to passes.
- Added `docs/PHYSICAL_TEST.md` as the canonical handoff from the verified CI artifact
  through owner native build, immutable replacement preparation, owner approval/
  activation and the real `docs/SMOKE.md` sequence.
- PR #11 implementation-head run `35996086124` passed the full tests, syntax checks,
  pinned-source reproducibility verification and artifact upload. Final-head CI is
  required after PLAN/STATUS/evidence synchronization.
- Next action is no longer repository source assembly. The owner must build the
  `0.1.1` candidate from the retained verified source artifact and return the exact
  `.deb`, `candidate-review.json` and `CANDIDATE_SHA256SUMS`. The host then runs
  `prepare_physical_test.py`; after exact owner approval/replacement/activation,
  execute Gate B physically and validate the completed evidence record. C–E remain
  blocked until that real-device verdict is `pass`.

## MobileLAM / Personal Leverage Intelligence MVP — 2026-09-24

- Inspected the existing gateway, CLI, helper journal, storage boundaries, tests and
  architecture before choosing an insertion point. Personal telemetry remains on the
  host; it is not mixed into the privileged device mutation journal.
- Added a canonical privacy-classified event schema plus an explicit provider contract.
  Observation can be paused and filtered by privacy class, application, domain,
  source and time period before accepted events are persisted. Sensitive/restricted
  classes require explicit consent; retention is bounded.
- Added structured local memory for events, activities, repetition records, variable
  definitions, observations, goals, outcome metrics, bottlenecks, opportunities,
  causal/leverage graph, experiments, measured outcomes and user feedback. Storage
  is atomic and host-local with restrictive filesystem permissions.
- Implemented event → semantic activity → variable/observation aggregation, repeated
  workflow/friction detection, baseline confidence adjustment, generic goal/outcome
  representation, bottleneck records with competing hypotheses, value-of-information,
  deterministic capacity counterfactuals, transparent multi-dimensional ranking,
  non-ranked opportunity-cost alternatives, proactive insights and inspectable
  observation → inference → hypothesis → recommendation traces.
- Added feedback adaptation that suppresses an evidence-equivalent dismissed
  opportunity until its evidence changes. Recommendation feedback and measured
  outcomes are separate records and APIs.
- Added bounded experiment plans for uncertain causal claims. Recommendations and
  experiments remain `user_required`; no automatic leverage action executor exists.
- Added a life-domain plug-in contract. Domain modules receive read-only structured
  context plus a constrained candidate factory and then enter the same confidence,
  ranking, feedback, authority and traceability pipeline.
- Added host-local MCP tools, CLI commands and a programmatic `findLeverage()` API.
  Existing DeviceBridge MCP tools keep their prior transport/authorization path;
  leverage tests assert zero SSH/device transport calls.
- Added a reproducible synthetic earning-power fixture: 5.3h job discovery, two
  applications, 12h development, 4h repeated administration/manual CV entry, an
  explicit career goal and missing application → interview conversion. The engine
  surfaces both a repeated-work automation lever and a career throughput hypothesis
  while preserving application-quality/selectivity as competing explanations.
- Added regression coverage for privacy exclusions/consent, activity/variable
  extraction, repetition, bottlenecks, confidence propagation, counterfactual
  arithmetic, feedback suppression/reappearance, experiments, measured outcomes,
  MCP locality, CLI demonstration and pluggable domain modules.
- Initial PR #12 CI exposed a synthetic rolling-window fixture mismatch rather than
  analysis arithmetic; the test was corrected to include the complete seven observed
  calendar days. Follow-up implementation-head run `36001161814` passed `npm test`,
  `npm run check`, pinned-source reproducibility verification and artifact upload.
  A final-head run remains required after the expanded outcome/domain/documentation
  work in this section.
- Next leverage milestones after the MVP: real opt-in providers (starting with low-
  sensitivity development/calendar metadata), richer provider-supplied taxonomies,
  generalized threshold/nonlinearity discovery, stronger experiment evaluation,
  encrypted application-level persistence where needed, and UI visualization. None
  of those are implied by the MVP.

## MobileLAM repeated-sequence/friction milestone — 2026-09-25

- Extended repetition analysis from identical actions to recurring bounded multi-step
  sequences. The miner requires repeated non-overlapping occurrences inside bounded
  session gaps and suppresses shorter redundant subsequences when a longer sequence
  explains the same executions.
- Added structured friction records for rapid cross-app transitions/bounce-backs,
  short retry loops, repeated information retrieval and recurring multi-step work.
  These records are explicitly signals, not judgments or proof of waste/failure.
- Added sequence/friction variables, storage collections, schema-v1 backfill,
  bottleneck types and leverage candidates. External domain modules receive the new
  records read-only through their existing context contract.
- Friction-derived recommendations preserve competing hypotheses and use small,
  reversible interventions: workflow compression, batching experiments, root-cause
  inspection/validation and saved retrieval. No automatic execution was added.
- Repeated-search statements avoid echoing raw query text; providers may use an opaque
  `query_hash`. SENSITIVE/RESTRICTED sequences receive lower automation-feasibility
  estimates even after explicit collection consent.
- Added regression coverage for gap boundaries, overlap/subsequence inflation,
  privacy-sensitive feasibility, app bounce-backs, retry loops, raw-query
  non-disclosure, variable extraction, storage migration, ranking/traceability and
  `user_required` action authority.
- PR #14 implementation-head run `36148511610` passed the full tests/checks, pinned
  native-source reproducibility verification and artifact upload. Documentation and
  governance synchronization still require an exact final-head CI pass before merge.
- Next leverage milestones: opt-in real providers, provider-level minimization/redaction,
  generalized threshold/nonlinearity discovery, experiment result evaluation and a
  UI leverage map. DeviceBridge Gate B remains a separate owner/device acceptance gate.

## MobileLAM opt-in Git provider milestone — 2026-09-28

- Added the first real MobileLAM provider: `GitMetadataProvider`, configured only with
  explicitly supplied repository paths and safe user-chosen labels. It never crawls
  the filesystem for repositories.
- Collection is local and deliberately metadata-only: non-merge commit timestamp,
  aggregate files-changed/insertions/deletions counts and an opaque hashed event
  reference. Commit messages, author identity/email, file paths, file/source content,
  diffs, branch names, remote URLs, terminal history and raw commit SHA are excluded.
- Aggregate change counts are tagged `change_volume_metadata_not_productivity`; they
  are behavioral change-volume evidence, not a code-quality or productivity score.
- Added `bridge leverage collect-git --repo PATH --label SAFE_LABEL ...` plus the
  programmatic provider export. There is deliberately no Git/repository collection
  MCP tool, so analysis authority cannot silently become host-filesystem discovery.
- Hardened provider execution behind `LeverageService.collectProvider()`. Observation
  pause, excluded provider source and disallowed declared privacy class now stop
  collection before the provider resolves repository paths or executes `git log`.
  Returned events still pass through the normal event-level privacy/persistence gate.
- Regression tests create a real temporary Git repository containing sensitive
  commit messages, filenames, author name and email, then assert those values never
  appear in canonical events, CLI output or persisted events. Additional tests point
  at nonexistent repositories and prove pause/source/privacy exclusions skip before
  filesystem access. MCP-boundary tests assert no Git collection capability exists.
- Privacy-hardening head `b63a0aa9c409c7d20bde3ab910de24638059ee7a`
  passed CI run `36354609548`: full repository tests/checks, pinned native-source
  reproducibility verification and verified artifact upload. Documentation and
  governance commits after that head require one fresh exact-head CI pass before merge.
- Next provider candidates should remain metadata-first and source-explicit. Calendar
  timing/categories is a plausible next low-content source; health, finance, message
  content and similarly sensitive sources require additional source-specific consent,
  minimization and threat-model work before implementation. Generalized threshold/
  nonlinearity discovery and experiment evaluation remain parallel reasoning milestones.
- DeviceBridge Gate B remains independent and open; this host-local provider work does
  not change native deployment, grants, SSH authority or physical-device acceptance.

## MobileLAM opt-in calendar timing provider milestone — 2026-09-28

- Added `CalendarMetadataProvider` for explicitly selected local `.ics` files. The
  provider emits only schedule timing/duration, all-day and busy/free metadata, a
  safe user label and an opaque event reference; it never searches for calendars.
- Calendar text is deliberately excluded from canonical events: title/summary,
  description/notes, location, attendees, organizer, conference URL, alarms,
  attachments and raw UID are not emitted. A UID may only contribute transiently to
  an opaque hash used as the event reference.
- Added `bridge leverage collect-calendar --file PATH.ics --label SAFE_LABEL ...`
  and a programmatic export. As with Git, there is deliberately no calendar/file
  source-collection MCP tool.
- Time semantics fail closed rather than guess. The first provider accepts UTC `Z`
  timed values and all-day DATE values; floating/local and TZID-based timed values
  are rejected, and RRULE recurrence must be materialized by the caller. All-day
  UTC-midnight timestamps are explicitly marked placeholders, not hour-of-day facts.
- Extended the shared pre-collection gate with provider-declared synthetic
  applications. A provider can now be stopped before source access when all declared
  applications are excluded. Calendar declares `calendar`; Git declares `git`.
- Added source hardening: explicitly configured regular files only, `O_NOFOLLOW`
  symlink refusal where supported, 4 MiB input limit, bounded event output and no
  discovery fallback after access/parse failure.
- Regression tests seed an `.ics` file with sensitive summaries, descriptions,
  locations, attendees, organizer identity, meeting URL, alarm text and raw UIDs and
  prove none appear in events, CLI output or persisted state. They also cover
  UTC/all-day extraction, cancelled-event suppression, activity/variable integration,
  ambiguous/recurring rejection, symlink refusal, CLI use and pre-source pause/
  source/privacy/application exclusions using nonexistent file paths.
- PR #16 implementation head `e6198846ccbe507e015670878e7afe009d5fb894`
  passed CI run `36355508190`: full repository tests/checks, pinned native-source
  reproducibility verification and verified artifact upload. Documentation and
  governance synchronization still require one exact final-head CI pass before merge.
- Next leverage work can now shift from adding sources to extracting stronger evidence
  from the structured data: generalized threshold/nonlinearity discovery and stronger
  experiment-result evaluation are the next reasoning milestones. Broader providers
  should remain metadata-first; health, finance and message content still require
  separate consent/minimization/threat-model design.
- DeviceBridge Gate B remains independent and open; this provider work changes no
  native deployment, SSH authority, grants or physical-device acceptance state.

## 2027-01-02 · Rootless preflight
Check the installed UI with the owner-operated read-only checker against the retained package.
Require all six files and the separately reviewed build before a replacement decision.
