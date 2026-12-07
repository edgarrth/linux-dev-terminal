from .common import ask, attempt, choose, confirm, launch, run, show


def docker():
    while True:
        choice = choose(
            'Containers · Docker context (actual)',
            [
                ('Lazydocker · administrar contenedores', 'lazy'),
                ('Docker context', 'context'),
                ('Containers (incluye detenidos)', 'containers'),
                ('Images', 'images'),
                ('Volumes', 'volumes'),
                ('Networks', 'networks'),
                ('Storage usage', 'storage'),
                ('Compose projects', 'compose'),
                ('Container metrics (snapshot)', 'stats'),
            ],
        )
        if choice is None:
            return
        if choice == 'lazy':
            if confirm('Abrir Lazydocker; puede modificar recursos del daemon activo'):
                attempt(launch, ['lazydocker'])
        else:
            commands = {
                'context': ['context', 'ls'],
                'containers': ['ps', '-a'],
                'images': ['image', 'ls'],
                'volumes': ['volume', 'ls'],
                'networks': ['network', 'ls'],
                'storage': ['system', 'df'],
                'compose': ['compose', 'ls'],
                'stats': ['stats', '--no-stream'],
            }
            attempt(lambda args: show(run(args)), ['docker', *commands[choice]])


def system():
    while True:
        choice = choose(
            'System · Fedora',
            [
                ('Services', 'services'),
                ('Journal (last 200)', 'logs'),
                ('Listening sockets', 'network'),
                ('Disk usage', 'disk'),
                ('Disk explorer · ncdu (read-only)', 'ncdu'),
                ('Logs · lnav (select file)', 'lnav'),
            ],
        )
        if choice is None:
            return
        if choice == 'ncdu':
            attempt(launch, ['ncdu', '-r', '.'])
        elif choice == 'lnav':
            path = ask('Log file')
            if path and not path.startswith('-'):
                attempt(launch, ['lnav', path])
        else:
            commands = {
                'services': ['systemctl', 'list-units', '--type=service', '--no-pager'],
                'logs': ['journalctl', '-n', '200', '--no-pager'],
                'network': ['ss', '-tulpn'],
                'disk': ['df', '-h'],
            }
            attempt(lambda args: show(run(args)), commands[choice])
