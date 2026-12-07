"""Connection selection; no credential persistence or passwords in argv."""

import os
import shutil
import getpass
import json
import re
from urllib.parse import quote
from .common import ask, attempt, choose, confirm, launch, run, safe_arg, select_profile, show


def client(profile):
    engine = profile.get('engine', '')
    host = safe_arg(profile.get('host', 'localhost'))
    if not re.fullmatch(r'[A-Za-z0-9_.:-]+', host):
        raise ValueError('Usa nombre DNS o dirección IP, sin URI ni credenciales.')
    user = safe_arg(profile.get('user', '')) if engine != 'redis' or profile.get('user') else ''
    db = safe_arg(profile.get('database', '0' if engine == 'redis' else ''))
    port = str(
        int(
            profile.get(
                'port',
                {'postgres': 5432, 'mysql': 3306, 'mongo': 27017, 'redis': 6379}.get(engine, 0),
            )
        )
    )
    if not 1 <= int(port) <= 65535:
        raise ValueError('Puerto inválido')
    tls = profile.get('tls', True)
    ca = profile.get('ca', '')
    env = dict(os.environ)
    if not tls and host not in ('127.0.0.1', 'localhost', '::1'):
        raise ValueError('Se requiere TLS para conexiones remotas.')
    if tls and engine in ('mysql', 'redis') and not ca:
        raise ValueError('Configura la ruta ca del certificado de confianza.')
    if engine == 'postgres':
        env.update(
            PGHOST=host,
            PGPORT=port,
            PGUSER=user,
            PGDATABASE=db,
            PGSSLMODE='verify-full' if tls else 'disable',
            PGOPTIONS='-c default_transaction_read_only=on',
        )
        if ca:
            env['PGSSLROOTCERT'] = ca
        return ['psql', '-W'], env
    if engine == 'mysql':
        if shutil.which('mariadb') and (
            not shutil.which('mysql')
            or 'mariadb' in run(['mysql', '--version'], allow_failure=True).lower()
        ):
            return [
                'mariadb',
                '--host',
                host,
                '--port',
                port,
                '--user',
                user,
                '--password',
                '--database',
                db,
            ] + (
                ['--ssl', '--ssl-verify-server-cert', '--ssl-ca=' + ca] if tls else ['--skip-ssl']
            ), env
        return [
            'mysql',
            '--host',
            host,
            '--port',
            port,
            '--user',
            user,
            '--password',
            '--database',
            db,
        ] + (
            ['--ssl-mode=VERIFY_IDENTITY', '--ssl-ca=' + ca] if tls else ['--ssl-mode=DISABLED']
        ), env
    if engine == 'mongo':
        return [
            'mongosh',
            f'mongodb://{chr(91) + host + chr(93) if chr(58) in host else host}:{port}/{quote(db, safe="")}',
            '--username',
            user,
            '--authenticationDatabase',
            safe_arg(profile.get('auth_db', 'admin')),
        ] + (['--tls'] + (['--tlsCAFile', ca] if ca else []) if tls else []) + ['--password'], env
    if engine == 'redis':
        return [
            'redis-cli'
            if shutil.which('redis-cli') or not shutil.which('valkey-cli')
            else 'valkey-cli',
            '-h',
            host,
            '-p',
            port,
            '-n',
            db,
        ] + (['--user', user] if user else []) + (['--tls', '--cacert', ca] if tls else []) + (
            ['--askpass'] if profile.get('auth', True) else []
        ), env
    raise ValueError('Motor no reconocido (postgres, mysql, mongo, redis).')


def redis_inspector(profile):
    args, env = client(profile)
    if '--askpass' in args:
        args.remove('--askpass')
        env['REDISCLI_AUTH'] = getpass.getpass('Redis password: ')

    def query(*commands):
        return run(args + ['--json', *commands], env=env, timeout=15)

    cursor = '0'
    while True:
        action = choose(
            'Redis · read-only investigation',
            [
                ('SCAN: page of keys', 'scan'),
                ('INFO memory', 'memory'),
                ('INFO stats', 'stats'),
                ('LATENCY LATEST', 'latency'),
                ('DBSIZE', 'size'),
                ('Native CLI', 'native'),
            ],
        )
        if action is None:
            return
        if action == 'native':
            # Cliente nativo con su propia solicitud de contraseña, sin reutilizar la credencial en memoria.
            a, e = client(profile)
            launch(a, e)
            continue
        if action == 'scan':
            page = json.loads(query('SCAN', cursor, 'COUNT', '100'))
            cursor, keys = str(page[0]), page[1]
            key = choose('Keys · next cursor ' + cursor, [(k, k) for k in keys])
            if key is not None:
                if key.startswith('-'):
                    print('Usa el cliente nativo para esta clave.')
                    continue
                show(
                    {
                        'key': key,
                        'type': json.loads(query('TYPE', key)),
                        'ttl_seconds': json.loads(query('TTL', key)),
                        'bytes': json.loads(query('MEMORY', 'USAGE', key)),
                    }
                )
        elif action == 'memory':
            show(query('INFO', 'memory'))
        elif action == 'stats':
            show(query('INFO', 'stats'))
        elif action == 'latency':
            show(query('LATENCY', 'LATEST'))
        elif action == 'size':
            show(query('DBSIZE'))


def explorer():
    while True:
        op = choose(
            'Databases',
            [
                ('Conexión configurada (cliente nativo)', 'connect'),
                ('Harlequin · SQL IDE (perfiles propios)', 'sql'),
                ('Vi Mongo · explorador (perfiles propios)', 'mongo'),
                ('Redis: ayuda de investigación', 'redis'),
            ],
        )
        if op is None:
            return
        if op == 'sql':
            attempt(launch, ['harlequin'])
        elif op == 'mongo':
            attempt(launch, ['vi-mongo'])
        elif op == 'redis':
            show(
                'Redis · usar rol ACL de lectura\nSCAN 0 COUNT 100\nTYPE clave\nTTL clave\nMEMORY USAGE clave\nINFO memory\nINFO stats\nLATENCY LATEST\nEvita KEYS *, MONITOR y volcados masivos en producción.'
            )
        else:
            selection = select_profile('database')
            if not selection:
                continue
            _, p = selection
            if confirm('Conectar usando un usuario con permisos de solo lectura'):
                try:
                    if p.get('engine') == 'redis':
                        redis_inspector(p)
                    elif (
                        p.get('engine') == 'postgres'
                        and shutil.which('harlequin')
                        and choose('PostgreSQL', [('Harlequin SQL IDE', True), ('psql', False)])
                    ):
                        args, env = client(p)
                        env['PGPASSWORD'] = getpass.getpass('PostgreSQL password: ')
                        launch(
                            [
                                'harlequin',
                                '--profile',
                                'None',
                                '-a',
                                'postgres',
                                '-h',
                                env['PGHOST'],
                                '-p',
                                env['PGPORT'],
                                '-U',
                                env['PGUSER'],
                                '-d',
                                env['PGDATABASE'],
                                '--sslmode',
                                env['PGSSLMODE'],
                            ],
                            env,
                        )
                    elif (
                        p.get('engine') == 'mysql'
                        and p.get('harlequin_profile')
                        and shutil.which('harlequin')
                    ):
                        selected = choose(
                            'MySQL', [('Harlequin · native profile', 'ide'), ('MySQL CLI', 'cli')]
                        )
                        if selected == 'ide':
                            launch(['harlequin', '-P', safe_arg(p['harlequin_profile'])])
                        elif selected == 'cli':
                            args, env = client(p)
                            launch(args, env)
                    else:
                        args, env = client(p)
                        launch(args, env)
                except (ValueError, RuntimeError, OSError) as err:
                    print(err)
                    ask('Enter para continuar')
