import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time
import unittest
import uuid

spec = importlib.util.spec_from_file_location(
    'bridge_helper', Path(__file__).resolve().parents[1] / 'device/helper.py'
)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class StateOnlyUI:
    """Simulation of the executor's degraded observation mode; not device evidence."""

    def __init__(self):
        self.mutations = 0
        self.data = {
            'epoch': 'springboard-epoch-1',
            'app': 'com.apple.springboard',
            'pid': 42,
            'locked': False,
            'screen': {
                'width': 390,
                'height': 844,
                'scale': 3,
                'native_scale': 3,
                'orientation': 'portrait',
            },
            'elements': [],
            'consistent': True,
            'captured_at': time.time(),
            'atomic': False,
            'observation_mode': 'state_only',
            'ax_status': 'timeout',
            'screenshot_status': 'skipped',
        }

    def call(self, request, deadline):
        if request['op'] == 'observe':
            result = copy.deepcopy(self.data)
            result['captured_at'] = time.time()
            return result
        self.mutations += 1
        if request['action']['kind'] == 'launch':
            self.data['app'] = h.FIXTURE
            self.data['pid'] = 100
        return {'status': 'dispatched'}


class DegradedObservationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.token = 'd' * 64
        self.device = str(uuid.uuid4())
        policy = {
            'device_id': self.device,
            'operators': {
                'owner': {
                    'credential_sha256': hashlib.sha256(self.token.encode()).hexdigest(),
                    'revoked': False,
                    'expires': time.time() + 3600,
                    'grants': {
                        'fixture': {
                            'app': h.FIXTURE,
                            'expires': time.time() + 600,
                            'scopes': ['observe', 'control'],
                        }
                    },
                }
            },
        }
        policy_path = self.root / 'policy.json'
        policy_path.write_text(json.dumps(policy))
        policy_path.chmod(0o600)
        self.ui = StateOnlyUI()
        self.helper = h.Helper(self.root, self.ui, uid=os.getuid())
        self.session = self.helper.handle(self.request('session_open', grant_id='fixture'))['data']

    def tearDown(self):
        self.helper.close()
        self.tmp.cleanup()

    def request(self, method, **extra):
        return dict(
            version=1,
            method=method,
            audience='device-bridge/helper/v1',
            device_id=self.device,
            principal='owner',
            credential=self.token,
            request_id=str(uuid.uuid4()),
            deadline=time.time() + 20,
            **extra,
        )

    def scoped(self, method, **extra):
        return self.request(
            method,
            session_id=self.session['session_id'],
            fence=self.session['fence'],
            scope='control' if method == 'act' else 'observe',
            **extra,
        )

    def test_state_only_launch_can_verify_foreground_fixture(self):
        result = self.helper.handle(self.scoped('act', action={'kind': 'launch'}))
        self.assertEqual(result['status'], 'ok', result)
        self.assertEqual(result['data']['status'], 'verified')
        self.assertEqual(result['data']['after']['observation_mode'], 'state_only')
        self.assertEqual(result['data']['after']['ax_status'], 'timeout')
        self.assertEqual(result['data']['after']['elements'], [])
        self.assertEqual(self.ui.mutations, 1)

    def test_state_only_observation_cannot_authorize_blind_tap(self):
        self.ui.data['app'] = h.FIXTURE
        self.ui.data['pid'] = 100
        observation = self.helper.handle(self.scoped('observe'))['data']
        request = self.scoped(
            'act',
            observation_id=observation['observation_id'],
            action={'kind': 'tap_element', 'ref': observation['observation_id'] + ':0'},
        )
        result = self.helper.handle(request)
        self.assertEqual(result['status'], 'error', result)
        self.assertEqual(result['error']['code'], 'STALE_OBSERVATION', result)
        self.assertEqual(self.ui.mutations, 0)

    def test_state_only_cannot_authorize_blind_unicode_input(self):
        self.ui.data['app'] = h.FIXTURE
        self.ui.data['pid'] = 100
        observation = self.helper.handle(self.scoped('observe'))['data']
        for extra in ({}, {'expected_text': 'Typed'}):
            request = self.scoped('act', observation_id=observation['observation_id'],
                                  action={'kind': 'insert_text', 'text': 'Typed'}, **extra)
            result = self.helper.handle(request)
            self.assertEqual(result['status'], 'error', result)
            self.assertEqual(result['error']['code'], 'STALE_OBSERVATION', result)
        self.assertEqual(self.ui.mutations, 0)

    def test_degraded_observation_cannot_smuggle_accessibility_targets(self):
        self.ui.data['app'] = h.FIXTURE
        self.ui.data['pid'] = 100
        self.ui.data['elements'] = [{'text': 'Fake', 'clickable': True}]
        result = self.helper.handle(self.scoped('observe'))
        self.assertEqual(result['status'], 'error', result)
        self.assertEqual(result['error']['code'], 'RECOVERY_REQUIRED', result)
        self.assertEqual(self.ui.mutations, 0)

    def test_accessibility_loss_during_input_preflight_blocks_dispatch(self):
        self.ui.data.update(app=h.FIXTURE, pid=100, observation_mode='full', ax_status='available',
                            elements=[{'text': 'Target', 'rect': {'x': 20, 'y': 30, 'width': 12, 'height': 12}, 'clickable': True}])
        observation = self.helper.handle(self.scoped('observe'))['data']
        self.ui.data.update(observation_mode='state_only', ax_status='timeout',
                            elements=[], screenshot_status='skipped')
        request = self.scoped('act', observation_id=observation['observation_id'],
                              action={'kind': 'insert_text', 'text': 'Typed'}, expected_text='Typed')
        result = self.helper.handle(request)
        self.assertEqual(result['status'], 'error', result)
        self.assertEqual(result['error']['code'], 'STALE_OBSERVATION', result)
        self.assertEqual(self.ui.mutations, 0)

    def test_invalid_native_state_is_never_saved_as_a_usable_observation(self):
        self.ui.data.update(app=h.FIXTURE, pid=100)
        baseline = copy.deepcopy(self.ui.data)
        broken = [
            ('missing_epoch', lambda d: d.update(epoch='')),
            ('nonnumeric_pid', lambda d: d.update(pid='100')),
            ('boolean_pid', lambda d: d.update(pid=True)),
            ('zero_pid', lambda d: d.update(pid=0)),
            ('string_width', lambda d: d['screen'].update(width='390')),
            ('boolean_height', lambda d: d['screen'].update(height=True)),
            ('zero_width', lambda d: d['screen'].update(width=0)),
            ('nonfinite_height', lambda d: d['screen'].update(height=float('inf'))),
            ('missing_screen', lambda d: d.update(screen=None)),
            ('string_consistency', lambda d: d.update(consistent='true')),
            ('integer_consistency', lambda d: d.update(consistent=1)),
        ]
        for name, mutate in broken:
            with self.subTest(name=name):
                self.ui.data = copy.deepcopy(baseline)
                mutate(self.ui.data)
                result = self.helper.handle(self.scoped('observe'))
                self.assertEqual(result['status'], 'error', result)
                self.assertIn(result['error']['code'], {'RECOVERY_REQUIRED', 'STALE_OBSERVATION'})
                self.assertEqual(self.ui.mutations, 0)

    def test_invalid_capture_timestamp_rejected(self):
        self.ui.data.update(app=h.FIXTURE, pid=100)
        real_call = self.ui.call
        for timestamp in (float('nan'), -1, 'recent', True):
            with self.subTest(timestamp=timestamp):
                def corrupt_call(request, deadline):
                    return {**real_call(request, deadline), 'captured_at': timestamp}
                self.ui.call = corrupt_call
                result = self.helper.handle(self.scoped('observe'))
                self.assertEqual(result['status'], 'error', result)
                self.assertEqual(result['error']['code'], 'RECOVERY_REQUIRED', result)
                self.assertEqual(self.ui.mutations, 0)
        self.ui.call = real_call

    def test_corrupt_state_during_pre_action_refresh_cannot_send_input(self):
        self.ui.data.update(app=h.FIXTURE, pid=100, observation_mode='full', ax_status='available',
                            elements=[{'text': 'Target', 'rect': {'x': 20, 'y': 30, 'width': 12, 'height': 12}, 'clickable': True}])
        for kind in ('tap_element', 'insert_text'):
            with self.subTest(kind=kind):
                self.ui.data['screen']['width'] = 390
                observation = self.helper.handle(self.scoped('observe'))['data']
                self.ui.data['screen']['width'] = '390'
                action = ({'kind': 'tap_element', 'ref': observation['elements'][0]['ref']}
                          if kind == 'tap_element' else {'kind': 'insert_text', 'text': 'Hello'})
                result = self.helper.handle(self.scoped('act', observation_id=observation['observation_id'], action=action))
                self.assertEqual(result['status'], 'error', result)
                self.assertEqual(result['error']['code'], 'RECOVERY_REQUIRED', result)
                self.assertEqual(self.ui.mutations, 0)

    def test_native_source_declares_bounded_state_only_fallback(self):
        source = (Path(__file__).resolve().parents[1] / 'device/BridgeUI.m').read_text()
        self.assertIn('StateOnlyObservation', source)
        self.assertIn('result[@"elements"] = @[];', source)
        self.assertIn('result[@"observation_mode"] = @"state_only";', source)
        self.assertIn('return StateOnlyObservation(before, request, @"timeout");', source)
        self.assertIn('if (axError.length > 0) return StateOnlyObservation(before, request, @"unavailable");', source)
        self.assertLess(source.index('if (axError.length > 0) return StateOnlyObservation'),
                        source.index('captureScreenImage'))


if __name__ == '__main__':
    unittest.main()
