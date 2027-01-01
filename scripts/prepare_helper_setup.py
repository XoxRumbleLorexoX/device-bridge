#!/usr/bin/env python3
"""Prepare and independently review an owner setup file, without running it."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
FILES = {'helper.py': 'device/helper.py', 'owner.py': 'device/owner.py', 'LICENSE': 'LICENSE'}
MAX_SOURCE_BYTES = 256 * 1024
MAX_CANDIDATE_BYTES = 1024 * 1024

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def render():
    """Reconstruct the only setup source accepted by the offline reviewer."""
    payload = {}
    for name, relative in FILES.items():
        data = (ROOT / relative).read_bytes()
        if len(data) > MAX_SOURCE_BYTES:
            raise ValueError(f'Embedded source exceeds the helper payload limit: {relative}')
        payload[name] = {'sha256': sha256(data), 'base64': base64.b64encode(data).decode()}
    template = (ROOT / 'scripts/owner_helper_setup.py').read_text()
    if template.count('PAYLOAD = {}') != 1:
        raise ValueError('Template payload marker must occur exactly once.')
    source = template.replace('PAYLOAD = {}', 'PAYLOAD = ' + repr(payload))
    compile(source, 'owner-helper-setup.py', 'exec')
    output_bytes = source.encode('utf-8')
    if len(output_bytes) > MAX_CANDIDATE_BYTES:
        raise ValueError('Generated owner setup exceeds the candidate size limit.')
    return output_bytes, {name: item['sha256'] for name, item in payload.items()}, sha256(template.encode('utf-8'))


def prepare(output):
    source, _, _ = render()
    with output.open('x') as stream:
        stream.write(source.decode('utf-8'))
    print('Prepared owner setup, not executed:', output)
    print('SHA256:', sha256(source))


def read_candidate(path):
    """Read a bounded regular file without following a final-component symlink."""
    descriptor = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_CANDIDATE_BYTES:
            raise ValueError('Setup candidate must be a regular file within the size limit.')
        with os.fdopen(descriptor, 'rb') as stream:
            descriptor = -1  # The stream now owns the descriptor.
            data = stream.read(MAX_CANDIDATE_BYTES + 1)
    finally:
        if descriptor != -1:
            os.close(descriptor)
    if len(data) != info.st_size or len(data) > MAX_CANDIDATE_BYTES:
        raise ValueError('Setup candidate size changed during review or exceeds limit.')
    return data


def review(candidate):
    """Require byte-for-byte match with current source; never import or execute candidate."""
    expected, embedded_hashes, template_hash = render()
    actual = read_candidate(candidate)
    if actual != expected:
        raise ValueError('Setup candidate does not match current helper, owner, LICENSE and template source. Regenerate; do not deploy the stale candidate.')
    return {
        'state': 'verified_against_current_host_source_not_installed',
        'candidate_name': candidate.name,
        'candidate_sha256': sha256(actual),
        'template_sha256': template_hash,
        'embedded_source_sha256': embedded_hashes,
        'device_installed': False,
        'device_tested': False,
    }

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--output', type=Path, help='Prepare a new host-only candidate (refuses overwrite)')
    action.add_argument('--review', type=Path, help='Verify an existing candidate matches the current source')
    parser.add_argument('--report', type=Path, help='With --review, write the offline verdict to a new JSON file')
    args = parser.parse_args()
    if args.report and not args.review:
        parser.error('--report requires --review')
    try:
        if args.output:
            prepare(args.output)
        else:
            result = review(args.review)
            if args.report:
                with args.report.open('x') as stream:
                    json.dump(result, stream, indent=2, sort_keys=True)
                    stream.write('\n')
            print(json.dumps(result, indent=2, sort_keys=True))
    except (OSError, ValueError, SyntaxError, UnicodeError) as error:
        print(f'Host-only helper setup preparation/review failed: {error}', file=sys.stderr)
        raise SystemExit(1) from error
