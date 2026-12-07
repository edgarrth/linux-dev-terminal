"""Investigación de APIs y eventos; toda acción de red la inicia el usuario."""

import os
from .common import ask, attempt, choose, confirm, launch, safe_arg, select_profile, show


def kafka():
    selection = select_profile('kafka')
    if not selection:
        return
    _, p = selection
    # Se usa el archivo nativo de kcat: las credenciales nunca pasan por argumentos ni archivos de AXiZ.
    conf = p.get('config_file', '')
    base = ['kcat', '-b', safe_arg(p['brokers'])] + (
        ['-F', os.path.expanduser(conf)] if conf else []
    )
    while True:
        action = choose(
            'Kafka',
            [('Topics and partitions', 'list'), ('Read up to 20 recent messages', 'consume')],
        )
        if not action:
            return
        if action == 'list':
            attempt(launch, base + ['-L'])
        else:
            topic = ask('Topic')
            partition = ask('Partition', '0')
            if (
                topic
                and partition.isdecimal()
                and confirm('Leer mensajes de ' + topic + '; el contenido puede ser sensible')
            ):
                attempt(
                    launch,
                    base
                    + ['-C', '-t', safe_arg(topic), '-p', partition, '-o', '-20', '-c', '20', '-e'],
                )


def grpc():
    target = ask('gRPC host:port')
    if not target:
        return
    base = ['grpcurl']
    if target.rsplit(':', 1)[0] in ('localhost', '127.0.0.1') and confirm(
        'Usar conexión local sin TLS'
    ):
        base.append('-plaintext')
    if not confirm('Consultar reflexión de ' + target):
        return
    launch(base + [safe_arg(target), 'list'])
    service = ask('Servicio a describir (Enter: volver)')
    if service:
        launch(base + [target, 'describe', safe_arg(service)])


def explorer():
    while True:
        action = choose(
            'Integrations',
            [
                ('HTTP / REST / GraphQL · Posting', 'posting'),
                ('Kafka · topics, partitions, consume', 'kafka'),
                ('gRPC · reflection', 'grpc'),
                ('Herramientas y ejemplos', 'help'),
            ],
        )
        if not action:
            return
        if action == 'posting':
            attempt(launch, ['posting'])
        elif action == 'kafka':
            attempt(kafka)
        elif action == 'grpc':
            attempt(grpc)
        else:
            show(
                'HTTP: http GET https://...\nWebSocket: websocat wss://...\nPruebas HTTP: hurl --test suite.hurl\nCarga (solo contra destinos autorizados): k6 run script.js\nKafka produce: kcat -P ... (acción manual, revisa tópico y entorno)\nUsa perfiles y archivos de credenciales propios; no copies tokens a Git.'
            )
