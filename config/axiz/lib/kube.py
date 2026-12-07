"""Investigación de Deployments en solo lectura, por UID de propietario y referencias explícitas."""

from .common import ask, attempt, choose, confirm, jsonrun, launch, run, safe_arg, show, scope
import subprocess


def meta(obj):
    return obj.get('metadata', {})


def name(obj):
    return meta(obj).get('name', '')


def owned(obj, uid):
    return bool(uid) and any(r.get('uid') == uid for r in meta(obj).get('ownerReferences', []))


def references(spec):
    refs = {
        'configmaps': set(),
        'secrets': set(),
        'persistentvolumeclaims': set(),
        'serviceaccounts': {spec.get('serviceAccountName') or 'default'},
    }

    def add(kind, value):
        if value:
            refs[kind].add(value)

    for c in (
        spec.get('containers', [])
        + spec.get('initContainers', [])
        + spec.get('ephemeralContainers', [])
    ):
        for env in c.get('env', []):
            vf = env.get('valueFrom', {})
            add('configmaps', vf.get('configMapKeyRef', {}).get('name'))
            add('secrets', vf.get('secretKeyRef', {}).get('name'))
        for source in c.get('envFrom', []):
            add('configmaps', source.get('configMapRef', {}).get('name'))
            add('secrets', source.get('secretRef', {}).get('name'))
    for vol in spec.get('volumes', []):
        add('configmaps', vol.get('configMap', {}).get('name'))
        add('secrets', vol.get('secret', {}).get('secretName'))
        add('persistentvolumeclaims', vol.get('persistentVolumeClaim', {}).get('claimName'))
        add('secrets', vol.get('csi', {}).get('nodePublishSecretRef', {}).get('name'))
        for source in vol.get('projected', {}).get('sources', []):
            add('configmaps', source.get('configMap', {}).get('name'))
            add('secrets', source.get('secret', {}).get('name'))
    for entry in spec.get('imagePullSecrets', []):
        add('secrets', entry.get('name'))
    return refs


def selector_matches(selector, labels):
    return bool(selector) and all(labels.get(k) == v for k, v in selector.items())


def label_selector_matches(selector, labels, empty=False):
    if not selector:
        return empty
    if not all(labels.get(k) == v for k, v in selector.get('matchLabels', {}).items()):
        return False
    for rule in selector.get('matchExpressions', []):
        k, op, values = rule['key'], rule['operator'], rule.get('values', [])
        if op == 'In' and labels.get(k) not in values:
            return False
        if op == 'NotIn' and labels.get(k) in values:
            return False
        if op == 'Exists' and k not in labels:
            return False
        if op == 'DoesNotExist' and k in labels:
            return False
        if op not in ('In', 'NotIn', 'Exists', 'DoesNotExist'):
            return False
    return True


def sanitize(obj):
    # Nunca se muestran Secrets; por defecto se ocultan valores literales de env y datos de ConfigMaps.
    if isinstance(obj, list):
        return [sanitize(x) for x in obj]
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            if k in (
                'data',
                'binaryData',
                'stringData',
                'annotations',
                'managedFields',
                'value',
            ) or k.lower() in ('token', 'password', 'clientsecret'):
                result[k] = '[oculto]'
            else:
                result[k] = sanitize(v)
        return result
    return obj


class Cluster:
    def __init__(self, context, namespace):
        self.context, self.namespace = safe_arg(context), safe_arg(namespace)
        self.base = [
            'kubectl',
            '--context',
            self.context,
            '--namespace',
            self.namespace,
            '--request-timeout=15s',
        ]
        self.errors = []

    def get(self, kind, resource=None, cluster=False, optional=False):
        if kind == 'secrets':
            raise ValueError('AXiZ no lee objetos Secret; solo referencias.')
        args = (
            self.base + ['get', kind] + ([safe_arg(resource)] if resource else []) + ['-o', 'json']
        )
        try:
            return jsonrun(args)
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
            if not optional:
                raise
            self.errors.append(f'{kind}: no disponible (RBAC, API o conectividad)')
            return {} if resource else {'items': []}

    def items(self, kind):
        return self.get(kind, optional=True).get('items', [])

    def related(self, deployment):
        self.errors = []
        template = deployment.get('spec', {}).get('template', {})
        labels = meta(template).get('labels', {})
        rs = [r for r in self.items('replicasets') if owned(r, meta(deployment).get('uid'))]
        uids = {meta(r).get('uid') for r in rs if meta(r).get('uid')}
        pods = [p for p in self.items('pods') if any(owned(p, u) for u in uids)]
        refs = references(template.get('spec', {}))
        for p in pods:
            for k, v in references(p.get('spec', {})).items():
                refs[k].update(v)
        all_services = self.items('services')
        services = [
            s
            for s in all_services
            if selector_matches(s.get('spec', {}).get('selector'), labels)
            or any(
                selector_matches(s.get('spec', {}).get('selector'), meta(p).get('labels', {}))
                for p in pods
            )
        ]
        svc_names = {name(s) for s in services}
        endpoints = [
            e
            for e in self.items('endpointslices')
            if meta(e).get('labels', {}).get('kubernetes.io/service-name') in svc_names
            or any(
                x.get('targetRef', {}).get('uid')
                in {meta(p).get('uid') for p in pods if meta(p).get('uid')}
                for x in e.get('endpoints', [])
            )
        ]
        svc_names.update(
            e.get('metadata', {}).get('labels', {}).get('kubernetes.io/service-name')
            for e in endpoints
        )
        services = [s for s in all_services if name(s) in svc_names]

        def ingress_services(i):
            spec = i.get('spec', {})
            backends = [spec.get('defaultBackend', {})]
            backends += [
                p.get('backend', {})
                for r in spec.get('rules', [])
                for p in r.get('http', {}).get('paths', [])
            ]
            return {b.get('service', {}).get('name') for b in backends}

        ingress = [i for i in self.items('ingresses') if ingress_services(i) & svc_names]
        hpa = [
            h
            for h in self.items('hpa')
            if h.get('spec', {}).get('scaleTargetRef', {}).get('kind') == 'Deployment'
            and h['spec']['scaleTargetRef'].get('name') == name(deployment)
        ]
        policies = [
            p
            for p in self.items('networkpolicies')
            if label_selector_matches(p.get('spec', {}).get('podSelector'), labels, empty=True)
        ]
        pdb = [
            p
            for p in self.items('pdb')
            if label_selector_matches(
                p.get('spec', {}).get('selector'), labels, empty=p.get('apiVersion') == 'policy/v1'
            )
        ]
        pvcs = [self.get('pvc', c, optional=True) for c in sorted(refs['persistentvolumeclaims'])]
        pvs = {p.get('spec', {}).get('volumeName') for p in pvcs} - {None, ''}
        nodes = {p.get('spec', {}).get('nodeName') for p in pods} - {None, ''}
        bindings = [
            b
            for b in self.items('rolebindings')
            if any(
                s.get('kind') == 'ServiceAccount'
                and s.get('name') in refs['serviceaccounts']
                and s.get('namespace', self.namespace) == self.namespace
                for s in b.get('subjects', [])
            )
        ]
        events = [
            e
            for e in self.items('events')
            if e.get('involvedObject', {}).get('uid')
            in ({meta(deployment).get('uid')} | uids | {meta(p).get('uid') for p in pods})
            and e.get('involvedObject', {}).get('uid')
        ]
        routes = [
            r
            for r in self.items('httproutes')
            if any(
                b.get('kind', 'Service') == 'Service'
                and b.get('namespace', self.namespace) == self.namespace
                and b.get('name') in svc_names
                for rule in r.get('spec', {}).get('rules', [])
                for b in rule.get('backendRefs', [])
            )
        ]
        return {
            'replicasets': rs,
            'pods': pods,
            'services': services,
            'endpointslices': endpoints,
            'ingresses': ingress,
            'httproutes': routes,
            'hpa': hpa,
            'pdb': pdb,
            'networkpolicies': policies,
            'rolebindings': bindings,
            'events': events,
            'refs': {k: sorted(v) for k, v in refs.items()},
            'pvs': sorted(pvs),
            'nodes': sorted(nodes),
            'pvcs': pvcs,
            'warnings': list(self.errors),
        }

    def logs(self, pod):
        containers = [
            c['name']
            for c in pod.get('spec', {}).get('containers', [])
            + pod.get('spec', {}).get('initContainers', [])
        ]
        container = choose('Container', [(c, c) for c in containers])
        if container is None:
            return
        previous = choose('Logs', [('Últimos 200 registros', False), ('Instancia anterior', True)])
        if previous is None:
            return
        show(
            run(
                self.base
                + ['logs', safe_arg(name(pod)), '-c', safe_arg(container), '--tail=200']
                + (['--previous'] if previous else [])
            )
        )

    def inspect(self, dep):
        rel = self.related(dep)
        print(f'{self.context} / {self.namespace} / {name(dep)} · SOLO LECTURA')
        for warning in rel['warnings']:
            print('AVISO:', warning)
        while True:
            entries = [('Deployment · manifiesto JSON (valores ocultos)', ('object', dep))]
            for k in (
                'pods',
                'replicasets',
                'services',
                'endpointslices',
                'ingresses',
                'httproutes',
                'hpa',
                'pdb',
                'networkpolicies',
                'rolebindings',
                'events',
            ):
                entries.append((f'{k} ({len(rel[k])})', ('list', k)))
            entries += [(f'{k} ({len(v)})', ('refs', k)) for k, v in rel['refs'].items()]
            entries += [
                ('PersistentVolumes', ('refs', 'pvs')),
                ('Nodes', ('refs', 'nodes')),
                ('StorageClasses', ('refs', 'storageclasses')),
                ('Helm releases (namespace)', ('helm', None)),
                ('Stern: seguir logs del Deployment', ('stern', None)),
                ('Actualizar relaciones', ('refresh', None)),
            ]
            action = choose(name(dep), entries)
            if action is None:
                return
            kind, value = action

            def act(kind, value):
                nonlocal rel, dep
                if kind == 'refresh':
                    dep = self.get('deployment', name(dep))
                    rel = self.related(dep)
                elif kind == 'object':
                    show(sanitize(value))
                elif kind == 'list':
                    obj = choose(
                        value,
                        [
                            (
                                name(o)
                                + ' · '
                                + str(o.get('status', {}).get('phase', o.get('reason', ''))),
                                o,
                            )
                            for o in rel[value]
                        ],
                    )
                    if obj is not None:
                        if value == 'pods':
                            op = choose(
                                name(obj),
                                [
                                    ('Detalles y contenedores', 'inspect'),
                                    ('Logs', 'logs'),
                                    ('Métricas (Metrics Server)', 'metrics'),
                                ],
                            )
                            if op == 'logs' and confirm(
                                'Consultar logs; pueden contener información sensible'
                            ):
                                self.logs(obj)
                            elif op == 'metrics':
                                show(
                                    run(
                                        self.base
                                        + ['top', 'pod', safe_arg(name(obj)), '--containers']
                                    )
                                )
                            elif op == 'inspect':
                                show(sanitize(obj))
                        else:
                            show(sanitize(obj))
                            if value == 'rolebindings' and confirm('Consultar rol referenciado'):
                                role = obj.get('roleRef', {})
                                if role.get('kind') in ('Role', 'ClusterRole') and role.get('name'):
                                    show(sanitize(self.get(role['kind'].lower(), role['name'])))
                elif kind == 'refs':
                    if value == 'secrets':
                        show(
                            {
                                'referencias': rel['refs'][value],
                                'nota': 'No se consultan valores ni objetos Secret.',
                            }
                        )
                        return
                    if value == 'storageclasses':
                        names = sorted(
                            {p.get('spec', {}).get('storageClassName') for p in rel['pvcs']}
                            - {None, ''}
                        )
                    else:
                        names = rel['refs'].get(value, rel.get(value, []))
                    selected = choose(value, [(n, n) for n in names])
                    if selected:
                        resource = self.get('pv' if value == 'pvs' else value, selected)
                        if value == 'configmaps':
                            show(
                                {
                                    'name': selected,
                                    'keys': sorted(resource.get('data', {})),
                                    'binary_keys': sorted(resource.get('binaryData', {})),
                                    'immutable': resource.get('immutable', False),
                                }
                            )
                            if confirm(
                                'Mostrar valores de ConfigMap; pueden contener datos sensibles'
                            ):
                                show(resource.get('data', {}))
                        else:
                            show(sanitize(resource))
                elif kind == 'helm':
                    show(
                        run(
                            [
                                'helm',
                                '--kube-context',
                                self.context,
                                '-n',
                                self.namespace,
                                'list',
                                '-o',
                                'json',
                            ]
                        )
                    )
                elif kind == 'stern' and confirm(
                    'Seguir logs; pueden contener información sensible'
                ):
                    launch(
                        [
                            'stern',
                            '--context',
                            self.context,
                            '--namespace',
                            self.namespace,
                            '--tail',
                            '100',
                            f'deployment/{safe_arg(name(dep))}',
                        ]
                    )

            attempt(act, kind, value)


def explorer():
    contexts = run(['kubectl', 'config', 'get-contexts', '-o', 'name']).splitlines()
    ctx = choose('Kubernetes · context', [(x, x) for x in contexts])
    if not ctx:
        return
    default = (
        run(
            [
                'kubectl',
                '--context',
                ctx,
                'config',
                'view',
                '--minify',
                '-o',
                'jsonpath={..namespace}',
            ],
            allow_failure=True,
        ).strip()
        or 'default'
    )
    ns = ask('Namespace (debe estar autorizado)', default)
    if not ns:
        return
    c = Cluster(ctx, ns)
    scope(ctx, ns)
    while True:
        rows = c.get('deployments').get('items', [])
        entries = [
            (
                f'{name(d):35} READY {d.get("status", {}).get("readyReplicas", 0)}/{d.get("spec", {}).get("replicas", 1)} · updated {d.get("status", {}).get("updatedReplicas", 0)}',
                d,
            )
            for d in rows
        ]
        dep = choose(
            f'{ctx} / {ns} / Deployments',
            entries
            + [
                ('K9s (readonly)', 'k9s'),
                ('Cambiar namespace', 'namespace'),
                ('Actualizar', 'refresh'),
            ],
        )
        if dep is None:
            return
        if dep == 'k9s':
            attempt(launch, ['k9s', '--context', ctx, '-n', ns, '-c', 'deployments', '--readonly'])
        elif dep == 'namespace':
            selected_ns = ask('Namespace', ns)
            if selected_ns:
                ns = selected_ns
                c = Cluster(ctx, ns)
        elif dep == 'refresh':
            continue
        else:
            attempt(c.inspect, dep)
