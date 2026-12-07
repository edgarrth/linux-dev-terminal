"""Inventario AWS con perfil y región explícitos. Solo operaciones de lectura."""

import datetime as dt
import os
import re
from .common import ask, attempt, choose, confirm, jsonrun, launch, run, safe_arg, show, scope

# etiqueta: servicio, operación, ruta del resultado, clave visible, operación de detalle opcional, opción del identificador
SERVICES = {
    'EC2 Instances': (
        'ec2',
        'describe-instances',
        'Reservations[].Instances[]',
        'InstanceId',
        None,
        None,
    ),
    'EC2 Volumes': ('ec2', 'describe-volumes', 'Volumes', 'VolumeId', None, None),
    'VPC': ('ec2', 'describe-vpcs', 'Vpcs', 'VpcId', None, None),
    'Subnets': ('ec2', 'describe-subnets', 'Subnets', 'SubnetId', None, None),
    'Security Groups': ('ec2', 'describe-security-groups', 'SecurityGroups', 'GroupId', None, None),
    'Route Tables': ('ec2', 'describe-route-tables', 'RouteTables', 'RouteTableId', None, None),
    'NAT Gateways': ('ec2', 'describe-nat-gateways', 'NatGateways', 'NatGatewayId', None, None),
    'Lambda': (
        'lambda',
        'list-functions',
        'Functions',
        'FunctionName',
        'get-function-configuration',
        '--function-name',
    ),
    'ECS': ('ecs', 'list-clusters', 'clusterArns', None, 'describe-clusters', '--clusters'),
    'ECR': ('ecr', 'describe-repositories', 'repositories', 'repositoryName', None, None),
    'EKS': ('eks', 'list-clusters', 'clusters', None, 'describe-cluster', '--name'),
    'S3': ('s3api', 'list-buckets', 'Buckets', 'Name', None, None),
    'RDS': ('rds', 'describe-db-instances', 'DBInstances', 'DBInstanceIdentifier', None, None),
    'DynamoDB': ('dynamodb', 'list-tables', 'TableNames', None, 'describe-table', '--table-name'),
    'API Gateway REST': ('apigateway', 'get-rest-apis', 'items', 'id', None, None),
    'API Gateway v2': ('apigatewayv2', 'get-apis', 'Items', 'ApiId', None, None),
    'IAM Roles': ('iam', 'list-roles', 'Roles', 'RoleName', 'get-role', '--role-name'),
    'CloudWatch Log Groups': (
        'logs',
        'describe-log-groups',
        'logGroups',
        'logGroupName',
        None,
        None,
    ),
    'CloudWatch Alarms': ('cloudwatch', 'describe-alarms', 'MetricAlarms', 'AlarmName', None, None),
    'SQS': ('sqs', 'list-queues', 'QueueUrls', None, None, None),
    'SNS': ('sns', 'list-topics', 'Topics', 'TopicArn', 'get-topic-attributes', '--topic-arn'),
    'EventBridge': ('events', 'list-event-buses', 'EventBuses', 'Name', None, None),
    'Step Functions': (
        'stepfunctions',
        'list-state-machines',
        'stateMachines',
        'stateMachineArn',
        'describe-state-machine',
        '--state-machine-arn',
    ),
    'Bedrock models': (
        'bedrock',
        'list-foundation-models',
        'modelSummaries',
        'modelId',
        None,
        None,
    ),
    'AgentCore Runtimes': (
        'bedrock-agentcore-control',
        'list-agent-runtimes',
        'agentRuntimes',
        'agentRuntimeId',
        'get-agent-runtime',
        '--agent-runtime-id',
    ),
    'AgentCore Gateways': (
        'bedrock-agentcore-control',
        'list-gateways',
        'items',
        'gatewayId',
        'get-gateway',
        '--gateway-identifier',
    ),
    'Glue Jobs': ('glue', 'list-jobs', 'JobNames', None, 'get-job', '--job-name'),
    'Glue Crawlers': ('glue', 'list-crawlers', 'CrawlerNames', None, 'get-crawler', '--name'),
    'Athena Workgroups': (
        'athena',
        'list-work-groups',
        'WorkGroups',
        'Name',
        'get-work-group',
        '--work-group',
    ),
}


def sanitize(obj):
    if isinstance(obj, list):
        return [sanitize(x) for x in obj]
    if isinstance(obj, dict):
        return {
            k: (
                '[oculto]'
                if any(
                    t in k.lower()
                    for t in (
                        'password',
                        'secret',
                        'credential',
                        'token',
                        'authorization',
                        'environment',
                        'definition',
                        'connectionstring',
                        'userdata',
                        'privatekey',
                        'defaultarguments',
                        'configuration',
                        'code',
                        'policy',
                        'input',
                        'output',
                    )
                )
                else sanitize(v)
            )
            for k, v in obj.items()
        }
    return obj


class AWS:
    def __init__(self, profile, region):
        self.profile = safe_arg(profile)
        self.region = safe_arg(region)
        self.env = {
            **os.environ,
            'AWS_PAGER': '',
            'AWS_CLI_AUTO_PROMPT': 'off',
            'AWS_EC2_METADATA_DISABLED': 'true',
        }
        self.base = [
            'aws',
            '--profile',
            self.profile,
            '--region',
            self.region,
            '--output',
            'json',
            '--cli-connect-timeout',
            '8',
            '--cli-read-timeout',
            '25',
        ]

    def get(self, *args):
        if not re.match(r'^(list-|describe-|get-|filter-)', args[1]):
            raise ValueError('Operación no permitida en el explorador.')
        return jsonrun(self.base + list(args), env=self.env)

    def logs(self, group):
        if confirm(
            f'Consultar los últimos logs de {group}; pueden contener datos sensibles y generar cargos'
        ):
            launch(
                [
                    'aws',
                    '--profile',
                    self.profile,
                    '--region',
                    self.region,
                    'logs',
                    'tail',
                    safe_arg(group),
                    '--since',
                    '10m',
                    '--format',
                    'short',
                ],
                env=self.env,
            )

    def lambda_metrics(self, fn):
        if not confirm('Consultar métricas CloudWatch de la última hora (puede generar cargos)'):
            return
        end = dt.datetime.now(dt.UTC)
        start = end - dt.timedelta(hours=1)
        for metric, stat in [('Invocations', 'Sum'), ('Errors', 'Sum'), ('Duration', 'Average')]:
            try:
                data = self.get(
                    'cloudwatch',
                    'get-metric-statistics',
                    '--namespace',
                    'AWS/Lambda',
                    '--metric-name',
                    metric,
                    '--dimensions',
                    f'Name=FunctionName,Value={safe_arg(fn)}',
                    '--start-time',
                    start.isoformat(),
                    '--end-time',
                    end.isoformat(),
                    '--period',
                    '300',
                    '--statistics',
                    stat,
                )
                print(metric)
                show(sorted(data.get('Datapoints', []), key=lambda x: x.get('Timestamp', '')))
            except RuntimeError as err:
                print(err)

    def inspect(self, label, row):
        service, operation, path, key, detail, option = SERVICES[label]
        ident = safe_arg(row[key] if key else row)
        while True:
            actions = [('Detalles del inventario', 'summary')]
            if detail:
                actions.append(('Consultar configuración', 'detail'))
            if label == 'Lambda':
                actions += [
                    ('Versions', 'versions'),
                    ('Event source mappings', 'triggers'),
                    ('Resource policy (metadatos)', 'policy'),
                    ('Execution role', 'role'),
                    ('VPC / security groups / subnets', 'network'),
                    ('CloudWatch Logs', 'logs'),
                    ('CloudWatch Metrics', 'metrics'),
                ]
            if label == 'CloudWatch Log Groups':
                actions += [('Consultar logs', 'cwlogs')]
            if label == 'ECS':
                actions += [('List services', 'ecs-services'), ('List tasks', 'ecs-tasks')]
            if label == 'EKS':
                actions += [('Node groups', 'nodegroups')]
            if label == 'ECR':
                actions += [('Images', 'images')]
            if label == 'S3':
                actions += [('Bucket configuration', 'bucket')]
            if label == 'SQS':
                actions += [('Queue attributes', 'queue')]
            if label == 'API Gateway REST':
                actions += [('Resources & methods', 'resources'), ('Stages', 'stages')]
            if label == 'API Gateway v2':
                actions += [('Routes', 'routes'), ('Integrations', 'integrations')]
            if label == 'EC2 Instances':
                actions += [
                    ('Attached volumes', 'volumes'),
                    ('Security groups', 'securitygroups'),
                    ('AMI', 'ami'),
                ]
            if label == 'AgentCore Runtimes':
                actions += [
                    ('Runtime versions', 'runtimeversions'),
                    ('Runtime endpoints', 'runtimeendpoints'),
                ]
            if label == 'AgentCore Gateways':
                actions += [('Gateway targets', 'gatewaytargets')]
            action = choose(f'{self.profile}/{self.region} · {ident}', actions)
            if action is None:
                return

            def execute(action):
                if action == 'summary':
                    show(sanitize(row))
                elif action == 'detail':
                    show(sanitize(self.get(service, detail, option, ident)))
                elif action == 'versions':
                    show(
                        sanitize(
                            self.get(
                                'lambda', 'list-versions-by-function', '--function-name', ident
                            )
                        )
                    )
                elif action == 'triggers':
                    show(
                        sanitize(
                            self.get(
                                'lambda', 'list-event-source-mappings', '--function-name', ident
                            )
                        )
                    )
                elif action == 'policy':
                    # La política puede contener ARNs de integraciones: no se muestra automáticamente.
                    if confirm('Mostrar política de invocación Lambda'):
                        show(self.get('lambda', 'get-policy', '--function-name', ident))
                elif action == 'role':
                    role = row.get('Role', '').rsplit('/', 1)[-1]
                    show(sanitize(self.get('iam', 'get-role', '--role-name', safe_arg(role))))
                    show(
                        sanitize(
                            self.get(
                                'iam', 'list-attached-role-policies', '--role-name', safe_arg(role)
                            )
                        )
                    )
                elif action == 'network':
                    cfg = row.get('VpcConfig', {})
                    show(cfg)
                    if cfg.get('SecurityGroupIds'):
                        show(
                            sanitize(
                                self.get(
                                    'ec2',
                                    'describe-security-groups',
                                    '--group-ids',
                                    *cfg['SecurityGroupIds'],
                                )
                            )
                        )
                    if cfg.get('SubnetIds'):
                        show(
                            sanitize(
                                self.get(
                                    'ec2', 'describe-subnets', '--subnet-ids', *cfg['SubnetIds']
                                )
                            )
                        )
                elif action == 'logs':
                    self.logs(
                        row.get('LoggingConfig', {}).get('LogGroup') or '/aws/lambda/' + ident
                    )
                elif action == 'metrics':
                    self.lambda_metrics(ident)
                elif action == 'cwlogs':
                    self.logs(ident)
                elif action == 'ecs-services':
                    show(self.get('ecs', 'list-services', '--cluster', ident))
                elif action == 'ecs-tasks':
                    show(self.get('ecs', 'list-tasks', '--cluster', ident))
                elif action == 'nodegroups':
                    show(self.get('eks', 'list-nodegroups', '--cluster-name', ident))
                elif action == 'images':
                    show(sanitize(self.get('ecr', 'describe-images', '--repository-name', ident)))
                elif action == 'bucket':
                    for op in (
                        'get-bucket-location',
                        'get-bucket-versioning',
                        'get-bucket-encryption',
                        'get-public-access-block',
                    ):
                        attempt(lambda op=op: show(self.get('s3api', op, '--bucket', ident)))
                elif action == 'queue':
                    show(
                        sanitize(
                            self.get(
                                'sqs',
                                'get-queue-attributes',
                                '--queue-url',
                                ident,
                                '--attribute-names',
                                'All',
                            )
                        )
                    )
                elif action in ('resources', 'stages'):
                    show(sanitize(self.get('apigateway', 'get-' + action, '--rest-api-id', ident)))
                elif action in ('routes', 'integrations'):
                    show(sanitize(self.get('apigatewayv2', 'get-' + action, '--api-id', ident)))
                elif action == 'volumes':
                    ids = [
                        x['Ebs']['VolumeId']
                        for x in row.get('BlockDeviceMappings', [])
                        if x.get('Ebs')
                    ]
                    if ids:
                        show(sanitize(self.get('ec2', 'describe-volumes', '--volume-ids', *ids)))
                elif action == 'securitygroups':
                    ids = [x['GroupId'] for x in row.get('SecurityGroups', [])]
                    if ids:
                        show(
                            sanitize(
                                self.get('ec2', 'describe-security-groups', '--group-ids', *ids)
                            )
                        )
                elif action == 'ami':
                    show(
                        sanitize(
                            self.get(
                                'ec2', 'describe-images', '--image-ids', safe_arg(row['ImageId'])
                            )
                        )
                    )
                elif action == 'runtimeversions':
                    show(
                        sanitize(
                            self.get(
                                'bedrock-agentcore-control',
                                'list-agent-runtime-versions',
                                '--agent-runtime-id',
                                ident,
                            )
                        )
                    )
                elif action == 'runtimeendpoints':
                    show(
                        sanitize(
                            self.get(
                                'bedrock-agentcore-control',
                                'list-agent-runtime-endpoints',
                                '--agent-runtime-id',
                                ident,
                            )
                        )
                    )
                elif action == 'gatewaytargets':
                    show(
                        sanitize(
                            self.get(
                                'bedrock-agentcore-control',
                                'list-gateway-targets',
                                '--gateway-identifier',
                                ident,
                            )
                        )
                    )

            attempt(execute, action)

    def inventory(self, label):
        service, op, path, key, _, _ = SERVICES[label]
        while True:
            rows = jsonrun(self.base + [service, op, '--query', path], env=self.env) or []
            entries = [
                (
                    str(row.get(key, '?'))
                    + ' · '
                    + str(row.get('FunctionName', row.get('name', row.get('Name', ''))))
                    if key
                    else str(row),
                    row,
                )
                for row in rows
            ]
            row = choose(label, entries + [('Actualizar', 'refresh')])
            if row is None:
                return
            if row != 'refresh':
                attempt(self.inspect, label, row)


def explorer():
    names = run(['aws', 'configure', 'list-profiles']).splitlines()
    profile = choose('AWS profile', [(x, x) for x in names])
    if not profile:
        return
    region = ask(
        'AWS region',
        run(
            ['aws', 'configure', 'get', 'region', '--profile', safe_arg(profile)],
            allow_failure=True,
        ).strip()
        or 'us-east-1',
    )
    if not region:
        return
    aws = AWS(profile, region)
    scope(profile)
    try:
        identity = jsonrun(aws.base + ['sts', 'get-caller-identity'], env=aws.env)
        show(identity)
    except RuntimeError:
        print(
            'Credenciales no disponibles. Autentícate explícitamente con aws sso login --profile PERFIL.'
        )
        return
    if not confirm(
        'Abrir inventario con esta identidad y región; utiliza un rol IAM de solo lectura'
    ):
        return
    while True:
        service = choose(
            f'AWS {profile}/{region} · {identity.get("Account", "?")}',
            [(s, s) for s in SERVICES] + [('TAWS (readonly, opcional)', 'taws')],
        )
        if not service:
            return
        if service == 'taws':
            attempt(launch, ['taws', '--profile', profile, '--region', region, '--readonly'])
        else:
            attempt(aws.inventory, service)
