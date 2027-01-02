# Status — 2026-10-10 (DB-23 validate native UI state before input)

## DB-23 reject malformed native state and partial accessibility results (Mac host only)

Device Bridge's Python helper now requires a valid foreground observation before
it saves any input-authorizing state: a real nonempty epoch, positive integer
PID, finite positive timestamp, strictly true consistency, and finite positive
screen width/height. Invalid or missing state is refused with
`RECOVERY_REQUIRED`. During the pre-input refresh, a malformed state also
prevents tap and Unicode input. The Objective-C executor explicitly treats an
AX callback carrying both a partial payload and an error as `state_only`,
without actionable elements or screenshot, instead of trusting partial AX.

Mac-side regressions: **122/122 Node PASS**, **134/134 permitted Python PASS**
(the previously restricted `tests/test_transport.py` was not opened or run),
and nested `npm run check` plus `git diff --check` PASS. Parent AI-JB:
**39/39 Node PASS**, `npm run check` and `git diff --check` PASS. Python emitted
one nonfatal SQLite `ResourceWarning`. New native Objective-C behavior is
source-reviewed and statically asserted but **not compiled or run on iOS**.

Fresh offline, **not executed/installed** owner-helper setup v6:
`build/owner-helper-setup-DB23-20261010/owner-helper-setup-v6.py`, SHA-256
`7ff673e4e4729ac0491105ef29effcac6d1b20a7f512322939d275477789355e`.
The adjacent review confirms byte-for-byte match to current helper/template,
`device_installed: false`, `device_tested: false`. Previous v5 is **stale and
must not be deployed**. v6 is not the missing native UI `.deb`.

No phone/SSH/USB access, native package build/install, owner grant, input, STOP,
commit or push. **Gate B OPEN; C/D gated; goal ACTIVE / INCOMPLETE.** Next:
owner-build and review native `0.1.1` package/checksums and obtain a truthful
current installed-package report. Real fixture input and STOP/recovery require
separate device authorization and observed hardware evidence.

---

## DB-22 enforce full accessibility observations before fixture input (Mac host only)

The helper validates the accessibility mode of every UI observation. `full`
requires available AX information; degraded `state_only` is accepted only as an
empty, screenshot-free, explicitly failed AX query. Unknown or contradictory
payloads are refused. Both the stored prior observation and fresh pre-action
observation **must** be `full` before any fixture tap or Unicode insertion.
If accessibility degrades, the helper returns `STALE_OBSERVATION` without
dispatching input. The Mac transport also rejects forged degraded observations
containing AX elements or image fields. A properly formed state-only observation
can still establish fixture foreground state after an authorised launch.

Verified locally: **122/122 Node tests** and **131/131 permitted Python tests**
(`tests/test_transport.py` excluded under the existing restriction), Device
Bridge `npm run check` and `git diff --check` PASS; parent AI-JB **39/39 Node
tests**, `npm run check` and `git diff --check` PASS. Some Python tests emitted
nonfatal unclosed-SQLite `ResourceWarning`s; no failing tests were observed.
Refreshed **offline, not-executed** recovery-helper setup v5 at
`build/owner-helper-setup-DB22-20261010/owner-helper-setup-v5.py`, SHA-256
`4a66001e5f092140fe86b5e843c2fa659afcaf4db78364d82e0f6f64064b857d`;
the adjacent review reports exact current-source match, `device_installed: false`,
`device_tested: false`. The old v4 is **stale; do not deploy it**. This v5 is
**not** the missing native UI `.deb` and is not approval for privileged setup.

No live phone, SSH/USB, grants, native build or deployment, device STOP,
commit or push. **Gate B OPEN; C/D gated.** Next obtain the owner-built exact
native `0.1.1` package/review/checksum trio and a fresh truthful installed-state
report, then seek separate approval for supervised real-device fixture and
STOP/revoke/recovery trials. **Overall goal ACTIVE / INCOMPLETE.**

---

# Earlier status — 2026-10-10 (DB-21 robust text-baseline acknowledgement and fresh host handoff)

## DB-21 fail closed on contradictory input acknowledgements (Mac host only)

For fixture tap/typing requests with `expected_text`, the Mac now requires
`precondition_text_absent: true` for **every** successful action reply, even if
the helper merely says `dispatched` or `executed`. `false` contradicts the
helper's no-input precondition and must not confirm a sent action. Invalid
responses become `OUTCOME_UNKNOWN` with an independent cancel attempt and no
replay. The helper also refuses empty/whitespace-only expected text before
input. Regression coverage includes the rejected reply and the cancel path.

Offline host setup v4 regenerated from **current helper source** and byte-wise
reviewed (not executed):
`build/owner-helper-setup-DB21-20261010/owner-helper-setup-v4.py`, SHA-256
`4bc6d44e9520c2142e04fb53a6a782e063244b4f34249fe27758dab482fe318a`.
The adjacent `owner-helper-setup-v4-review.json` reports matching current
source and `device_installed: false`, `device_tested: false`. Obsolete v3 is
independently rejected as stale. Any future change to embedded inputs makes
v4 stale; no candidate is approved for privileged execution by this review.

Host checks: focused **24 Node + 31 Python helper + 6 setup PASS**; full
**121 Node + 128 permitted Python PASS** (the previously restricted
`tests/test_transport.py` was not run); Device Bridge `npm run check` and
`git diff --check` **PASS**; parent AI-JB **39 Node PASS** and `npm run check`
**PASS**. No SSH/USB/iPhone, native build/install, owner grant, device STOP,
commit or push. Gate **B OPEN** (requires exact owner-built UI package trio,
installed-state report and separately approved physical acceptance), C/D gated.

---

# Earlier status — 2026-10-10 (DB-20 reject already-satisfied text expectations)

## DB-20 check before and after text-expected input (Mac host only)

The helper now refuses a fixture tap or text insertion with `expected_text`
when that exact AX text is **already present before input**. It returns
`PRECONDITION_NOT_MET` without sending the action. For permitted text-expected
actions, it marks the successful pre-action check with
`precondition_text_absent: true` and only reports `verified` when the exact
text is visible in the post-action observation. A launch cannot specify
`expected_text`: launch verification uses fixture foreground evidence.
The Mac transport refuses missing, non-boolean or false baseline evidence on
claims of verified text output, and requires the new matching evidence string.
Plain input acknowledgements remain unverified; uncertainty preserves cancel
and no-replay behavior.

Verified in host tests: targeted Node transport/stdio **23/23 PASS** and Python
helper **30/30 PASS**; full Device Bridge **120/120 Node + 132/132 Python PASS**,
`npm run check` and `git diff --check` **PASS**. Parent AI-JB **39/39 Node
PASS** and `npm run check` **PASS**. No device/SSH/USB interaction, native build,
installation, policy grant, STOP command, commit or push occurred. These are
helper-reported AX transitions, not independent physical-device proof.
Owner-helper setup v3 is stale. **Gate B OPEN; C/D gated.** Next obtain the
exact owner-built `0.1.1` package, review JSON, SHA-256 sums and a fresh,
truthful `installed: true` report; separately approve supervised physical
fixture/STOP/recovery validation.

---

# Earlier status — 2026-10-10 (DB-19 verify action postconditions against observations)

## DB-19 distinguish sent input from observed result (Mac host only)

The Mac no longer accepts `verified` merely because an action response contains
an observation and some evidence text. A `verified` fixture **launch** must carry
the expected foreground evidence. A `verified` **tap/text insertion** must have
the caller's exact `expected_text` in the returned AX elements, with the
matching postcondition evidence. Without such proof, the helper's legitimate
`executed`/`dispatched` acknowledgement stays **unverified**; a false `verified`
reply instead becomes `OUTCOME_UNKNOWN`, triggers the existing independent
session cancellation and never replays the action.

Verified on Mac: focused transport + simulated stdio **23/23 PASS**; full
Device Bridge **120/120 Node + 129/129 Python PASS** and `npm run check`
**PASS**; AI-JB parent **39/39 Node PASS**, `npm run check` **PASS**.
No iPhone access, native build, owner-grant change, installation or Git push.
This compares helper-supplied evidence; it is not independent hardware
attestation. Retained helper setup v3 remains outdated. **Gate B OPEN**;
C/D gated. Next: inspect the exact owner-built `0.1.1` package/hashes and a
fresh truthful installed-state report, then separately authorize physical
fixture and STOP/recovery verification.

---

# Earlier status — 2026-10-10 (DB-18 method-specific SSH reply validation)

## DB-18 require credible per-command helper results (Mac host only)

The Mac bridge now checks the **contents** of a successful helper reply for
each operation: capability listing, helper status, session lease, fixture-only
observation, action evidence bound to its prior observation, cancellation STOP,
and durable outcome lookup. A generic `{"status":"ok","data":{}}` cannot
claim that an iPhone action or STOP completed. Recalled journal entries also
must match the requested lookup ID when available; typed error records are
validated, and stored action results need no privacy-removed screenshot.

Malformed read results are reported as `DEVICE_OFFLINE`; a malformed action
result becomes `OUTCOME_UNKNOWN`, attempts independent session cancellation,
and is **never replayed**. The real Python helper's simulated stdio path now
passes through this same Mac reply validator.

Verified on host: focused **21/21** transport + stdio checks; full Device Bridge
**118/118 Node, 129/129 Python PASS**; Device Bridge and parent
`npm run check` **PASS**; parent **39/39 Node PASS**; nested `git diff --check`
**PASS**. No SSH/USB/phone contact, native build/install, grant or Git
commit/push. This is not iOS 16.2 hardware evidence. Owner-helper setup v3 is
outdated and must not be deployed. **Gate B OPEN**, C/D gated.

Next: review the owner-built `dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb`,
`candidate-review.json`, `CANDIDATE_SHA256SUMS`, and a fresh truthful
`installed: true` current-package report. Physical fixture/STOP/recovery
tests need separate explicit owner authorization.

---

# Earlier status — 2026-10-10 (DB-17 strict SSH reply validation)

## DB-17 reject incomplete helper replies as successful actions (host only)

The Mac-side SSH bridge now validates the complete identity-bound helper reply,
requiring a non-array data object for success or a bounded typed error for denial.
Missing `data`, malformed errors, mixed success/error envelopes and incorrect
identities are rejected. A rejected observation reports `DEVICE_OFFLINE`;
a rejected action remains `OUTCOME_UNKNOWN`, attempts one independent session
cancellation and is **never replayed**. Valid typed helper denials remain visible.
This guards against false confirmation from damaged/fractured replies; it does not
verify what happened on the phone.

Added three process-simulation/validator regressions. Focused transport suite
**15/15 PASS**; full Device Bridge `npm test` (Node + **129 Python**) **PASS**;
Device Bridge and parent `npm run check` **PASS**; parent **39/39 tests PASS**.
No hardware, SSH connection, build, deployment or owner policy change occurred.
Device Bridge Gate B stays **OPEN**: latest owner-built `0.1.1` candidate trio,
truthful current-installed inventory and explicitly approved physical
observe/tap/Unicode/cancel/STOP/revoke/recovery tests are still outstanding.
Older owner-helper v3 remains stale and must not be deployed.

---

# Earlier status — 2026-10-09 (DB-15 current-source owner setup review)

## DB-16 handle broken SSH output streams without crashing the gateway (host only)

The gateway now listens for errors on both SSH stdout and stderr pipes. A pipe
failure terminates the affected host SSH exchange with a bounded transport
failure rather than an uncaught Node stream error that could terminate the
gateway process. Read-only observations return `DEVICE_OFFLINE`; an attempted
mutation remains `OUTCOME_UNKNOWN`, initiates the existing independent session
cancellation, and is never automatically replayed. SSH diagnostic content stays
discarded instead of being passed to the agent.

Two new simulated process regressions cover broken stdout during observation
and broken stderr during mutation with an acknowledged cancellation. Focused
transport tests **12/12 PASS**; full Device Bridge host tests **110 Node + 129
Python PASS**, `npm run check` **PASS**, and `git diff --check` **PASS**.
Parent AI-JB `npm run check` and **39/39 tests PASS**. No live SSH exchange,
iPhone access, grant, package change or installation was performed. This
hardening does not establish the missing Device Bridge Gate B physical evidence.
The previously staged owner-helper setup v3 is still stale after helper source
changes; do not deploy it.

## DB-15 prepare and verify fresh owner helper candidate (host only)

The staged v2 owner setup embeds older `helper.py` source and cannot be used for
new deployment. We added a source-exact reviewer to
`scripts/prepare_helper_setup.py`: it deterministically recreates the setup
script from the **current** helper, owner, LICENSE and installer template, then
checks the candidate bytes without importing or executing them. It refuses
symlinks, non-regular or oversized inputs and detects any stale or tampered
candidate. Output/report files are never overwritten. Six new regressions pass;
both setup scripts are included in `npm run check` syntax compilation.

Fresh, Git-ignored, Mac-only artifact:
`build/owner-helper-setup-DB15-20261009/owner-helper-setup-v3.py`, SHA-256
`c15137b2939a998d8dd50745f0db2757fa34bd24f56e4a6a8e417ae7a5f5415a`;
its offline `owner-helper-setup-v3-review.json` reports
`verified_against_current_host_source_not_installed` and binds all four inputs.
No device or live helper was queried, and v3 is **not installed or approved for
execution**. Edits to embedded inputs after this snapshot require regeneration.

Verification: focused tests **6/6 PASS**, full Device Bridge **108 Node + 129
Python PASS**, Device Bridge `npm run check` **PASS**; root AI-JB **31/31
PASS** and `npm run check` **PASS**. These are host-only results. Separate
physical Gate B is still OPEN: reviewed device-built UI `0.1.1` candidate trio,
truthful `installed: true` current-package preflight and owner-approved fixture,
cancel/STOP/revoke/recovery evidence remain missing. No stage/commit/push,
deployment, SSH, phone control or device privilege change.

## DB-14 reject false session cancellation success

The helper previously acknowledged `stopped` even for a nonexistent or
other-principal session. That could mislead the gateway after an uncertain UI
action. Now it validates session ownership before changing or acknowledging
session state. Cancelling an already-stopped owned session remains idempotent
without disabling a newer active session. A simulated SDK request with the wrong
session ID now fails and leaves the real session usable. The gateway's transport
tests also require failed cancellation to remain `OUTCOME_UNKNOWN`.

The owner setup check previously expected cancellation of a fabricated session
to succeed despite issuing no grant. It now confirms rejection, while still
testing independent STOP, credential revocation and the final disabled lease.
The previously staged owner-helper setup v2 contains older embedded source;
its published hash is historical and must not be used for a new deployment.
Any device setup requires a newly generated, independently reviewed artifact.
Host verification: **108 Node + 123 Python PASS** (`npm test`); `npm run check`
and `git diff --check` **PASS**. Root AI-JB tests: **31/31 PASS** and
`npm run check` **PASS**. Tests use simulations/local files only; no device
operation was performed. Gate B is still OPEN pending exact owner candidate
and fresh `installed: true` current-package evidence, then separately approved
physical tests. No commit, push, installation or phone contact.

## DB-13 physical-test pack now checks the actual source contents

The final host-only pack generator now performs the full source-archive check
already used at handoff: safe tar paths/types/metadata and size caps, complete
inner SHA-256 coverage, matching candidate version and the current reviewed
upstream pins. It refuses a bundle whose outer checksum was simply recomputed
after its contents changed. Source and candidate sidecars require flat names,
no symlink, and at most 4 KiB. The resulting pack records
`source_bundle.validation: verified_offline` and the number of source files.

Focused pack **11/11 PASS**, handoff **18/18 PASS**; full Device Bridge **107
Node + 120 Python PASS** and `npm run check` **PASS**. The retained successful
source archive was rechecked at SHA-256
`d92fd8cb2fb92ee5e5dd2fdfd168b546311da00de496b2f00634304b19eb7038`
(56 files), and the separate host-built candidate still verifies at
`55135b394a56e8de8a450d973ad00861a26537990ed54f4c39a66ecf66b5eff7`.
The offline report remains `awaiting_owner_candidate`; no phone contact, owner
build, installation, STOP/recovery test or Gate-B acceptance occurred.

## DB-10 optional host-candidate visibility

`scripts/handoff_preflight.py --host-candidate-dir` can now inspect the separately
retained Mac-built candidate trio. It verifies package/review sidecars and package
contents, but reports `host_built_and_reviewed_not_owner_candidate`; overall
handoff remains `awaiting_owner_candidate`, with native build, installation and
Gate B unverified. The real isolated host candidate currently verifies at SHA-256
`55135b394a56e8de8a450d973ad00861a26537990ed54f4c39a66ecf66b5eff7`. No phone was
contacted and no install/activation occurred.

Focused handoff tests **16/16 PASS**; full Device Bridge suite **107 Node + 112
Python PASS**; `npm run check` passes. Next required input remains the owner's
package-only device build plus a fresh current-package preflight.

## DB-11 reject redirected handoff roots

The offline handoff rejects a symlink supplied as either `incoming/` or the
optional host-candidate directory, and rejects an existing non-directory path.
This closes the root-directory case in addition to the existing per-file symlink,
sidecar, package and review checks. Added regression cases for both roots.

Focused handoff tests **18/18 PASS**; full Device Bridge suite **107 Node + 114
Python PASS**; `npm run check` passes. The real source and host candidate still
verify offline; the result remains `awaiting_owner_candidate`, with no device
contact or hardware gate advancement.

The upgrade generator and handoff now require `installed: true` in the current
package preflight. The checked-in `evidence/package-preflight.json` explicitly
reports `installed: false`; rerunning candidate handoff with that evidence now
fails closed instead of claiming readiness. Updated physical-test and upgrade
instructions to require a fresh, separately collected current-state report.

In this heartbeat, the exact retained 56-file CI source artifact also compiled
on the Mac using local Theos commit `16362d3aa83a0acd56df4493d575d34306d42478`,
iPhoneOS SDK 26.2 and minimum deployment target 15.0. The UI tweak linked as a
universal arm64/arm64e library, the arm64 fixture compiled/linked, and a FINALPACKAGE
0.1.1 `.deb` was independently reviewed. Package SHA-256:
`55135b394a56e8de8a450d973ad00861a26537990ed54f4c39a66ecf66b5eff7`. The candidate
trio and `BUILD_EVIDENCE.json` are retained in ignored
`build/host-build-20261009-DeviceBridgeUI-0.1.1/`, not `incoming/`.

Verification: Device Bridge full suite **107 Node + 103 Python tests passed** and
`npm run check` passed. Isolated host candidate preflight reports
`awaiting_current_preflight`; checked-in historical preflight is rejected. This is
not an iOS 16.2 runtime/device build or accepted owner candidate. No install,
activation, phone contact, pairing, grant or UI input occurred.

**Next:** owner obtains a current truthful installed-package report with
`installed: true`; then review the isolated host build's different SDK provenance
and prepare a pack only against accepted exact candidate/current hashes.

## DB-08 owner-local current-package evidence

Added `scripts/capture_current_package_preflight.py` as an optional read-only
owner-run checker. It compares package-manager status/version/architecture, the
owner-retained `.deb`, and all six installed files, then emits the
`installed: true` report required by DB-07. It does not install, modify or
activate anything. Six unit tests exercise success and fail-closed cases against
mocked commands and temporary files only. See `docs/PHYSICAL_TEST.md` for the
owner-controlled procedure. No phone was accessed; the report and Gate B remain
pending owner evidence.

## DB-09 no-follow installed-file traversal

Hardened the owner-local report checker: it now opens the fixed payload path one
directory at a time using directory file descriptors and `O_NOFOLLOW`, then
checks the final file through its opened descriptor. This rejects symlinks in
parent directories as well as the final component. Regression coverage proves
that a symlink redirect to an outside tree with matching bytes is rejected.
Focused checker tests **7/7 PASS**; full Device Bridge suite **107 Node + 110
Python PASS**; `npm run check` passes. All tests used local fixtures; no phone
was accessed. Owner-generated installed-state evidence and physical Gate B are
still open.

---

# Earlier status — 2026-10-09 (DB-05 bounded owner upgrade inputs)

The generated owner upgrade now applies a 64 MiB limit to previous/candidate
package reads, opens staged and installed files without following final-component
symlinks, and checks file type, owner/mode when applicable, exact size and SHA-256
using the opened descriptor. The current-package report parser rejects package
records above the same package/file/aggregate limits used by the candidate
reviewer and requires lowercase hexadecimal hashes. Added tests for oversized
current reports and bounded no-follow reads; installer execution was not performed.

Verification: latest complete suite **107 Node + 101 Python tests passed**;
`npm run check` passed. The retained source artifact verifies, while handoff still
reports **`awaiting_owner_candidate`**. No current-package evidence, candidate
package, install, activation or device acceptance was added.

**Next:** owner returns the package-only candidate trio; host then checks it and
the independently gathered current-package preflight before generating the pack.

---

# Earlier status — 2026-10-09 (DB-04 bounded candidate review)

Host-side UI candidate review now rejects `.deb` files above 64 MiB, symlinks and
non-regular files; it caps each compressed tar archive at 32 entries, each file
at 32 MiB, and unpacked total at 64 MiB. The Debian ar container is limited to its
exact three expected members. Declared member sizes are checked before reading.
The handoff rechecks candidate bytes against the sidecar after reading and caps
`candidate-review.json` at 1 MiB. Added oversized package/member/count fixtures.

Verification: full local suite **107 Node + 99 Python tests passed** and
`npm run check` passed. Existing incoming source artifact still verifies against
its outer/inner hashes and all 56 source files, but preflight remains
**`awaiting_owner_candidate`**. No candidate `.deb`, review JSON or candidate
sidecar is present. Gate B remains `not_verified`; no device action occurred.

**Next:** owner builds the exact `0.1.1` package using the documented mobile,
package-only path and returns all three outputs. Then rerun preflight and obtain
current-package evidence before preparing the physical-test pack.

---

# Earlier status — 2026-10-09 (DB-02 host-only artifact verification)

Successful `main` CI run `36532512796` (2026-09-29) was confirmed as
`conclusion: success`, head commit `4e2e06923d266243030bc2e22de7cb027c2cf36b`.
The downloaded source artifact's `device-bridge-build.tar.gz` SHA-256 is
`d92fd8cb2fb92ee5e5dd2fdfd168b546311da00de496b2f00634304b19eb7038`;
the supplied sidecar matches. The new read-only `scripts/handoff_preflight.py`
validated 56 archived source files, the complete inner manifest, canonical
metadata, expected `0.1.1` version and existing upstream pins. Current result
is **`awaiting_owner_candidate`**, with `device_contact: none`, native build /
installation unverified and Gate B `not_verified`.

13 new fail-closed offline preflight tests passed; full local suite is now
**107 Node + 95 Python tests**, plus `npm run check`. No new native compile,
on-device installation/activation, pairing, grant, SSH connection, UI mutation,
recovery action or hardware/cross-network acceptance occurred. Source archive
and SHA sidecar are under locally ignored `incoming/`; do not commit these
handoff artifacts. CI association is verified by workflow metadata, but a SHA
sidecar alone cannot prove origin. Source is not the missing native candidate.

**Next:** owner executes the documented package-only mobile build and returns
`dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb`, `candidate-review.json` and
`CANDIDATE_SHA256SUMS`. Rerun offline preflight, obtain the reviewed current
package preflight, prepare the immutable host pack. Explicit separate owner
approval and physical Gate B evidence are needed before advancing C–D.

---

# Earlier 2026-10-09 status — readiness cockpit

**Device Bridge Gate B remains open.** AI-JB's parent Security Lab cockpit now
has a read-only source-declaration readiness card for A–E with separate unchecked
host/native/installation/physical/remote evidence levels. See the parent
`GOAL081026.md` Heartbeat 001 and `README.md`. The card does not inspect current
hardware, verify package state, or expose a control capability. It is not an
authenticated Device Bridge operator interface.

The local Device Bridge baseline was rerun after installing pinned host npm
dependencies using `npm ci --ignore-scripts --no-audit --no-fund`. Two stale test
assertions were corrected: `collect-git` now uses an explicit inclusive timestamp
for September 2026 fixture commits instead of a drifting 10-day window; the HTML
privacy test excludes stylesheet literals before checking that the tampered `999`
value is not exposed in rendered content. Provider/report implementation and
privacy contracts did not change.

**At this earlier checkpoint:** `npm test` passed **107 Node + 82 Python tests**;
`npm run check` passed; `node src/cli.mjs readiness` still reports
`status: incomplete`, `B: hardware_required`, `C: blocked_by_B`. No native
compilation or current phone/cross-network tests were executed. Local `build/`
and `incoming/` directories were absent at that inspection, so no native candidate or
Gate-B physical evidence was reviewed from those locations. Existing historical
device notes below have not been promoted to current acceptance.

---

# Status — 2026-09-28

**MobileLAM now has two real opt-in metadata providers; DeviceBridge hardware status did not change. Gate B remains open and still requires the owner/device physical acceptance path.**

## MobileLAM / Personal Leverage Intelligence

| Area | State | Evidence / limitation |
|---|---|---|
| Canonical events / privacy | Expanded | Local ingestion, privacy classes, pause/exclusions/retention and explicit sensitive/restricted consent are tested. Real provider execution has a pre-collection gate so pause/source/privacy exclusions and fully excluded declared applications can stop source access before collection. |
| Activities / variables / goals / outcomes | MVP implemented | Structured activities, variable definitions/observations, explicit goals, separately confirmed inferred goals, outcome metrics and measured outcomes are implemented. |
| Repetition / friction | Expanded | Same-action repetition plus bounded repeated multi-step sequences, rapid app-transition signals, retry-loop signals and repeated-retrieval signals are implemented. These are signals, not judgments. |
| Bottlenecks / leverage / why | MVP+ | Competing hypotheses, missing information, transparent ranking dimensions, opportunity-cost alternatives, causal-graph claim types and inspectable why traces are implemented. |
| Experiments / feedback | MVP implemented | Recommendation feedback and measured outcomes are separate; experiments remain plans requiring user action. |
| Automation authority | Recommendation-only | Opportunities remain `user_required`; no leverage recommendation automatically invokes DeviceBridge or another consequential action. |
| Real providers | Git + calendar metadata implemented | `GitMetadataProvider` collects only explicitly selected local repository change metadata. `CalendarMetadataProvider` collects only explicitly selected `.ics` timing metadata. Both are CLI/programmatic only and not MCP source-discovery tools. Background observation is still disabled. |
| Provider content minimization | Tested | Git excludes messages/identity/paths/source/diffs/remotes/branches. Calendar excludes titles/notes/locations/people/meeting links/alarms/raw UID. Calendar currently supports only UTC timed values and all-day DATE values; TZID/floating/RRULE semantics fail closed. |
| UI / learned causal effects / broader providers | Pending | Generalized nonlinearity detection, stronger experiment evaluation and UI visualization remain future milestones. High-sensitivity health/finance/message sources require additional consent/minimization design. |

PR #16 implementation head `e6198846ccbe507e015670878e7afe009d5fb894`
passed CI run `36355508190`: full repository tests, `npm run check`, pinned
native-source reproducibility verification and verified artifact upload. Calendar
tests use a real temporary `.ics` file seeded with sensitive summaries, notes,
location, attendee/organizer identities, meeting URLs, alarm text and UIDs and assert
that none enter canonical events, CLI output or persisted leverage history. Missing
file paths prove pause/source/privacy/application exclusions can stop collection
before file access. Documentation/PLAN/STATUS synchronization after that head still
requires one exact final-head CI pass before merge. See `docs/PROVIDERS.md` and
`evidence/mobilelam-calendar-provider.md`.

No grant, deployment, pairing acceptance, SpringBoard reload/respring, passcode or
biometric action, or device UI input was performed by this MobileLAM work.

---

## DeviceBridge status record — 2026-09-24

# Status — 2026-09-24

**Overall goal incomplete. Host/source preparation is ready for the owner-operated physical Gate-B path; no new 0.1.1 native candidate or real-device Gate-B pass exists yet.**

| Gate | State | Evidence / blocker |
|---|---|---|
| A: baseline and architecture | Implemented/documented | Pinned upstreams, notices, architecture, threat model and contract recorded |
| B: local vertical slice | Host implementation and immutable physical-test handoff ready; actual-device acceptance pending | Green host CI, deterministic retained source artifact, offline package review, hash-bound upgrade generation, physical-test pack generator and fail-closed evidence validator are implemented. Owner must still build the exact 0.1.1 candidate, return its reviewed bytes, approve replacement/activation and run the real-device sequence. |
| C: remote slice | Blocked by B | Requires a real Gate-B pass, overlay enrollment and genuinely separate networks |
| D: fidelity/development | Deferred | Hardware calibration, scoped development/deployment and rollback evidence remain gated by B |
| E: usability/hardening | Partial | CLI/docs and physical-test handoff exist; guided provisioning, authenticated operator workflow and hardware failure coverage remain incomplete |

Current host-side physical-test preparation now includes:

- successful `main` CI retention of the deterministic native-source archive plus its
  inner SHA-256 sidecar after exact pinned-upstream reproducibility verification;
- `scripts/device-candidate-package.sh` for the owner-operated, non-root package-only
  Theos build and offline six-file candidate review;
- `scripts/prepare_physical_test.py`, which verifies exact source/candidate sidecars,
  re-reviews the candidate, binds the current package evidence and creates one fresh
  immutable physical-test pack containing the exact owner upgrade, plan, manifest,
  checklist and Gate-B evidence template;
- `scripts/physical_test_evidence.py`, which computes the Gate-B verdict and refuses
  to call blocked, failed, incomplete, malformed or unevidenced steps a pass; and
- `docs/PHYSICAL_TEST.md` plus `docs/SMOKE.md` as the canonical owner handoff and
  real-device acceptance procedure.

PR #11 implementation-head CI run `35996086124` passed the full test suite,
`npm run check`, pinned-upstream source-bundle verification and verified artifact
upload. Final-head CI is still required after this STATUS/PLAN/evidence synchronization.

**Next meaningful step:** use the retained verified source artifact associated with a
successful `main` run. The owner extracts it into a fresh mobile-owned directory and
runs `./package-candidate.sh` as the non-root mobile user. Return the exact 0.1.1
`.deb`, `candidate-review.json` and `CANDIDATE_SHA256SUMS` unchanged. The host then
runs `scripts/prepare_physical_test.py`. Only after explicit owner approval of those
exact hashes may the owner perform replacement and separately approved activation,
then execute the physical Gate-B sequence with the owner present. The completed
`gate-b-evidence.json` must validate to `verdict: pass` before C–E advance.

No grant, deployment, pairing acceptance, SpringBoard reload/respring, passcode or
biometric action, or device UI input was performed by this 2026-09-24 host work.

---

## Historical status record — through 2026-09-23

# Status — 2026-09-23

**Overall goal incomplete. Host/source verification passes; real iOS observation and cross-network gates remain open.**

| Gate | State | Evidence / blocker |
|---|---|---|
| A: baseline and architecture | Implemented/documented | Pinned upstreams, notices, architecture, threat model and contract recorded |
| B: local vertical slice | Host implementation/simulated slice pass; actual-device observation pending | Host CI, corrected package review, artifact-bound replacement generation and deterministic 0.1.1 source/package handoff pass; the new candidate still requires owner native build/install/activation and real-device acceptance |
| C: remote slice | Not started | B hardware acceptance, overlay enrollment and separate networks required |
| D: fidelity/development | Deferred | No hardware calibration, scoped file/plist implementation, deployment or tested rollback |
| E: usability/hardening | Partial CLI/docs only | Full guided provisioning, authenticated operator page with real agent execution, hardware failure coverage pending |

Implemented source: pinned MIT ios-mcp module build, root-peer-only local UI socket,
independent SSH forced-command helper, owner-only grants/rotation/revocation/stop,
shared lease fencing, deadlines, bounded requests, latest-observation/tree checks,
durable mutation uncertainty and duplicate handling, no raw screen retention,
SDK image results, typed fixture-only MCP tools, benign native fixture, CLI doctor/
pair-key pinning/config output/status/stop, reproducible source hashes and notices,
an offline fail-closed reviewer for replacement UI packages, a generator for
hash-bound owner-run UI replacements that retains the prior reviewed package, and
a deterministic native-candidate source/package-review handoff for version 0.1.1.
Local active-control/stop strip is source-only and needs native validation.

Host: macOS, Node 20.5.0, npm 9.8.0, Python 3.11.4, Codex 0.155.1, Command Line Tools.
Missing: iPhoneOS SDK, Theos, Go, idevice_id/iproxy and Tailscale in inspected paths.
USB inventory was inconclusive because the system profiler reported IO errors.

Owner supplied a private-LAN phone address. SSH port 22 is reachable (OpenSSH 9.7),
and username is `mobile`. Owner supplied a saved ECDSA fingerprint and authorized
continuing despite unknown prior trust history. A matching, temporary strict pin
was used for one read-only SSH attempt; authentication failed (exit 255). No
remote command ran. Device hardware/iOS/bootstrap/privileges/lock/packages remain
unknown. Persistent host trust was not modified.

No upstream source modifications, live Codex configuration edits, deployments,
new device credentials/grants, resprings, restarts or external resources created.

Next: create the deterministic 0.1.1 source archive from the pinned checkout; the
owner verifies/transfers/extracts it in a fresh mobile-owned directory and runs the
non-root `package-candidate.sh`; return the exact `.deb`, review JSON and hashes;
generate the hash-bound replacement and prepare the specific deployment/activation
review. Hardware acceptance remains the documented Gate-B fixture sequence. See
`docs/UI_UPGRADE_REVIEW.md`, `evidence/native-candidate-bundle.md`, and `docs/SMOKE.md`.

## Cancellation hardening continuation

Previous goal turn classified as progress: it created implementation and executable
evidence. This continuation fixes a confirmed transport gap: pre-cancelled requests
now start no SSH process; uncertain mutations await one bounded, authenticated
session cancellation without replay. The UI checks helper socket liveness immediately
before input, including after waiting for the main queue. Shared `BridgePeer.h`
compiled and passed a host socket test; full iOS UI build remains unverified.

`npm test`: 16 Node + 30 Python = 46 passes, no skips. `npm run check` passes.
See evidence/cancellation-tests.txt. Device username/host-key verification and the
iOS build toolchain remain prerequisites; no new device access was attempted.

## Owner lifecycle continuation

Previous turn classified as progress (cancellation implementation and tests).
Owner initialization now validates all paths before creating state and cleans up
only its new files on ordinary setup failure. Administrative policy writes are
serialized; symlink policy/lock/journal paths fail closed. Stop/revoke/rotation
disable the native lease before policy/session changes. Resume clears previous
grants and sessions. These operations remain outside MCP and require independent
root administration in deployment.

`npm test`: 16 Node + 44 Python = **60 passes**, zero skips. `npm run check` passes.
Fourteen new lifecycle tests use isolated synthetic owner state; no live grants,
credentials or phone changes were made. Full output: evidence/owner-lifecycle-tests.txt.
Device pairing and iOS toolchain blockers are unchanged; hardware gates remain open.

## Blocked audit — 2026-09-19

Goal blocked at the actual-device gate, not complete. The same prerequisite gap
has persisted across the initial implementation turn and three continuations.
Prior turns made independent progress (implementation, cancellation, owner
lifecycle); that does not satisfy hardware acceptance. The next required step is
verified owner access and native compilation, before broader device powers.

Revalidated now: no installed `/etc/device-bridge/gateway.json`; no existing host
trust entry for the supplied phone; Xcode selection remains Command Line Tools;
`xcrun --sdk iphoneos --show-sdk-path` still fails; no alternate Xcode iPhoneOS SDK
or Theos found in the checked standard locations. SSH username and independent
fingerprint verification have not been supplied. No live build/test process is
being awaited. Last completed host suite remains 60 passes; no hardware passes.

Resume with the phone's SSH username and locally verified host-key fingerprint,
then an owner-authorized iPhoneOS SDK/Theos build environment (local or a specified
build host). Do not provide passwords/private keys in chat. First resumed action:
read-only device inventory over verified SSH; native build and artifact preflight
must precede specific deployment approval. Later remote/fidelity/development/UI
gates retain their original scope and remain incomplete.

## Pairing update — 2026-09-19

Owner supplied SSH username `mobile` for `DEVICE_ADDRESS:22`. Public-only
ED25519 key scan returned the same previously observed fingerprint. Independent
owner verification remains pending; the key was not trusted and no login was
attempted. SDK/Theos and actual hardware acceptance remain blocked as above.

## Owner-authorized pairing attempt — 2026-09-19

Owner elected to continue with the saved ECDSA public fingerprint despite unknown
trust history. Fresh ECDSA scan matched
`SHA256:OWNER_REPORTED_ECDSA_FINGERPRINT`. One BatchMode SSH attempt
to `mobile@DEVICE_ADDRESS:22` used a temporary strict known-hosts pin, no forwarding
and the reviewed read-only inventory script. SSH rejected available credentials:
`Permission denied (publickey,password,keyboard-interactive)`, exit 255. No remote
command ran, no password was tried, and no persistent trust or device state was
changed. Authentication and native toolchain prerequisites still block gate B.
This is owner-accepted first-use trust, not independent physical verification.

## Owner-reported inventory — 2026-09-19

Owner pasted results from their existing SSH terminal: `uid=0(root)`,
`gid=0(wheel)`, model/machine output `iPhone14,3`, kernel build `20C65`,
`/var/jb`, and `/Library/`. Reported executables:
`/var/jb/usr/bin/{python3,dpkg,launchctl,clang,ldid}`. These are user-reported
observations, not an authenticated bridge probe. The `/Library/` line does not
match the requested literal `/Library/MobileSubstrate` path, so it does not verify
that directory. Root identity describes this terminal only; it does not establish
root access for the bridge or authorize root deployment. Presence of clang/ldid
does not establish a usable SDK, Theos, signing setup, or successful build.
Python sqlite3/socket/fcntl imports, actual bootstrap type, lock state and native
compatibility remain unverified. No UI or deployment acceptance test passed.

## Owner-reported runtime checks — 2026-09-19

Owner reports Python 3.9.9, SQLite 3.39.5 and successful imports of sys, sqlite3,
socket and fcntl. Clang reports Procursus 16.0.0, target arm64-apple-ios16.0,
installed in /var/jb/usr/bin. THEOS environment value is /var/theos. Shell glob
errors interrupted directory inspection; SDK and Theos installation remain
unverified. Host ast parsing accepts helper.py and owner.py under Python 3.9
grammar; this is not a Python 3.9 execution test or an on-device helper test.
No new login, file transfer, build, installation or UI test occurred.

## Device build bundle — 2026-09-19

Owner reports Theos resolves to /private/var/theos, common.mk exists, and SDK
directories include iPhoneOS16.5.sdk and /var/jb/usr/share/SDKs/iPhoneOS.sdk.
These are directory checks, not evidence of valid SDK contents or compilation.
Prepared source-only build/device-bridge-build-20260919-v2.tar.gz, SHA256
b9ce68054752a1ac0cde4feb63ce67ea71807155fd63877b1ec704a7b97378b8.
The bundle includes pinned executor modules, fixture, notices and a non-root-only
build-check.sh using explicit make all targets (no installation/activation).
Verified all 52 manifest entries and archive paths/types; shell syntax check passed.
Host npm test: 16 Node + 44 Python passes. npm run check passed from device-bridge;
an initial invocation from its parent failed due to no package.json there.
Native compilation still pending. No archive has been transferred to the phone.

## Public source preparation — 2026-09-19

Owner reports source archive transfer completed (121 KB); device compilation is
still pending. Public documentation omits private LAN address, host fingerprints
and host user paths. Original local records remain in ignored build storage.
Generated archives, dependencies, caches and runtime credentials are excluded.

## First owner-run native compilation — 2026-09-19

Owner supplied a compiler error from the mobile account using iPhoneOS16.5.sdk:
fixture main.m arm64e compilation failed with Wproperty-attribute-mismatch for
UIApplicationDelegate.window. Corrected the fixture declaration to nonatomic,
strong to match the SDK protocol. This is an actual owner-run build failure, not
a passed hardware gate. Native compile retry is pending; executor compilation,
installation and UI behavior remain unverified. No private device paths retained.

## Native executor compiler fixes — 2026-09-19

Owner reports fixture compiled, linked, merged and signed for arm64 and arm64e.
No installation or UI execution yet. Executor compile failed: missing closing
parenthesis, Handle symbol collision with MacTypes.h, and missing roothide.h from
AppManager/MCPProcessUtil. Fixed syntax/name; removed unused broad app/process
modules from prepared sources and build. Fixture launch uses the same guarded
LaunchServices selector directly and reports dispatched; foreground state uses
the retained AccessibilityManager resolver, leaving unresolved identity unknown.
No Roothide path shim or additional dependency added. Native retry pending.

## Upstream warning flag — 2026-09-19

Owner-run v3 build again compiled/signed the fixture for both architectures.
Prior BridgeUI syntax/header failures no longer appear. Executor stops compiling
MCPAXNodeSource.m on 17 unused static functions under -Werror, on both arm64 and
arm64e. Added -Wno-unused-function matching the pinned upstream Makefile; no
global warning/error suppression. Native link, install and UI test still pending.

## Authenticated on-device build — 2026-09-19

Owner-opened SSH multiplex connection verified uid=501(mobile). Checked all v3
source manifest entries, applied reviewed warning fix with a backup, and built
fixture/executor on-device with 120-second per-target timeouts. Both artifacts
link/sign for arm64 and arm64e; lipo and SHA256 recorded in
evidence/native-build-artifacts.json. SystemVersion reports iOS16.2 / 20C65.
Installed ElleKit1.2 advertises mobilesubstrate compatibility. No bridge packages
are installed; no helper state or UI socket directory was found.

Initial noninteractive make failed because bash startup emitted Hi into Theos pwd
output. Explicit bash --noprofile --norc build shells resolve this without editing
owner startup files. Build succeeded with two sysctl-not-found warnings (host
parallelism discovery); these did not prevent compilation. Full sanitized native
output: evidence/native-build.txt. This is a real native build pass, not a UI,
installation, recovery or remote-network pass. Nothing installed or restarted.

## Package and runtime preflight — 2026-09-19

Packaged both components as mobile without installation. Corrected doubled
rootless documentation prefix and added integration-license coverage to both
packages, then rebuilt. Reviewed final control/data archives: only expected
regular files/directories, root ownership, no maintainer scripts, links, setuid
bits or traversal. Exact artifacts/file hashes: evidence/package-preflight.json.
Retrieved both reviewed packages to ignored host build storage and verified hashes.
Fixture/UI package status and all installation destinations are absent.

38 helper/owner tests passed on phone Python3.9.9 in temporary mobile-owned state;
these use simulated UI and do not prove privileged deployment or real UI control.
No live credential/grant or system service was created. Root-owned recovery
locations were inspected read-only. uicache help confirms per-bundle register and
unregister without respring. Fixture-only owner installation proposal is concrete
in docs/INSTALLATION_REVIEW.md; executor activation remains held for recovery.

## Pairing compatibility continuation — 2026-09-19

Previous goal turn: progress (native package review and phone Python evidence).
Specific fixture installation approval is pending; no device mutations this turn.
Found a real setup gap: CLI accepted only ED25519 despite the owner using ECDSA.
Added explicit --key-type ecdsa with default ED25519 and no implicit fallback.
Verifier rejects mismatched fingerprints, algorithms, wire labels, endpoint,
ambiguous scan output and malformed key encoding. No live trust/credential changes.
Five pairing unit tests added; native package candidates and approval scope unchanged.

## Installation approval gate audit — 2026-09-19

Previous goal turn made progress (ECDSA CLI implementation/tests). The specific
fixture-install approval has remained unanswered across the package-review turn
and two automatic continuations. Continuation is not approval for package code
execution under the owner's explicit permission requirements.

Read-only revalidation: SSH master is alive and account is mobile uid501; reviewed
fixture package still matches its recorded SHA256; fixture destination, both
bridge packages and shared helper state remain absent. An SSH master is an access
channel, not a running build job; no pending build/test is being awaited. All
independent preparation needed for the next gate is complete. Mark goal blocked
at this approval boundary, not complete. Resume after owner explicitly approves
the fixture-only installation/registration described in docs/INSTALLATION_REVIEW.md.
Executor activation, recovery, MCP UI, cross-network and remaining original gates
remain incomplete. No phone state changed in this audit.

## Approved fixture step, authentication prerequisite — 2026-09-19

Owner said go ahead to the concrete fixture-only installation/registration. This
approval persists. SSH remains uid501; sudo -n id reports a password is required.
No password attempted or requested in chat. Package hash/absent destination were
reverified. A specific owner-run installer was staged (not executed), with protected
root staging, expected package hash, dry run, no-triggers install, installed-file
hashes, per-bundle registration and partial-outcome journal. Phone Python read-only
preflight passed. Initial staging command had a quoting SyntaxError before any
write; corrected staging succeeded with matching source hash.

Four installer preflight tests added: nonroot/existing destination/corrupt or
symlink package/dry-run failure. Host suite: 21 Node + 48 Python = 69 passes;
syntax checks pass and installer py_compile passes. No live install has occurred.
Next owner action is sudo authentication for the approved, hash-pinned installer,
not renewed permission. Executor/restart/grants remain outside this approval.

## Owner fixture installation result — 2026-09-19

Owner supplied installer output: fixture 0.1.0-2+debug unpacked/configured; all
three installed-file hashes verified; per-bundle uicache registration succeeded.
Registered display name Bridge Fixture, bundle ID dev.devicebridge.fixture.
Dpkg reports install ok triggers-awaited, so package state is not yet settled.
Do not process arbitrary pending triggers or run global uicache/respring. Next
inspect this package's Triggers-Awaited and Triggers-Pending fields and review the
exact handler before any execution. Owner manual app launch is still unverified.

An independent read-only SSH recheck failed before running the remote command
(connection closed, shared SSH channel unavailable). The result above is owner
terminal evidence, not a fresh agent-side verification. No executor, control grant,
restart or helper deployment occurred. Private container/bootstrap paths omitted.

## Fixture launch failure / diagnostics pending — 2026-09-19

Owner reports the fixture crashes on launch and has no icon. Source Info.plist
contains no icon resources, confirming the icon omission; crash cause is unknown.
Owner changed network address; public ECDSA scan matched the existing accepted
pin. Reopened owner SSH master reports locally alive, but diagnostic request
returned no output and a separate five-second TCP/SSH probe timed out. Cancelled
only the agent diagnostic client (exit143), leaving owner master unchanged. No
crash report was retrieved, no package/signing changes or restarts performed.
Resume crash-specific read-only collection after actual phone reachability is
restored. Do not infer code-signing or entitlement cause without crash evidence.

## Fixture crash diagnosis and replacement candidate — 2026-09-19

Slower bounded SSH requests succeeded as uid501. Two latest fixture-only crash
summaries show EXC_BAD_ACCESS/SIGBUS, top frames libobjc readClass, map_images and
dyld initialization, before app UI. Reports do not classify termination as code
signing. Root cause remains unproven; no raw reports, device/container identifiers
or unrelated app logs retained. Fixture is install ok triggers-awaited, awaiting
uikittools. Its read-only inspected trigger handler invokes uicache -a; not run.

A minimal Foundation runtime probe compiled/signed as arm64 but was killed with
signal9 on direct execution. This does not establish the fixture cause; no signing
entitlement/bypass changes were made or additional probe variants executed.

Prepared fixture0.1.1 as arm64-only to test the architecture hypothesis; kept
executor architectures unchanged. Added original geometric icon PNGs at 60/120/180
and bundle metadata; source SVG and optional Pillow-pinned generator included.
Theos documents arm64e ABI/toolchain constraints at
https://theos.dev/docs/arm64e-deployment ; these inform the hypothesis, not proof.
Candidate compiled/signed/packaged on phone; package control has no scripts, data
contains only six fixture bundle files. Hashes: evidence/fixture-candidate-preflight.json.
Native build is a pass; candidate launch is NOT tested and crash fix NOT confirmed.
Host suite 21 Node + 49 Python =70 tests passed, plus syntax checks.

## Approved fixture replacement staged — 2026-09-19

Owner explicitly confirmed replacement approval. Read-only SSH preflight verified
uid501, expected installed0.1.0 binary/status and candidate package hash; sudo -n
still requires a password. Prepared scoped owner upgrade with prior-version/file
collision checks, protected previous/candidate package retention, dry-run guard,
no-trigger install, new-file verification, per-app registration and outcome journal.
Staged script on phone; its read-only Python preflight verifies all previous files
and both packages. Upgrade was NOT executed. Owner local sudo authentication is
the remaining immediate prerequisite; no new approval is needed for this artifact.

Three upgrade test cases pass (including both settled and triggers-awaited prior
state): unexpected version, changed files and failed dry-run all stop mutations;
prior package retained before attempted install. Host totals:21 Node +52 Python
=73 passes; syntax checks pass. Runtime launch and crash fix remain unverified.

## Fixture 0.1.1 installation verified — 2026-09-19

Owner ran the approved replacement: per-bundle registration succeeded and previous
package was retained by the installer. Independent mobile SSH verification now
confirms installed0.1.1-1+debug, all six expected file hashes and root ownership.
Evidence: evidence/fixture-0.1.1-installed.json. Dpkg still awaits uikittools; no
global trigger handler was run. Actual icon appearance, launch and UI behavior
remain pending owner observation. Do not call the crash fixed from file hashes.
No executor/helper deployment, grants or restart occurred.

## Owner-visible fixture feedback — 2026-09-19

Owner reports0.1.1 icon appears, three squares are visible and text can be typed,
but no visible feedback. This is owner-observed UI launch evidence, not agent
screenshot/AX/control evidence. The squares are deliberate small target buttons.
Source inspection found a forced white background with theme-dependent label/text
colors, allowing white-on-white feedback in dark appearance. User appearance mode
has not been independently verified; the contrast defect is confirmed in source.

Prepared fixture0.1.2 using systemBackgroundColor/labelColor, explicit input
background, Button1/2/3 captions, explanatory text and Echo: prefix. Small target
bounds remain unchanged for later calibration. If matching the echo label through
MCP, expected_text must include the Echo: prefix; no implicit submission is added.
Host tests remain73 passes; syntax checks pass. This source change is not yet
installed. Current owner-approved0.1.1 installation remains unchanged.

Feedback-candidate native build response timed out after110 seconds. No success
claim or automatic retry; inspect existing candidate/process on restored connection
before resuming. Remote make was bounded to90 seconds after it started. No package
installation was requested. Host-tested source is committed separately from native
verification, which remains unknown for0.1.2.

## Independent recovery-helper preparation — 2026-09-19

Connection responsive again. Read-only inventory found helper target parents root
protected and shared state absent; no feedback-candidate directory was found in
the checked /tmp namespace, so the timed-out0.1.2 build is still unverified and
was not replayed. Focus returned to the required independent recovery gate.

Implemented a self-contained owner setup generator/template: exact source payload
hashes, protected fresh targets, isolated installed-helper CLI checks, bounded
subprocesses, stopped/revoked final state and no grants. No SSH/service/UI changes.
Staged owner-helper-setup-v2.py under mobile home and ran read-only preflight on
phone successfully; no root setup executed. Scope reviewed in docs/HELPER_SETUP_REVIEW.md.
Host tests77 pass (21 Node +56 Python), syntax checks pass. Four new tests cover
nonroot denial, payload tampering, preflight-before-write and actual policy state
checks in an isolated no-UI test harness. Await owner-authenticated execution for
actual root/helper evidence; do not claim installation from unit tests.

## Owner helper installed and recovery checks passed — 2026-09-19

The owner executed the hash-pinned setup as root on the test phone. The installed
helper, owner CLI, and license files are root-owned with the reviewed hashes in
`evidence/phone-helper-setup-tests.txt`. The owner-run result passed missing and
revoked credential rejection, status/stop/cancel without UI, no-grant session
denial, and the final stopped state. The public lease is disabled, the operator
credential is revoked, there are no grants, and no UI package or runtime key was
installed by setup.

Read-only SSH inspection confirms the device SSH daemon uses `AuthorizedKeysFile
.ssh/authorized_keys` and the root account home resolves to `/var/jb/var/root`.
This identifies the restricted-key target; it does not authorize changing it.
Runtime pairing and host gateway configuration remain the next gate. Screen/UI
activation remains disabled until that independent recovery path is verified.

## Host gateway verified — 2026-09-19

The owner installed the protected gateway configuration under `/etc/device-bridge`
using the reviewed installer and completed its nonsecret config file after the
installer correctly refused a second overwrite attempt. The gateway process now
loads root-owned configuration and known-host files plus operator-owned 0600
runtime key/credential files. Real gateway `status` and `capabilities` calls
returned successfully through the forced-command SSH path. The device reports
`helper_online: true`, `state: recovery_required`, no UI socket, and no active
lease; capabilities remain unverified until the restricted UI component is
installed and an owner-approved fixture session is granted. No UI activation,
respring, or control grant was performed.

The reviewed UI package (`748c29c121e8468e67e86ce117a3052cbf0ec9cea75ee766e6e9a5ac86e2b212`)
was copied to the phone's mobile-owned temporary path and its SHA-256 was
verified remotely. It has not been installed or activated. Installation and any
SpringBoard reload remain explicit owner-approved actions.

After owner approval, `scripts/install_reviewed_ui.py` was staged on the phone
with SHA-256 `c02cd3083dbadec8a7ab5b32c9f385c97012f9c548bba9f51f4dbefebf3c6bf5`.
Its package source hash was rechecked remotely. The script uses a protected
root staging directory, `dpkg --no-act --no-triggers` before installation,
exact dylib/plist hash verification, and no reload. It has not been executed.

Owner execution completed the approved install. Independent mobile verification
matches the expected dylib and plist hashes, and the installed package reports
`0.1.0-2+debug` with `triggers-awaited`. Gateway status remains
`recovery_required` with `ui_socket_present: false`, as expected before a
SpringBoard reload. No grant or input was issued.

## Restricted runtime transport verified — 2026-09-19

The owner provisioned a dedicated Ed25519 key with an SSH forced command and
rotated a distinct helper credential. A direct host test using the real phone
returned an authenticated `status` response through the forced helper. The
response reports `helper_online: true` and `state: recovery_required`; the UI
socket is absent, the public lease remains disabled, and no control session or
UI activation was attempted. An empty credential was rejected before this test,
and the key cannot open a shell or forwarding channel. Host gateway installation
and configuration validation remain pending; the runtime pairing gate itself is
now verified.

The owner then approved one controlled `sbreload`. After reconnect, the real
gateway reports `ui_socket_present: true`; independent SSH inspection finds the
socket at `/var/mobile/Library/DeviceBridge/ui.sock` with mode `0600` and mobile
ownership. The helper still reports `recovery_required`, the public lease is
stopped, and no grants or input have been issued.

## First real gateway session — launch outcome uncertain — 2026-09-19

After the owner cleared STOP and issued a five-minute fixture control grant, the
real gateway opened session `ef1ed0d8-7e7e-484d-a138-cf49d65b892c`. The launch
request `98d79925-7220-4ae4-ab1c-a675dd699d80` returned `OUTCOME_UNKNOWN` after
the bounded execution/verification window. Its durable result record preserved
that error; it was not replayed. The session was cancelled through the
authenticated gateway and reports stopped with no held contacts. Read-only
inspection confirms the fixture remains registered and no new crash report was
created at the checked path. Real element observation and text input are not
passes until the launch state is resolved with a fresh owner-approved session.

The owner then applied the independent STOP command through the SSH recovery
channel. A fresh gateway status confirms `state: recovery_required`,
`helper_online: true`, and no control lease; the UI socket remains present but
is fail-closed by the STOP latch. This is the documented recovery state after
the uncertain launch/display incident. No reboot or repeat launch was attempted.

After the owner reported the display responsive, the owner cleared STOP and
issued a fresh fixture grant. A new session first returned `DEVICE_LOCKED`; it
was cancelled without input. After the owner unlocked the phone and manually
opened Bridge Fixture, observation returned `RECOVERY_REQUIRED` after its
bounded timeout. That session was also cancelled, with no tap, text, or launch
action dispatched. The real device observation gate therefore remains
unverified and the UI executor requires diagnosis before another session.

## Observation resilience candidate — 2026-09-23

Source review identified one deterministic failure conversion in the executor:
the bounded compact-accessibility semaphore timeout returned `RECOVERY_REQUIRED`
immediately even when the benign fixture remained unlocked and foreground. A
completion branch now adds a fail-safe state-only observation mode for timeout or
unavailable/invalid compact AX payloads. It rechecks the lease and deadline and
requires the exact same epoch, fixture PID/app, lock state and screen state before
and after the bounded query. The degraded result contains no AX elements and skips
screenshot capture, so it cannot mint element references or authorize a blind tap.

The helper already permits an empty element list while deriving tap authority only
from stored element references. New simulation-only regression tests cover fixture
launch verification from stable foreground state and rejection of a fabricated tap
reference. Host GitHub Actions CI runs `npm ci`, `npm test`, and `npm run check`.
The first run exposed and fixed an existing macOS-only `/private/tmp` assumption in
the AF_UNIX test harness. PR run `35852141370` then passed all **21 Node + 59 Python
= 80 tests** and `npm run check` on Ubuntu. Contract semantics and source/CI evidence
are recorded in `docs/CONTRACT.md` and `evidence/observation-resilience-review.md`.

This does **not** close gate B yet. The candidate has not been compiled with the
iPhoneOS toolchain, packaged, installed, or exercised against the real AX runtime.
The prior hardware result remains the latest hardware evidence: real observation
returned `RECOVERY_REQUIRED`. Advance only after an owner-approved native replacement
is built/reviewed/installed, then re-run the fixture
observe/launch/observe/tap/Unicode/cancel sequence with recorded evidence.

## Native package review hardening — 2026-09-23

Added `scripts/review_ui_package.py` as an offline, no-install preflight for the
next restricted UI replacement. Follow-up inspection against `device/Makefile` and
`evidence/package-preflight.json` corrected the package model: the actual package
architecture is `iphoneos-arm64` and the payload is exactly six regular files—the
restricted UI dylib/filter plist plus four license/notice files. The reviewer rejects
maintainer scripts/triggers, extra payloads and non-regular entries and emits exact
package/payload hashes with explicit limitations.

PR #3 CI run `35853561704` passed the original implementation. PR #4 regression
coverage exercises the corrected six-file package plus rejection of maintainer
scripts, extra payloads, symlinks/non-regular entries and identity, version and
architecture mismatches. This remains host/source evidence only; no replacement
package has been built, signed, transferred, installed or executed on the phone.

## Artifact-bound UI replacement generation — 2026-09-23

Added `scripts/prepare_ui_upgrade.py` and `scripts/ui_upgrade_template.py` for the
next owner-approved restricted UI replacement. The generator re-reviews candidate
bytes, verifies the current preflight describes exactly one expected package and
six-file payload, and emits create-only installer/plan files bound to exact old/new
package versions, sizes, SHA-256 values and per-file hashes.

The generated owner script requires root but never accepts/elevates with a password.
It verifies live current package state and file hashes before mutation, requires the
exact previous reviewed `.deb` and candidate `.deb`, reads them with `O_NOFOLLOW`,
retains protected copies under `/var/root`, runs `dpkg --no-act --no-triggers`,
installs with triggers suppressed, verifies every resulting candidate file, records
a protected outcome journal, and leaves the previous package available for a
separately reviewed rollback. It performs no SpringBoard reload/respring, trigger
drain, credential/grant change, fixture launch or UI input.

PR #4 final CI run `35855254311` passed `npm ci`, `npm test` and `npm run check` on
Ubuntu and was merged as `9e3d548e129f0487d03e8ab02586ceaae1dca3b2`. Gate B remains open: the
observation-resilience candidate still needs a real native build, corrected package
review, specific owner deployment approval, activation and the documented
real-device acceptance sequence.

## Deterministic 0.1.1 native candidate handoff — 2026-09-23

The restricted UI observation-resilience candidate is now versioned `0.1.1`. The
source-bundle generator normalizes tar/gzip metadata and rejects symlink/non-regular
entries, while preserving the pinned-upstream byte verification performed by
`prepare_executor.py`. Identical reviewed source bytes therefore produce identical
archive bytes and SHA-256 values. The bundle contains a complete source manifest,
`CANDIDATE_VERSION`, the compile-only build check, a non-root package-only candidate
script and the offline six-file package reviewer.

The package-only script verifies the extracted source manifest before compilation,
refuses stale output, checks control version/architecture, builds only the executor
with `FINALPACKAGE=1`, requires exactly one regular `.deb`, reviews it offline as
version `0.1.1` / `iphoneos-arm64`, and writes `candidate-review.json` plus
`CANDIDATE_SHA256SUMS`. Static regression coverage confirms there is no install,
package-manager, SSH or reload/respring command in this path. The flow is documented
in `docs/UI_UPGRADE_REVIEW.md`; detailed source/verification scope is in
`evidence/native-candidate-bundle.md`.

PR #5 implementation-head CI run `35855946445` passed the full `npm test` and
`npm run check`. Final-head CI remains required after these documentation/status
updates. No 0.1.1 native package has been built, transferred, installed, activated,
or exercised on the phone by this GitHub-only work, so Gate B remains open.

## 2027-01-02 · Gate B still open
Owner-reported UI status and two payload hashes match historical records. Four documentation
files, package review and runtime behaviour remain unverified on hardware. The checker now
recognises the observed Dopamine layout and preserves the logical paths in its report.
