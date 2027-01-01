import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { readFileSync, lstatSync, realpathSync } from 'node:fs';
import { isAbsolute, resolve, sep } from 'node:path';
import { z } from 'zod';

export class BridgeError extends Error {
  constructor(code, stage, next_step) { super(code); Object.assign(this, { code, stage, next_step }); }
}
export const Config = z.object({
  version: z.literal(1), device_id: z.string().uuid(), principal: z.string().regex(/^[a-zA-Z0-9_-]{1,64}$/),
  operator_uid: z.number().int().nonnegative(), host: z.string().regex(/^[a-zA-Z0-9][a-zA-Z0-9.:-]{0,252}$/),
  port: z.number().int().min(1).max(65535), user: z.string().regex(/^[a-z_][a-z0-9_-]{0,31}$/),
  known_hosts: z.string(), identity_file: z.string(), credential_file: z.string(),
  fixture_app: z.literal('dev.devicebridge.fixture'),
}).strict();

export function protectedPath(path, { uid = 0, privateFile = true, workspace = resolve(import.meta.dirname ?? new URL('..', import.meta.url).pathname, '..') } = {}) {
  if (!isAbsolute(path)) throw new BridgeError('PERMISSION_DENIED', 'configuration', 'Use absolute owner-controlled paths.');
  const real = realpathSync(path);
  const info = lstatSync(path);
  if (real === workspace || real.startsWith(workspace + sep) || info.isSymbolicLink() || !info.isFile() || info.uid !== uid || (info.mode & (privateFile ? 0o077 : 0o022)))
    throw new BridgeError('PERMISSION_DENIED', 'configuration', 'Use an owner-controlled regular file outside the editable workspace.');
  // Every parent must be protected from replacement by the agent account.
  let parent = resolve(real, '..');
  while (parent !== '/') {
    const st = lstatSync(parent);
    if (st.uid !== 0 || (st.mode & 0o022)) throw new BridgeError('PERMISSION_DENIED', 'configuration', 'Use a root-owned configuration directory with protected parents.');
    parent = resolve(parent, '..');
  }
  return path;
}

export function loadConfig(path) {
  protectedPath(path, { privateFile: false });
  const config = Config.parse(JSON.parse(readFileSync(path, 'utf8')));
  if (config.operator_uid !== process.getuid()) throw new BridgeError('PERMISSION_DENIED', 'operator', 'Run the gateway under the paired operator OS account.');
  protectedPath(config.known_hosts, { privateFile: false });
  // Runtime credentials are readable by the dedicated gateway account, never agent-editable policy.
  for (const p of [config.identity_file, config.credential_file]) protectedPath(p, { uid: config.operator_uid });
  const credential = readFileSync(config.credential_file, 'utf8').trim();
  if (!/^[a-f0-9]{64}$/.test(credential)) throw new BridgeError('PERMISSION_DENIED', 'credential', 'Owner must provision a 32-byte random device credential.');
  return { ...config, credential };
}

export function sshArgs(config) {
  return ['-F', '/dev/null', '-T', '-p', String(config.port), '-i', config.identity_file,
    '-o', 'BatchMode=yes', '-o', 'IdentitiesOnly=yes', '-o', 'IdentityAgent=none',
    '-o', 'StrictHostKeyChecking=yes', '-o', `UserKnownHostsFile=${config.known_hosts}`,
    '-o', 'GlobalKnownHostsFile=/dev/null', '-o', 'ConnectTimeout=5',
    '-o', 'ServerAliveInterval=3', '-o', 'ServerAliveCountMax=1',
    '-o', 'ClearAllForwardings=yes', '-o', 'PermitLocalCommand=no',
    '-o', 'ControlMaster=no', '-o', 'ControlPath=none', '-o', 'ProxyCommand=none',
    `${config.user}@${config.host}`, 'bridge-v1'];
}

function isRecord(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function validTypedError(error) {
  if (!isRecord(error)) return false;
  const { code, stage, next_step } = error;
  return typeof code === 'string' && /^[A-Z][A-Z0-9_]{0,63}$/.test(code)
    && typeof stage === 'string' && /^[a-z][a-z0-9_]{0,63}$/.test(stage)
    && typeof next_step === 'string' && next_step.length >= 1 && next_step.length <= 256
    && !/[\x00-\x1f\x7f]/.test(next_step);
}

const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const fixture = 'dev.devicebridge.fixture';

function validObservation(data) {
  return isRecord(data) && uuid.test(data.observation_id ?? '') && data.app === fixture
    && data.locked === false && data.consistent === true && isRecord(data.screen)
    && Number.isFinite(data.screen.width) && data.screen.width > 0
    && Number.isFinite(data.screen.height) && data.screen.height > 0
    && typeof data.epoch === 'string' && data.epoch.length > 0
    && Number.isInteger(data.pid) && data.pid > 0
    && Number.isFinite(data.captured_at) && data.captured_at > 0
    && Array.isArray(data.elements) && data.elements.length <= 256
    && data.elements.every(isRecord)
    && (data.observation_mode === 'full' && data.ax_status === 'available'
      || data.observation_mode === 'state_only'
        && ['timeout', 'unavailable', 'empty', 'invalid_payload'].includes(data.ax_status)
        && data.elements.length === 0 && data.screenshot_status === 'skipped'
        && !Object.hasOwn(data, 'image'));
}

function verifiedActionMatchesObservation(data, request) {
  // Text must be absent in the immediately preceding preflight observation;
  // simply finding pre-existing text after an input proves no state change.
  // Require the upgraded helper's explicit baseline check for every action
  // with a text expectation, including actions it leaves unverified.
  if (typeof request.expected_text === 'string') {
    // A false baseline is never a legitimate acknowledgement: the helper
    // refuses that request before dispatch. Do not accept it as "executed".
    if (request.action?.kind === 'launch' || data.precondition_text_absent !== true) return false;
    if (data.status !== 'verified') return true;
    return data.evidence === 'New exact AX text postcondition matched.'
      && data.after.elements.some(element => element.text === request.expected_text);
  }
  if (data.status !== 'verified') return true;
  return request.action?.kind === 'launch' && data.evidence === 'Foreground fixture observed.';
}

// A generic {} acknowledgement cannot establish a session, observation or UI
// action. These minimal method-specific contracts match the restricted helper;
// they do not independently attest that the physical phone performed an action.
export function validHelperData(method, data, request = {}) {
  if (!isRecord(data)) return false;
  switch (method) {
    case 'capabilities':
      return data.contract_version === 1 && data.backend === 'ios-mcp-restricted'
        && Array.isArray(data.capabilities) && data.capabilities.length > 0
        && data.capabilities.length <= 32 && data.capabilities.every(cap => isRecord(cap)
          && typeof cap.name === 'string' && cap.name.length > 0
          && ['unverified', 'unsupported'].includes(cap.status));
    case 'status':
      return data.helper_online === true && ['reduced_capability', 'recovery_required'].includes(data.state);
    case 'session_open':
      return uuid.test(data.session_id ?? '') && Number.isSafeInteger(data.fence) && data.fence > 0
        && Number.isFinite(data.expires) && data.expires > 0 && data.app === fixture
        && Array.isArray(data.scopes) && data.scopes.includes('observe')
        && data.scopes.every(scope => scope === 'observe' || scope === 'control');
    case 'observe':
      return validObservation(data);
    case 'act':
      return ['verified', 'executed', 'dispatched'].includes(data.status)
        && validObservation(data.after)
        && (request.action?.kind === 'launch'
          ? data.before_observation_id === null
          : uuid.test(request.observation_id ?? '') && data.before_observation_id === request.observation_id)
        && typeof data.evidence === 'string' && data.evidence.length > 0 && data.evidence.length <= 512
        && verifiedActionMatchesObservation(data, request);
    case 'cancel':
      return data.state === 'stopped';
    case 'result': {
      const record = data.record;
      if (!isRecord(record)) return false;
      // The durable journal omits the `after` image/observation for privacy;
      // validate the recorded envelope without requiring a fresh action ack.
      if (record.status === 'OUTCOME_UNKNOWN')
        return !Object.hasOwn(record, 'data') && !Object.hasOwn(record, 'error')
          && (!Object.hasOwn(record, 'request_id') || record.request_id === request.lookup_id);
      if (typeof request.lookup_id === 'string' && record.request_id !== request.lookup_id)
        return false;
      if (record.status === 'ok') return isRecord(record.data) && !Object.hasOwn(record, 'error');
      if (record.status === 'error') return validTypedError(record.error) && !Object.hasOwn(record, 'data');
      return false;
    }
    default:
      return false;
  }
}

// Do not treat a partial or malformed helper reply as proof of success.
// The helper always returns one identity-bound envelope with either a data
// object or a bounded, typed error. A broken reply leaves actions uncertain.
export function validHelperReply(result, request, deviceId) {
  if (!isRecord(result) || result.device_id !== deviceId || result.request_id !== request.request_id)
    return false;
  if (result.status === 'ok') return validHelperData(request.method, result.data, request) && !Object.hasOwn(result, 'error');
  return result.status === 'error' && !Object.hasOwn(result, 'data') && validTypedError(result.error);
}

export class SSHTransport {
  constructor(config, { spawnProcess = spawn } = {}) {
    this.config = config;
    this.spawnProcess = spawnProcess;
  }

  async call(envelope, signal) {
    // An already cancelled request must not start a process or send any bytes.
    if (signal?.aborted) throw new BridgeError('CANCELLED', 'gateway', 'No request was sent.');
    const now = Date.now() / 1000;
    if (!Number.isFinite(envelope.deadline) || envelope.deadline <= now || envelope.deadline > now + 30)
      throw new BridgeError('DEADLINE_EXCEEDED', 'gateway', 'Use a fresh deadline within 30 seconds. No request was sent.');
    try {
      return await this.exchange(envelope, signal);
    } catch (error) {
      if (envelope.method !== 'act' || !envelope.session_id) throw error;
      // Never replay an uncertain mutation. Cancel its session over a separate
      // authenticated connection and await that bounded result before returning.
      // This does not recall an atomic event that has already been dispatched.
      const cancellation = {
        method: 'cancel', session_id: envelope.session_id,
        request_id: randomUUID(), deadline: Date.now() / 1000 + 6,
      };
      let stopped = false;
      try {
        const result = await this.exchange(cancellation);
        stopped = result.status === 'ok' && result.data?.state === 'stopped';
      } catch { /* The original action remains uncertain; there is no retry. */ }
      throw new BridgeError('OUTCOME_UNKNOWN', 'transport', stopped
        ? 'Session cancellation acknowledged. The action may already have executed; inspect its request ID and device state before any new action.'
        : 'Session cancellation could not be confirmed. Use independent owner stop or wait for lease expiry. Do not repeat the action; inspect its request ID after reconnecting.');
    }
  }

  async exchange(envelope, signal) {
    const config = this.config;
    const request = { ...envelope, version: 1, audience: 'device-bridge/helper/v1',
      principal: config.principal, device_id: config.device_id, credential: config.credential };
    return new Promise((resolveResult, reject) => {
      const chunks = []; let bytes = 0; let done = false; let child; let timer;
      const mutation = envelope.method === 'act';
      const uncertain = () => new BridgeError(mutation ? 'OUTCOME_UNKNOWN' : 'DEVICE_OFFLINE', 'transport', mutation
        ? 'Do not resend. Inspect state and query this request ID after reconnecting.'
        : 'Check SSH reachability, host-key pin, forced-command key, and helper runtime.');
      const finish = (error, value) => {
        if (done) return;
        done = true;
        clearTimeout(timer);
        signal?.removeEventListener('abort', abort);
        if (error) { child?.kill('SIGKILL'); reject(error); } else resolveResult(value);
      };
      const abort = () => finish(uncertain());
      if (signal?.aborted) return finish(new BridgeError('CANCELLED', 'gateway', 'No request was sent.'));
      try {
        child = this.spawnProcess('/usr/bin/ssh', sshArgs(config), { stdio: ['pipe', 'pipe', 'pipe'] });
      } catch { return finish(uncertain()); }
      timer = setTimeout(abort, Math.max(1, request.deadline * 1000 - Date.now()));
      child.on('error', () => finish(uncertain()));
      // A broken stdout/stderr pipe can emit an error without the child itself
      // emitting one. Treat either as an uncertain exchange, not an uncaught
      // EventEmitter error that terminates the entire gateway process.
      child.stdout.on('error', () => finish(uncertain()));
      child.stderr.on('error', () => finish(uncertain()));
      child.stderr.resume(); // Never forward remote banners, content, or credentials.
      child.stdout.on('data', chunk => {
        if (done) return;
        bytes += chunk.length;
        if (bytes > 21 * 1024 * 1024) finish(uncertain()); else chunks.push(chunk);
      });
      child.on('close', code => {
        if (done) return;
        if (code !== 0) return finish(uncertain());
        try {
          const result = JSON.parse(Buffer.concat(chunks).toString('utf8'));
          if (!validHelperReply(result, envelope, config.device_id)) throw Error();
          finish(null, result);
        } catch { finish(uncertain()); }
      });
      child.stdin.on('error', () => finish(uncertain()));
      signal?.addEventListener('abort', abort, { once: true });
      // Close the registration race without writing after cancellation.
      if (signal?.aborted) return abort();
      child.stdin.end(JSON.stringify(request) + '\n');
    });
  }
}
