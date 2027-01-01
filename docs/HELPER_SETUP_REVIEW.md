# Owner recovery-helper setup

## DB-23 refreshed source-only candidate (2026-10-10)

DB-23 changed the helper's native-state acceptance. The former v5 no longer
matches the current source; **do not execute or deploy v5**. A new host-only
candidate was generated and independently compared byte-for-byte to its current
embedded helper/owner/LICENSE/template source **without executing it**:

`build/owner-helper-setup-DB23-20261010/owner-helper-setup-v6.py`

SHA-256: `7ff673e4e4729ac0491105ef29effcac6d1b20a7f512322939d275477789355e`.
Adjacent `owner-helper-setup-v6-review.json` has status
`verified_against_current_host_source_not_installed`,
`device_installed: false`, `device_tested: false`, plus individual source hashes.
To repeat this **offline** review from `device-bridge/`:

```sh
python3 scripts/prepare_helper_setup.py \
  --review build/owner-helper-setup-DB23-20261010/owner-helper-setup-v6.py
```

The generated `.py` is **not** the native UI `.deb` required for hardware
acceptance and is not permission to install or modify the phone. Regenerate
and re-review after any embedded source or template change. Device Gate B
remains open pending separate owner approval and physical acceptance.

---

## DB-22 refreshed source-only candidate (2026-10-10)

DB-22 changed the embedded helper's accessibility preflight. Previous v4 is
now **stale**: its current-source review rejects it, so do not execute or
deploy v4. A new local, non-executed, non-installed v5 was prepared:

`build/owner-helper-setup-DB22-20261010/owner-helper-setup-v5.py`

SHA-256: `4a66001e5f092140fe86b5e843c2fa659afcaf4db78364d82e0f6f64064b857d`.
`owner-helper-setup-v5-review.json` beside it records
`verified_against_current_host_source_not_installed`, exact embedded-source
and template SHA-256 hashes, `device_installed: false`, `device_tested: false`.

To repeat the **offline** current-source comparison, from `device-bridge/`:

```sh
python3 scripts/prepare_helper_setup.py \
  --review build/owner-helper-setup-DB22-20261010/owner-helper-setup-v5.py
```

This is recovery-helper setup source, **not** the separately required native
`dev.devicebridge.ui_0.1.1_iphoneos-arm64.deb` nor permission to install,
grant privileges, or perform device tests. Any subsequent source or template
change invalidates the review and requires a new candidate/hash/owner approval.

---

## DB-21 refreshed host candidate (2026-10-10)

Helper source changed after v3. The older candidate is verified **stale** by
the current-source reviewer and must not be executed or deployed. Prepared
offline v4 from the current source without executing it:

`build/owner-helper-setup-DB21-20261010/owner-helper-setup-v4.py`

SHA-256: `4bc6d44e9520c2142e04fb53a6a782e063244b4f34249fe27758dab482fe318a`.
Its neighboring `owner-helper-setup-v4-review.json` records source and template
hashes with `state: verified_against_current_host_source_not_installed`,
`device_installed: false` and `device_tested: false`.

Validate offline from the Device Bridge root:

```sh
python3 scripts/prepare_helper_setup.py \
  --review build/owner-helper-setup-DB21-20261010/owner-helper-setup-v4.py
```

This is only an owner recovery-helper *setup source*, not the required native UI
`.deb` and not approval to run it with elevated privileges. If embedded source
or template changes again, v4 will be stale and must be regenerated, reviewed
and independently approved before any owner-led deployment.

---

## DB-15 fresh host-only candidate (2026-10-09)

The obsolete v2 artifact remains unsafe for new deployment. A new v3 candidate
was **prepared and independently compared byte-for-byte against current host
source**, without importing or executing the candidate, at:

`build/owner-helper-setup-DB15-20261009/owner-helper-setup-v3.py`

SHA-256: `c15137b2939a998d8dd50745f0db2757fa34bd24f56e4a6a8e417ae7a5f5415a`.
The neighboring `owner-helper-setup-v3-review.json` records source/template
hashes and explicitly says `device_installed: false`, `device_tested: false`.
Both are local, Git-ignored **host artifacts**, not staged on the phone.

To verify this candidate before considering an owner handoff, run from the
Device Bridge root:

```sh
python3 scripts/prepare_helper_setup.py \
  --review build/owner-helper-setup-DB15-20261009/owner-helper-setup-v3.py
```

If any embedded source or the template has changed, review fails. A changed
source requires a **new filename** in a fresh directory and a fresh report:

```sh
python3 scripts/prepare_helper_setup.py --output build/NEW/owner-helper-setup.py
python3 scripts/prepare_helper_setup.py \
  --review build/NEW/owner-helper-setup.py \
  --report build/NEW/owner-helper-setup-review.json
```

Create `build/NEW/` yourself first, under a private host account. Preparation
and review both refuse to overwrite a pre-existing file; the reviewer refuses
symlinks, non-regular files and files over 1 MiB. Treat the review as valid only
against the exact source tree it checked. Changes after review invalidate it.
The historical v2 SHA-256 below is a known obsolete example, **not** an allowlist
entry. No candidate, including v3, is approved for privileged execution solely
because its hashes match. Owner-specific deployment review, a separate explicit
physical authorization and independent recovery checks remain necessary.

The previous v2 artifact was prepared and staged; it is not the current source.
DB-14 changed both `device/helper.py` and `scripts/owner_helper_setup.py`, so the
old staged v2 must **not** be used for any new setup. Regenerate, review, hash
and separately approve a new helper setup artifact before device use.
This is a new privileged bridge deployment,
separate from the fixture approvals. The owner authorizes it by running the exact
hash-verified sudo command in their own terminal; no password goes to the agent.

Generator: scripts/prepare_helper_setup.py. Reviewable template:
scripts/owner_helper_setup.py. Embedded payload consists only of device/helper.py,
device/owner.py and LICENSE, each with SHA256 verification. No secret is embedded.
Historical v2 SHA256 (obsolete after DB-14; do not deploy):
9fc62b5dd1a9b5a09bc10729114671c4cd12f66bb77edafe83651c9eb922e981.

## Changes and checks

Creates only these new root-protected locations, refusing pre-existing targets:

- /var/jb/usr/libexec/device-bridge: helper.py, owner.py, LICENSE (root-owned0644).
- /var/root/device-bridge: private0700 policy, SQLite journal and persistent STOP.
- /var/root/device-bridge-credentials: private0700 revoked test credential and
  setup-result.json (0600). Never paste the credential file into chat.
- /var/db/device-bridge: public0755 directory with disabled0644 lease JSON.

Runs the installed helper/owner using isolated Python subprocesses with bounded
timeouts. Checks missing credential rejection, authenticated status without UI,
no-grant session denial, independent stop, rejection of cancellation for a
nonexistent session, revocation and final state. Setup deliberately creates no
grants/sessions, so it does not demonstrate cancelling a valid active session.
Finishes with root STOP present, lease disabled, credential revoked and no grants.
No resume, screenshots, taps, package installation, SSH config/authorized_keys edit,
network listener, SpringBoard hook, respring or reboot is performed by this setup.
An initial credential exists briefly in root-only storage for these checks; it is
revoked before successful completion. Failed setup attempts stop/revoke best-effort,
retains evidence, and never claims the state is safe without passing final checks.

This proves only independent helper behavior when the owner actually runs it.
It does not establish remote runtime pairing or recovery from a real SpringBoard
crash. The source has already passed isolated mobile-user tests; those are not
privileged deployment evidence.

## Failure / recovery

On failure, do not repeat or remove directories automatically. Preserve root
state and review it. No arbitrary install scripts are transactional. An owner can
invoke the installed owner.py stop or revoke through the independent terminal;
these do not require the UI component. After successful setup, stop is already set.

For removal, first run owner.py uninstall --state /var/root/device-bridge through
the owner terminal. There are no newly registered services or SSH keys to disable
at this stage. Archive setup-result/state privately if desired, then remove only
the exact helper files and owner-created state/credential/shared directories after
checking they contain no unrelated files. Never delete the parent /var/root,
/var/db or /var/jb/usr/libexec directories. Actual removal remains untested.

Next gate: independently provision a restricted forced-command runtime key and
separate helper credential, verify remote status/auth-denial/stop/revoke, and only
then review UI executor installation/activation and a short fixture grant.
