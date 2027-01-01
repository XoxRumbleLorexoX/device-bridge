"""Read-only Gate B checkpoint guide. Never issue or replay device actions."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from physical_test_evidence import REQUIRED_STEPS, validate

GUIDANCE = {
    "environment_inventory": "Verify phone model, build, bootstrap, package hashes and recovery. Record device fields and owner presence.",
    "auth_and_peer_boundaries": "Record the documented authorisation and local peer checks.",
    "session_open": "Confirm live owner presence, STOP and a fresh five-minute fixture grant before opening a session.",
    "fixture_launch_and_observe": "Check foreground, control strip, image and elements via the real MCP client.",
    "target_tap": "Review prior outcomes first. Use fresh observed references and verify exact counts and locations.",
    "unicode_input": "Check keyboard state and previous echo first. Verify exact Unicode without submission.",
    "stale_and_lock_negative_cases": "Record stale, locked and unsupported action denials.",
    "cancel_and_local_stop": "Verify cancellation, local STOP and rejection of previous references.",
    "revocation_and_recovery": "Record owner-supervised revocation and recovery from docs/RECOVERY.md.",
}


def inspect_pack(root):
    manifest = json.loads((root / "physical-test-manifest.json").read_text())
    if manifest["state"] != "physical_test_prepared_not_deployed":
        raise ValueError("unexpected handoff state")
    record = json.loads((root / "gate-b-evidence.json").read_text())
    expected = {
        "repository_commit": manifest["repository_commit"],
        "source_bundle_sha256": manifest["source_bundle"]["sha256"],
        "candidate_deb_sha256": manifest["candidate"]["sha256"],
        "upgrade_installer_sha256": manifest["upgrade"]["installer_sha256"],
    }
    if expected != record["source"]:
        raise ValueError("source differs from manifest")
    installer = root / "owner-ui-upgrade.py"
    if hashlib.sha256(installer.read_bytes()).hexdigest() != expected["upgrade_installer_sha256"]:
        raise ValueError("installer digest mismatch")
    result = validate(record)
    errors = result["validation_errors"]
    allowed = {"device." + k + " is required" for k in ("model", "build", "ios_version", "bootstrap")}
    allowed.add("safety.owner_present must be true for a Gate-B pass")
    if set(errors) - allowed:
        raise ValueError("invalid evidence or unsafe state")
    steps = result["steps"]
    for name in REQUIRED_STEPS:
        if steps[name]["outcome"] in ("fail", "blocked"):
            return 2, "Hold at " + name + ". Investigate evidence before any further input."
    if errors:
        return 2, "Preflight pending. " + " ".join(errors)
    for name in REQUIRED_STEPS:
        if steps[name]["outcome"] != "pass":
            return 2, name + " — " + GUIDANCE[name]
    if result["verdict"] != "pass":
        raise ValueError("validator did not pass")
    return 0, "Evidence schema passed. Independent hardware review still required."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    args = parser.parse_args()
    try:
        code, message = inspect_pack(args.pack)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print("Invalid or missing pack. Check manifest, installer and evidence locally.", file=sys.stderr)
        return 1
    print(message)
    print("Follow docs/PHYSICAL_TEST.md and docs/SMOKE.md. Never replay uncertain input.")
    return code


if __name__ == "__main__":
    sys.exit(main())
