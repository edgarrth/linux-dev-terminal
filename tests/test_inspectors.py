"""Pruebas de contrato y seguridad de los inspectores, sin infraestructura ni credenciales."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'config/axiz'))
from lib import ai, cloud, database, kube, common


def obj(name, uid='', owners=(), labels=None, spec=None):
    return {
        'metadata': {
            'name': name,
            'uid': uid,
            'ownerReferences': [{'uid': x} for x in owners],
            'labels': labels or {},
        },
        'spec': spec or {},
    }


class InspectorTests(unittest.TestCase):
    def test_references_include_projected_init_and_env(self):
        result = kube.references(
            {
                'containers': [
                    {
                        'envFrom': [{'configMapRef': {'name': 'config'}}],
                        'env': [{'valueFrom': {'secretKeyRef': {'name': 'db'}}}],
                    }
                ],
                'initContainers': [{'envFrom': [{'secretRef': {'name': 'init-secret'}}]}],
                'volumes': [
                    {
                        'projected': {
                            'sources': [
                                {'configMap': {'name': 'projected'}},
                                {'secret': {'name': 'proj-secret'}},
                            ]
                        }
                    },
                    {'persistentVolumeClaim': {'claimName': 'pvc'}},
                ],
                'imagePullSecrets': [{'name': 'registry'}],
            }
        )
        self.assertEqual(result['configmaps'], {'config', 'projected'})
        self.assertEqual(result['secrets'], {'db', 'init-secret', 'proj-secret', 'registry'})
        self.assertEqual(result['persistentvolumeclaims'], {'pvc'})

    def test_owner_uid_and_service_relationships(self):
        d = obj('app', 'd', spec={'template': {'metadata': {'labels': {'app': 'p'}}, 'spec': {}}})
        rows = {
            'replicasets': [obj('ours', 'r', ('d',)), obj('wrong', 'r2', ('other',))],
            'pods': [
                obj('pod', 'p', ('r',), {'app': 'p'}),
                obj('wrong', 'p2', ('r2',), {'app': 'p'}),
            ],
            'services': [
                obj('svc', spec={'selector': {'app': 'p'}}),
                obj('none', spec={'selector': {}}),
            ],
            'endpointslices': [obj('eps', labels={'kubernetes.io/service-name': 'svc'})],
            'hpa': [
                obj('autoscale', spec={'scaleTargetRef': {'kind': 'Deployment', 'name': 'app'}})
            ],
            'pdb': [obj('budget', spec={'selector': {'matchLabels': {'app': 'p'}}})],
        }
        c = kube.Cluster('ctx', 'ns')
        with patch.object(c, 'items', side_effect=lambda kind: rows.get(kind, [])):
            r = c.related(d)
        self.assertEqual([kube.name(x) for x in r['pods']], ['pod'])
        self.assertEqual([kube.name(x) for x in r['services']], ['svc'])
        self.assertEqual([kube.name(x) for x in r['hpa']], ['autoscale'])

    def test_kube_never_get_secret(self):
        with patch.object(kube, 'jsonrun') as run:
            with self.assertRaises(ValueError):
                kube.Cluster('ctx', 'ns').get('secrets', 'secret')
            run.assert_not_called()
        result = kube.sanitize(
            {'data': {'key': 'secret'}, 'env': [{'name': 'PW', 'value': 'secret'}]}
        )
        self.assertNotIn('"secret"', json.dumps(result))

    def test_context_is_explicit_and_timeout_set(self):
        with patch.object(kube, 'jsonrun', return_value={'items': []}) as run:
            kube.Cluster('ctx', 'ns').get('deployments')
            args = run.call_args.args[0]
            self.assertEqual(args[:5], ['kubectl', '--context', 'ctx', '--namespace', 'ns'])
            self.assertIn('--request-timeout=15s', args)

    def test_aws_blocks_writes_and_masks_fields(self):
        a = cloud.AWS('read-only', 'us-east-1')
        with patch.object(cloud, 'jsonrun', return_value={}) as run:
            with self.assertRaises(ValueError):
                a.get('lambda', 'delete-function', '--function-name', 'f')
            run.assert_not_called()
            a.get('lambda', 'list-functions')
            self.assertIn('read-only', run.call_args.args[0])
        self.assertEqual(
            cloud.sanitize(
                {'Environment': {'Variables': {'SECRET': 'x'}}, 'Runtime': 'python3.13'}
            )['Environment'],
            '[oculto]',
        )

    def test_database_remote_tls_and_password_prompt(self):
        with self.assertRaises(ValueError):
            database.client(
                {
                    'engine': 'postgres',
                    'host': 'db.example',
                    'database': 'db',
                    'user': 'reader',
                    'tls': False,
                }
            )
        args, env = database.client(
            {
                'engine': 'postgres',
                'host': 'db.example',
                'database': 'db',
                'user': 'reader',
                'tls': True,
                'ca': '/cert.pem',
            }
        )
        self.assertEqual(args, ['psql', '-W'])
        self.assertEqual(env['PGSSLMODE'], 'verify-full')
        self.assertIn('read_only=on', env['PGOPTIONS'])
        args, _ = database.client(
            {'engine': 'redis', 'host': 'localhost', 'database': '0', 'tls': False, 'auth': True}
        )
        self.assertIn('--askpass', args)
        self.assertNotIn('-a', args)

    def test_ai_reject_insecure_remote_or_credentials_in_url(self):
        for value in (
            'http://remote.example:8000',
            'https://user:password@host',
            'file:///etc/passwd',
            'https://host?token=x',
        ):
            with self.assertRaises(ValueError):
                ai.endpoint_url(value)
        self.assertEqual(ai.endpoint_url('http://127.0.0.1:8000/'), 'http://127.0.0.1:8000')

    def test_ai_model_inventory_actual_api_shape(self):
        with patch.object(
            ai.Server,
            'get',
            side_effect=[
                {'models': [{'name': 'qwen', 'size': 10}, {'name': 'bge', 'size': 3}]},
                {'models': [{'name': 'qwen'}]},
            ],
        ):
            server = ai.Server('local', {'engine': 'ollama', 'url': 'http://localhost:11434'})
            self.assertEqual([d['state'] for _, d in server.models()], ['Loaded', 'On disk'])

    def test_vllm_metrics_use_deltas_not_fake_values(self):
        a = 'vllm:generation_tokens_total 100\nvllm:time_to_first_token_seconds_sum 2\nvllm:time_to_first_token_seconds_count 10\n'
        b = 'vllm:generation_tokens_total 200\nvllm:time_to_first_token_seconds_sum 3\nvllm:time_to_first_token_seconds_count 12\nvllm:num_requests_running 3\n'
        d = ai.metrics_summary(a, b, 2)
        self.assertEqual(d['generated_tokens_per_second_sample'], 50)
        self.assertEqual(d['time_to_first_token_seconds_mean_sample'], 0.5)
        self.assertEqual(d['num_requests_running'], 3)
        self.assertNotIn('kv_cache_usage_perc', d)
        self.assertNotIn('generated_tokens_per_second_sample', ai.metrics_summary(b, a, 2))

    def test_http_redirect_no_credential_forwarding(self):
        calls = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                calls.append(self.path)
                if self.path == '/redirect':
                    self.send_response(302)
                    self.send_header('Location', '/destination')
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'{"ok":true}')

        try:
            server = HTTPServer(('127.0.0.1', 0), Handler)
        except OSError:
            self.skipTest('Local socket unavailable')
        t = Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}'
            self.assertEqual(ai.request(base, '/ok'), {'ok': True})
            with self.assertRaises(RuntimeError):
                ai.request(base, '/redirect', 'not-a-real-token')
            self.assertEqual(calls, ['/ok', '/redirect'])
        finally:
            server.shutdown()
            server.server_close()
            t.join()

    def test_clean_control_sequences(self):
        self.assertNotIn('\x1b', common.clean('\x1b[31mhello'))


if __name__ == '__main__':
    unittest.main()
