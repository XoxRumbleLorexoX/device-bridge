# Contract v1

MCP names are stable; optional powers stay in capability discovery until implemented
and checked. Tools: `bridge_devices`, `bridge_capabilities`, `bridge_status`,
`bridge_session_open`, `bridge_observe`, `bridge_element_tap`, `bridge_text_insert`,
`bridge_app_launch`, `bridge_cancel`, `bridge_request_result`.

Inputs use strict Zod schemas. Requests carry device ID, UUID request ID and a wall
clock deadline within 30 seconds. UI requests also carry session ID, fence, scope,
and an observation ID except fixture launch. Clocks must be synchronized; no expired
request replay is attempted. Operator identity/credential/audience are added by the
transport, never accepted from model tool arguments.

Helper envelope:

```json
{
  "version": 1,
  "audience": "device-bridge/helper/v1",
  "device_id": "paired UUID",
  "principal": "owner-issued name",
  "credential": "secret supplied over SSH stdin only",
  "request_id": "new UUID",
  "deadline": 0,
  "method": "act",
  "session_id": "owner-grant session UUID",
  "fence": 1,
  "scope": "control",
  "observation_id": "fresh UUID",
  "action": {"kind": "insert_text", "text": "Ž 中文"},
  "expected_text": "Ž 中文"
}
```

Deadline 0 above is explanatory and intentionally invalid. Never copy the credential
into a URL, argument list, repo or log. Internal AF_UNIX messages are four-byte big
endian length followed by JSON; request limit 256 KiB, response limit 20 MiB. Root
peer UID is mandatory. The UI executor is serialized separately from the helper.

A result carries status, device/request identity, elapsed time, data or typed error
with `code`, `stage`, `next_step`. Mutation data distinguishes `dispatched` and
`verified`. `executed` is reserved for backends with stronger evidence. An
exact AX text postcondition requires the text to be absent in the fresh
pre-action fixture observation, then present in the new post-action AX tree.
Already-visible expected text is rejected with `PRECONDITION_NOT_MET` **before
input**, preventing a duplicate typing/tap falsely counting as verified.
The helper requires a nonempty, non-whitespace `expected_text` when supplied,
and includes `precondition_text_absent: true` in replies for successful
text-expected actions. The Mac refuses any successful action acknowledgement
(`dispatched`, `executed`, or `verified`) with a missing or false baseline
indicator. This checks only an AX text transition; it does not prove a
broader task completed or independently attest to the physical screen. A failed
postcondition after a successful dispatch remains dispatched (unverified).
A missing acknowledgement or failed after-observation returns OUTCOME_UNKNOWN.

Observation: observation ID, SpringBoard random process epoch, app PID, foreground
bundle, lock, capture time, screen point dimensions, scale/native scale/orientation,
compact elements with scoped refs, non-atomic consistency flag, optional native PNG
and image-to-screen affine scale/offset. A full observation reports
`observation_mode: "full"` and `ax_status: "available"`.

When the bounded accessibility query times out or cannot produce a valid compact
payload, the executor may return a fail-safe `observation_mode: "state_only"`
observation instead of converting known foreground state into `RECOVERY_REQUIRED`.
State-only observations require the same fixture to be unlocked and foreground both
before and after the bounded query, with epoch, PID, lock and screen state unchanged.
They contain `elements: []`, skip screenshot capture, and expose an `ax_status`
reason such as `timeout` or `unavailable`. They may verify that a fixture launch
reached the foreground, but they cannot authorize an element tap or satisfy an AX
text postcondition. Any state transition, expired deadline, revoked lease or STOP
still fails closed.

The helper and Mac transport both check the shape of every observation:
`full` requires `ax_status: "available"` and object-valued AX elements;
`state_only` requires an AX failure status (`timeout`, `unavailable`, `empty`,
or `invalid_payload`), an empty element list, `screenshot_status: "skipped"`,
and no `image` field. An unknown mode or a degraded observation containing AX
targets or image data is rejected. The helper records the observation mode in
its short-lived precondition and rechecks it immediately before input; both the
stored and fresh observations **must** be `full` for fixture taps or typing.
If AX degrades meanwhile, input is refused with `STALE_OBSERVATION`; no tap or
text is dispatched. This is host-reviewed code behavior, not on-device proof.

Additionally, the helper requires a strictly true `consistent` flag, a
nonempty string epoch, a positive integer (not boolean) app PID, finite positive
numeric `captured_at`, and finite positive numeric screen `width`/`height`
before storing or refreshing a control-capable observation. Malformed native
state produces `RECOVERY_REQUIRED` without authorizing fixture input. An AX
query callback that contains **both** partial AX data and an error is treated
as `state_only` with `ax_status: "unavailable"` and no screenshot. These
conditions are covered by Mac-side tests/source review; native build and actual
iOS results remain unverified.

No safe-area/keyboard occlusion or calibrated accuracy claim. Crop/streaming/AX-native
actions are not implemented. Images use MCP image content; image metadata stays in
structured content.

Errors include DEVICE_OFFLINE, DEVICE_LOCKED, UNSUPPORTED_CAPABILITY,
STALE_OBSERVATION, APPROVAL_REQUIRED, PERMISSION_DENIED, OUTCOME_UNKNOWN,
RECOVERY_REQUIRED, CANCELLED, DEADLINE_EXCEEDED, WRITER_BUSY, REQUEST_CONFLICT, INVALID_ARGUMENT.

Each capability reports source implementation, backend (top-level), status,
prerequisites, limitations and last_verification. All implemented native features
remain **unverified**, not supported, until a named device/build passes the hardware
suite. Hardware evidence does not automatically generalize to another configuration.

`CANCELLED` before transport means nothing was sent. Once a mutation may have been
sent, transport failure remains `OUTCOME_UNKNOWN`, even when the gateway confirms
a separate session cancellation. That bounded cancellation is awaited, not detached.
