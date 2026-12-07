"""Model explorer for vLLM, Ollama and Hugging Face; no automatic inference."""

import json
import os
from pathlib import Path
import re
import time
import urllib.request
import urllib.parse
import urllib.error
from .common import ask, attempt, choose, confirm, launch, profiles, show, scope


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def endpoint_url(value):
    p = urllib.parse.urlsplit(value)
    if p.username or p.password or p.query or p.fragment or not p.hostname:
        raise ValueError('URL inválida: no incluyas credenciales, query o fragmento.')
    if p.scheme != 'https' and not (
        p.scheme == 'http' and p.hostname in ('localhost', '127.0.0.1', '::1')
    ):
        raise ValueError('HTTPS obligatorio fuera de loopback; usa un túnel local si corresponde.')
    return value.rstrip('/')


def request(base, path, token='', payload=None, raw=False, timeout=15):
    base = endpoint_url(base)
    headers = {'Accept': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(base + path, data=data, headers=headers)
    # Sin redirecciones para no reenviar tokens; la validación TLS por defecto se mantiene.
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=timeout) as response:
            body = response.read(8 * 1024 * 1024 + 1)
            if len(body) > 8 * 1024 * 1024:
                raise RuntimeError('Respuesta superior a 8 MiB; reduce la consulta.')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}; revisa el endpoint, autenticación y versión.') from None
    except urllib.error.URLError:
        raise RuntimeError('No se pudo acceder al endpoint; revisa TLS y conectividad.') from None
    return body.decode('utf-8', 'replace') if raw else json.loads(body)


def metrics_summary(before, after, elapsed):
    def parse(text):
        values = {}
        for line in text.splitlines():
            if not line.startswith('vllm:'):
                continue
            m = re.match(r'(vllm:[\w:]+)(?:\{.*\})?\s+([-+\d.eE]+)(?:\s+\d+)?$', line)
            if m:
                k, v = m.groups()
                try:
                    values[k] = values.get(k, 0) + float(v)
                except ValueError:
                    continue
        return values

    a, b = parse(before), parse(after)
    result = {}
    for k in ('num_requests_running', 'num_requests_waiting'):
        if 'vllm:' + k in b:
            result[k] = b['vllm:' + k]
    # La KV cache puede venir por motor: se muestran las series etiquetadas, no una suma.
    result['kv_cache_gauges'] = [
        line for line in after.splitlines() if line.startswith('vllm:kv_cache_usage_perc')
    ]

    def delta(*keys):
        for k in keys:
            k = 'vllm:' + k
            if k in a and k in b and b[k] >= a[k]:
                return b[k] - a[k]
        return None

    tokens = delta('generation_tokens_total', 'generation_tokens')
    if tokens is not None and elapsed > 0:
        result['generated_tokens_per_second_sample'] = tokens / elapsed
    for metric in (
        'time_to_first_token_seconds',
        'inter_token_latency_seconds',
        'request_time_per_output_token_seconds',
        'e2e_request_latency_seconds',
    ):
        total, count = delta(metric + '_sum'), delta(metric + '_count')
        if total is not None and count:
            result[metric + '_mean_sample'] = total / count
    hits, queries = (
        delta('prefix_cache_hits_total', 'prefix_cache_hits'),
        delta('prefix_cache_queries_total', 'prefix_cache_queries'),
    )
    if hits is not None and queries:
        result['prefix_cache_hit_ratio_sample'] = hits / queries
    return result


class Server:
    def __init__(self, name, conf):
        self.name = name
        self.engine = conf.get('engine')
        self.base = endpoint_url(conf['url'])
        self.env = conf.get('environment', 'UNKNOWN')
        if self.engine not in ('vllm', 'ollama', 'openai'):
            raise ValueError('Engine inválido')
        token_env = conf.get('token_env', '')
        self.token = os.getenv(token_env, '') if token_env else ''
        if token_env and not self.token:
            raise ValueError(f'Variable requerida no definida: {token_env}')

    def get(self, path, raw=False):
        return request(self.base, path, self.token, raw=raw)

    def post(self, path, payload):
        return request(self.base, path, self.token, payload, timeout=180)

    def models(self):
        if self.engine == 'ollama':
            all_models = self.get('/api/tags').get('models', [])
            loaded = {x.get('name', x.get('model')) for x in self.get('/api/ps').get('models', [])}
            return [
                (
                    x.get('name', x.get('model')),
                    {
                        **x,
                        'state': 'Loaded' if x.get('name', x.get('model')) in loaded else 'On disk',
                    },
                )
                for x in all_models
            ]
        return [(x['id'], x) for x in self.get('/v1/models').get('data', [])]

    def choose_model(self):
        return choose(
            self.name + ' · Models',
            [(f'{n} · {d.get("state", "exposed")}', n) for n, d in self.models()],
        )

    def inspect(self, model):
        if self.engine == 'ollama':
            show(self.post('/api/show', {'model': model}))
        else:
            show(next((d for n, d in self.models() if n == model), {}))

    def chat(self, model, prompt, max_tokens, temperature):
        start = time.monotonic()
        if self.engine == 'ollama':
            d = self.post(
                '/api/chat',
                {
                    'model': model,
                    'messages': [{'role': 'user', 'content': prompt}],
                    'stream': False,
                    'options': {'num_predict': max_tokens, 'temperature': temperature},
                },
            )
            elapsed = time.monotonic() - start
            count = d.get('eval_count')
            duration = d.get('eval_duration')
            rate = count / (duration / 1e9) if count is not None and duration else None
            return {
                'provider': self.name,
                'model': model,
                'response': d.get('message', {}).get('content', ''),
                'elapsed_seconds': elapsed,
                'output_tokens': count,
                'generation_tokens_per_second': rate,
            }
        d = self.post(
            '/v1/chat/completions',
            {
                'model': model,
                'messages': [{'role': 'user', 'content': prompt}],
                'stream': False,
                'max_tokens': max_tokens,
                'temperature': temperature,
            },
        )
        elapsed = time.monotonic() - start
        count = d.get('usage', {}).get('completion_tokens')
        return {
            'provider': self.name,
            'model': model,
            'response': d['choices'][0]['message'].get('content'),
            'elapsed_seconds': elapsed,
            'output_tokens': count,
            'output_tokens_per_wall_second': count / elapsed
            if count is not None and elapsed
            else None,
        }

    def metrics(self):
        if self.engine == 'ollama':
            show(self.get('/api/ps'))
            return
        if self.engine != 'vllm':
            print('No hay contrato de métricas común para este proveedor.')
            return
        a = self.get('/metrics', raw=True)
        start = time.monotonic()
        time.sleep(2)
        b = self.get('/metrics', raw=True)
        show(metrics_summary(a, b, time.monotonic() - start))
        if confirm('Mostrar series Prometheus completas (pueden incluir nombres de modelos)'):
            show(b)

    def menu(self):
        scope(self.name, self.env)
        while True:
            action = choose(
                self.name + ' · ' + self.base + ' · ' + self.env,
                [
                    ('Inventario e inspección de modelos', 'models'),
                    ('Estado / versión', 'health'),
                    ('Serving metrics', 'metrics'),
                    ('Playground · chat', 'chat'),
                    ('Embeddings', 'embed'),
                ],
            )
            if action is None:
                return

            def act(action):
                if action == 'metrics':
                    self.metrics()
                elif action == 'health':
                    if self.engine == 'vllm':
                        show(
                            {
                                'health': self.get('/health', raw=True) or 'HTTP OK',
                                'version': self.get('/version'),
                            }
                        )
                    elif self.engine == 'ollama':
                        show(self.get('/api/version'))
                    else:
                        show({'models': len(self.models())})
                else:
                    model = self.choose_model()
                    if not model:
                        return
                    if action == 'models':
                        self.inspect(model)
                    elif action == 'chat':
                        playground([(self, model)])
                    elif action == 'embed':
                        text = ask('Texto de prueba (no introduzcas datos sensibles)')
                        if text and confirm('Enviar texto a ' + self.base):
                            d = self.post(
                                '/api/embed' if self.engine == 'ollama' else '/v1/embeddings',
                                {'model': model, 'input': text},
                            )
                            vectors = (
                                d.get('embeddings')
                                if self.engine == 'ollama'
                                else [r['embedding'] for r in d.get('data', [])]
                            )
                            show({'vectors': len(vectors), 'dimensions': [len(v) for v in vectors]})

            attempt(act, action)


def servers():
    entries = profiles('model') or {
        'ollama-local': {
            'engine': 'ollama',
            'url': 'http://127.0.0.1:11434',
            'environment': 'LOCAL',
        },
        'vllm-local': {'engine': 'vllm', 'url': 'http://127.0.0.1:8000', 'environment': 'LOCAL'},
    }
    return entries


def select_server():
    data = servers()
    selected = choose(
        'Model providers',
        [
            (f'{k} · {v.get("engine")} · {v.get("environment", "UNKNOWN")}', k)
            for k, v in data.items()
        ],
    )
    return Server(selected, data[selected]) if selected else None


def playground(targets):
    prompt = ask('Prompt de prueba (no uses datos sensibles)')
    if not prompt:
        return
    max_tokens = int(ask('Max output tokens', '256'))
    temp = float(ask('Temperature', '0.2'))
    if not 1 <= max_tokens <= 4096 or not 0 <= temp <= 2:
        raise ValueError('Parámetros fuera de rango.')
    if not confirm(
        'Enviar el mismo prompt a '
        + ', '.join(s.base + ' / ' + m for s, m in targets)
        + '; puede generar cargos'
    ):
        return
    for s, m in targets:
        try:
            show(s.chat(m, prompt, max_tokens, temp))
        except RuntimeError as err:
            print(s.name, err)


def compare():
    targets = []
    for _ in range(2):
        s = select_server()
        if not s:
            return
        m = s.choose_model()
        if not m:
            return
        targets.append((s, m))
    playground(targets)


def hf():
    while True:
        action = choose(
            'Hugging Face',
            [
                ('Model Hub', 'models'),
                ('Dataset Hub', 'datasets'),
                ('Local cache', 'cache'),
                ('Inference Endpoints (autenticación HF CLI)', 'endpoints'),
            ],
        )
        if action is None:
            return

        def act(action):
            if action == 'cache':
                launch(['hf', 'cache', 'ls', '--revisions'])
                return
            if action == 'endpoints':
                launch(['hf', 'endpoints', 'ls'])
                return
            search = ask('Buscar ' + action)
            if not search:
                return
            token = os.getenv('HF_TOKEN', '')
            if not confirm('Consultar huggingface.co; se usa HF_TOKEN si está definido'):
                return
            url = 'https://huggingface.co'
            rows = request(
                url,
                '/api/'
                + action
                + '?'
                + urllib.parse.urlencode({'search': search, 'limit': 50, 'full': 'true'}),
                token,
            )
            row = choose(
                action,
                [
                    (r.get('id', r.get('modelId', '?')) + ' · ' + str(r.get('pipeline_tag', '')), r)
                    for r in rows
                ],
            )
            if row is not None:
                id = row.get('id', row.get('modelId'))
                if id:
                    show(
                        request(
                            url, '/api/' + action + '/' + urllib.parse.quote(id, safe='/'), token
                        )
                    )

        attempt(act, action)


def artifacts():
    # Reporte local elegido explícitamente; no se infieren ni sintetizan métricas o trazas.
    path = Path(ask('Ruta a reporte JSON / JSONL / CSV / texto')).expanduser()
    if not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError('Archivo no válido o mayor de 8 MiB.')
    show(path.read_text(errors='replace'))


def gpu():
    action = choose('GPU local', [('nvtop', 'nvtop'), ('NVIDIA snapshot', 'nvidia-smi')])
    if action:
        launch([action])


def explorer():
    while True:
        op = choose(
            'AI Engineering · Model Explorer',
            [
                ('vLLM / Ollama / compatible OpenAI', 'server'),
                ('Hugging Face Hub / cache / endpoints', 'hf'),
                ('Comparar dos modelos', 'compare'),
                ('GPU local', 'gpu'),
                ('Resultados de evaluación o trazas locales', 'artifacts'),
            ],
        )
        if op is None:
            return
        if op == 'server':
            s = attempt(select_server)
            if s:
                attempt(s.menu)
        else:
            attempt({'hf': hf, 'compare': compare, 'gpu': gpu, 'artifacts': artifacts}[op])


def serving():
    server = select_server()
    if server:
        print(server.name, server.base, server.env)
        server.metrics()


def jobs(kind):
    # Comandos opcionales del proyecto, definidos por el usuario fuera de Git. Sin eval ni
    # interpolación de shell; nunca se ejecuta una tarea ni se descargan modelos automáticamente.
    conf = profiles('jobs').get(kind, {})
    while True:
        entries = [(name, ('job', name)) for name in conf]
        if kind in ('agents', 'evals', 'training'):
            entries.append(('Abrir reporte/traza local', ('report', None)))
        if kind == 'training':
            entries.append(('Abrir consola MLflow/TensorBoard (manual)', ('help', None)))
        action = choose(kind, entries)
        if action is None:
            return
        if action[0] == 'report':
            attempt(artifacts)
            continue
        if action[0] == 'help':
            show(
                'MLflow: mlflow ui --host 127.0.0.1\nTensorBoard: tensorboard --logdir RUTA --host 127.0.0.1\nEjecuta desde la ventana terminal y abre la URL local mostrada.'
            )
            continue
        spec = conf[action[1]]
        argv = spec.get('argv')
        if (
            not isinstance(argv, list)
            or not argv
            or not all(isinstance(x, str) and x for x in argv)
        ):
            print('Configura argv como lista de argumentos en connections.toml.')
            continue
        print('Ejecutable:', argv[0], '| proyecto actual:', Path.cwd())
        if confirm(
            'Ejecutar tarea configurada '
            + action[1]
            + '; puede consumir recursos o llamar proveedores externos'
        ):
            attempt(launch, argv)
