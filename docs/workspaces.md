# Workspaces en detalle

Guía de cada espacio de trabajo. La instalación, los atajos y la configuración general están en el [README](../README.md); los ejemplos por tecnología, en [tutoriales.md](tutoriales.md).

Contenido: [Developer](#developer) · [Containers](#containers) · [Kubernetes](#kubernetes) · [Cloud](#cloud) · [Databases](#databases) · [Integrations](#integrations) · [AI Engineering](#ai-engineering) · [System](#system)

## Developer

### Distribución del espacio de trabajo

```bash
axiz dev "$HOME/projects/payments-api"
```

Se abre el editor y, cuando el agente principal (Codex por defecto) está instalado y `roles.open_main` está habilitado, se inicia ese agente. Con al menos 160 columnas y 42 filas, se crean paneles para Neovim, el agente principal y la shell del proyecto. En ventanas menores, el agente se sitúa en una ventana independiente. Las ventanas auxiliares se crean al abrir el workspace y las operaciones del proyecto se ejecutan bajo demanda.

| Ventana | Contenido |
| --- | --- |
| `editor` | Neovim, agente principal y terminal. |
| `agents` | Agent Deck opcional y creación de worktrees. |
| `git` | LazyGit para cambios, ramas y commits. |
| `tests` | Tareas, lint y pruebas del proyecto. |
| `runtime` | Ejecución, Compose, SAM y tareas de desarrollo. |
| `database` | Selector compartido con Databases. |
| `api` | Selector de Integrations. |
| `environment` | Información de perfiles y entorno Conda. |

### Edición y navegación en Neovim

Se utiliza un único editor para todos los lenguajes. Tree-sitter y el resaltado semántico de LSP proporcionan colores; se habilitan guías de indentación, números de línea, árbol de archivos, pestañas de buffers, diagnósticos y navegación a símbolos mediante LazyVim y sus extensiones. Los archivos se abren sin reformatearlos. EditorConfig y las convenciones del proyecto prevalecen sobre la indentación general. El formateo al guardar está desactivado por defecto.

| Tipo de archivo | Soporte configurado |
| --- | --- |
| Java y Spring Boot | JDTLS, extra Java de LazyVim, símbolos y depuración cuando se dispone de JDK/adaptador. |
| Python | Basedpyright, Ruff, intérprete Conda del proyecto y pruebas/depuración según dependencias. |
| Angular, TypeScript y JavaScript | Extra Angular y TypeScript, HTML, CSS y SCSS; Node y dependencias del proyecto. |
| YAML, JSON, `.properties` | Sintaxis, indentación; LSP YAML/JSON y sintaxis nativa `jproperties`. |
| Dockerfile, Compose, Helm y Terraform | Extras Docker, YAML, Helm y Terraform, validaciones según clientes. |
| SQL, TOML, Bash, XML, Markdown | Sintaxis y extras disponibles; bashls y LemMinX cuando se habilitan. |
| Go, Rust y .NET | Extras opcionales definidos en la lista de lenguajes. |

Se activan los servidores y parsers compatibles con los perfiles. Las funciones de Spring, Angular y otros frameworks no son equivalentes a todos los inspectores de un IDE gráfico. La disponibilidad de formateadores, adaptadores DAP y servidores se verifica con `:Mason` y `:checkhealth`.

| Atajo dentro de Neovim | Acción |
| --- | --- |
| `Espacio e` | Abrir/cerrar Neo-tree. |
| `Espacio f f` | Buscar archivos. |
| `Espacio s g` | Buscar texto en el proyecto. |
| `Espacio c s` | Consultar clases, funciones, métodos y símbolos con Aerial. |
| `gd` | Ir a definición mediante LSP. |
| `Espacio c f` | Formatear código con el formateador disponible. |
| `Espacio g d` | Abrir Diffview. |
| `i` / `Esc` | Entrar en inserción / regresar a modo normal. |
| `:w` | Guardar. |
| `:q` / `:qa` | Cerrar ventana / salir del editor. |
| `:checkhealth` / `:Mason` / `:Lazy` | Diagnosticar, revisar servidores y plugins. |
| `Ctrl+H/J/K/L` | Navegar entre divisiones desde Neovim con vim-tmux-navigator. |

Desde otras aplicaciones se utiliza `Ctrl+B` y las flechas para cambiar de panel sin interceptar atajos nativos. Para abrir una clase Java, un módulo Python o un Dockerfile, se selecciona desde Neo-tree o desde el buscador de archivos. Se revisa el árbol de símbolos, se realiza la modificación, se guarda y se ejecutan las pruebas del proyecto. Para consultar el tipo de archivo activo se utiliza `:set filetype?`.

### Agentes: principal y asesores

| Rol | Uso | Por defecto |
| --- | --- | --- |
| Principal (`roles.main`) | Implementación, refactorización y pruebas, con permisos de escritura bajo aprobación. | Codex |
| Asesores (`roles.advisors`, hasta 2) | Consultas técnicas, revisión y segunda opinión, en modo plan o solo lectura. | Claude Code y Antigravity (`agy`) |
| Desactivado | Cualquier agente que no aparece en `roles`: sin atajo, sin `axiz consult` y sin revisión de sesión en `axiz doctor`. | Kiro (`kiro-cli`) |

Cualquiera de los cuatro agentes (`codex`, `claude`, `agy`, `kiro`) puede ser principal o asesor. Los argumentos de cada rol están en `agents.<agente>.main` y `agents.<agente>.advisor` de `developer.json`:

| Agente | Como principal | Como asesor | Consulta (`axiz consult`) |
| --- | --- | --- | --- |
| Codex | `--sandbox workspace-write --ask-for-approval on-request` | `--sandbox read-only --ask-for-approval on-request` | `codex exec --sandbox read-only` |
| Claude Code | `--permission-mode default` | `--permission-mode plan` | `claude -p` en plan, sin herramientas ni MCP |
| Antigravity | modo predeterminado (pide aprobación) | `--mode=plan` | `agy --mode=plan -p` |
| Kiro | `kiro-cli chat` (pide aprobación) | `--agent kiro_planner` | `kiro-cli chat --no-interactive --agent kiro_planner` (sin herramientas de confianza) |

Para cambiar los roles basta con un `developer.local.json` como este, con Kiro de principal, Claude y Codex de asesores, y Antigravity desactivado:

```json
{
  "roles": {
    "main": "kiro",
    "advisors": ["claude", "codex"]
  }
}
```

El cambio se aplica a los atajos al pulsarlos; el agente que abre Developer al iniciar se lee al crear la sesión. `"open_main": false` evita abrir el principal al iniciar (sustituye a `show_codex`, que se sigue respetando).

Dentro de Developer, se pulsa `Ctrl+B` y después una de las siguientes teclas:

| Tecla | Acción |
| --- | --- |
| F1 | Mostrar u ocultar el agente principal. |
| F2 | Mostrar u ocultar el primer asesor. |
| F3 | Mostrar u ocultar el segundo asesor. |
| F4 | Alternar entre editor y ventana `agents`. |
| F5 | Mostrar u ocultar la terminal del proyecto. |
| F6 | Alternar entre editor y LazyGit. |

Se conserva el proceso del agente al ocultarlo: el panel se mueve a una ventana independiente. Al seleccionar otro agente, se mantiene el anterior. En modo compacto se alternan ventanas completas. `Ctrl+B w` permite consultar también las ventanas ocultas; `Ctrl+B z` amplía o restaura el panel activo.

Para cerrar definitivamente Codex o Claude se utiliza `/exit` en la interfaz del cliente; para Antigravity y Kiro se consulta `/help` de la versión instalada. Como alternativa para todos, se selecciona el panel y se utiliza `Ctrl+B x`, con confirmación. Se guardan los cambios y se espera a que terminen las operaciones antes de cerrar. `Ctrl+B d` no cierra los clientes: desconecta el workspace. Si el proceso termina, se puede abrir nuevamente con F1, F2 o F3.

Desde la shell de un proyecto también se admiten las siguientes operaciones; los comandos `--resume` recuperan una conversación si el agente no tiene ya un panel vivo:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && axiz agent codex)
(cd "$project" && axiz agent codex --resume)
(cd "$project" && axiz agent claude --resume)
(cd "$project" && axiz agent agy --resume)
(cd "$project" && axiz agent kiro --resume)   # solo si Kiro está activo en roles
```

Cada cliente gestiona su propio historial. Los comandos configurados son `codex resume --last`, `claude --continue`, `agy -c` y `kiro-cli chat --resume`, junto con los argumentos del rol definidos en `developer.json`. Se ajustan las listas `command`, `resume`, `main`, `advisor` y `consult` en el override local si cambia el contrato de una versión instalada. La recuperación de conversaciones no recupera procesos terminados por un apagado.

Para consultar una alternativa técnica sin iniciar una sesión interactiva, se dispone de un envío puntual a uno de los asesores (`roles.advisors`); el principal y los agentes desactivados no se consultan:

```bash
axiz consult claude '¿Cómo se puede verificar la idempotencia de un endpoint?'
axiz consult agy '¿Qué alternativa evita duplicar una transacción?'
```

Antes de enviar la pregunta se pide confirmación. En una ejecución no interactiva (por ejemplo, cuando el agente principal invoca el comando), `--allow-send` solo se usa si el usuario ya autorizó el envío. Desde el sandbox `workspace-write` de Codex, la consulta necesita red y escribir en el home, así que Codex pide aprobar su ejecución fuera del sandbox: esa aprobación es la autorización. La consulta se ejecuta desde un directorio temporal, solo con la pregunta, sin adjuntar archivos del repositorio. Claude deshabilita las herramientas incorporadas y MCP para esta operación; Codex usa el sandbox `read-only` y Kiro no confía ninguna herramienta, así que en modo no interactivo se deniegan. Ni el modo plan ni la consulta son un sandbox del sistema operativo. No se envían código restringido, datos de clientes ni credenciales a proveedores no autorizados.

La respuesta tiene un límite de tiempo (`consult.timeout`, 300 s por defecto, en `developer.local.json`). Si la CLI falla, AXiZ muestra su mensaje y una pista para los casos habituales: sin sesión, límite de uso de la suscripción o sin conectividad.

### Suscripciones y facturación

AXiZ solo lanza las CLIs oficiales con la sesión que iniciaste en cada una; nunca lee, copia ni transmite tokens. Algunas variables de entorno hacen que una CLI facture por API en lugar de usar tu suscripción, por ejemplo `ANTHROPIC_API_KEY` en Claude Code. La lista de cada agente está en `agents.<agente>.api_env` de `developer.json`.

- `axiz doctor` muestra el estado de sesión que informa cada CLI: `claude auth status`, `codex login status`, `kiro-cli whoami` y, para Antigravity, `agy usage` (consulta la cuota de la cuenta sin hacer inferencia y solo responde con una sesión iniciada) y avisa si alguna de esas variables está definida. Los agentes desactivados se listan sin revisar su sesión.
- `axiz consult` las retira del entorno de la consulta mientras `consult.subscription_only` sea `true`. Es seguro porque la consulta no ejecuta herramientas.
- `axiz agent` y los atajos F1–F3 solo advierten, sin retirarlas, porque el agente ejecuta comandos del proyecto que pueden necesitarlas (por ejemplo, las pruebas de una aplicación de IA).

Para comprobar la comunicación real con cada asesor (consume una mínima parte de la cuota):

```bash
axiz consult claude 'Responde solo: OK'
axiz consult agy 'Responde solo: OK'
```

### Instrucciones y skills de los agentes

`axiz consult` es deliberadamente mínimo: solo envía una pregunta. Para delegación entre agentes, adjuntos seleccionados, sesiones o validaciones con veredicto, usa las skills personales de cada cliente (por ejemplo, en `~/.codex/skills/`), que viven fuera de los repositorios. AXiZ no crea ni modifica archivos de instrucciones ni skills en los proyectos.

### Agent Deck y trabajo en paralelo

Agent Deck es opcional. Se abre con `Ctrl+B F4`, se pulsa Enter en el menú `agents` y se administran sus sesiones en el socket `axiz-agent-deck`. Se mantiene separado del servidor de AXiZ y no importa automáticamente los paneles existentes. La opción `W` del menú abre la gestión de worktrees. `Q` vuelve a la shell.

Para una tarea paralela se crea una rama y un directorio de trabajo distintos:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && axiz worktree)
```

Se selecciona la creación y se proporciona una rama nueva y una ruta inexistente, por ejemplo `feat/payment-tests` y `~/projects/payments-tests`. También se puede utilizar Git directamente:

```bash
git -C "$project" worktree list
git -C "$project" worktree add -b feat/payment-tests "$HOME/projects/payments-tests"
axiz dev "$HOME/projects/payments-tests"
```

Las dos alternativas de creación son excluyentes para la misma rama. No se modifican simultáneamente los mismos archivos desde dos agentes. Se revisan cambios y diffs en LazyGit y se ejecutan pruebas antes de integrar ramas. Un worktree separa los archivos, pero no las credenciales ni los servicios compartidos. Al retirar un worktree, se comprueba primero que no existan cambios pendientes y se cierra su sesión.

### Entornos Conda y perfiles de desarrollo

Se detecta Conda mediante PATH, `CONDA_EXE` y ubicaciones habituales de Miniforge, Miniconda o Anaconda. No se crean entornos automáticamente ni se activa `base`. Se puede indicar un entorno existente por nombre o ruta absoluta, seleccionar uno desde el menú o fijar la propiedad `conda` en `developer.local.json`.

```bash
conda env list
axiz dev "$HOME/projects/credit-agent" --conda credit-agent
axiz dev "$HOME/projects/merchant-ui" --conda none
```

`none` evita la activación gestionada, pero no elimina una inicialización personal de Conda. Neovim, sus clientes de programación, shells y tareas utilizan `conda run --no-capture-output --prefix` cuando se selecciona un entorno. Basedpyright recibe su intérprete Python. La CLI de AXiZ conserva el Python de Fedora. Una sesión existente conserva el entorno original; se termina la sesión después de guardar el trabajo antes de cambiarlo. uv se mantiene como alternativa cuando el proyecto lo utiliza explícitamente.

| Perfil | Detección en la raíz | Uso |
| --- | --- | --- |
| `microservices` | `pom.xml`, Gradle, `pyproject.toml`, `package.json`, `.csproj` | Servicios Java, Python, Node y .NET. |
| `serverless` | SAM, Serverless Framework, `host.json` | AWS Lambda y Azure Functions. |
| `angular` | `angular.json` | Frontend Angular. |
| `data-engineering` | `environment.yml`, lock Conda, `dbt_project.yml` | Pipelines y SQL. |
| `data-science` | Notebooks o directorio `notebooks` | Experimentos y análisis Python. |
| `ai-agents` | `langgraph.json`, configuración AgentCore o evaluaciones | Aplicaciones con agentes. |
| `infrastructure` | `.tf`, `Chart.yaml`, `infra/`, `terraform/` | Infraestructura como código. |
| `custom` | Sin coincidencias | Lenguajes globales o configuración manual. |

Los marcadores se evalúan en el nivel raíz. Se pueden combinar perfiles, añadir o retirar marcadores y lenguajes, y registrar tareas particulares en el ejemplo JSON de configuración. No se necesita una clase de configuración por tecnología. En un monorepositorio se selecciona el subproyecto adecuado o se registra un override que combina perfiles. Los lenguajes comunes se añaden a los perfiles detectados. Un lenguaje que no esté contemplado en `config/nvim/init.lua` requiere su integración LSP/plugin correspondiente.

### Ejecución de tareas de proyecto

En `tests` y `runtime` se ofrecen las tareas configuradas, junto con los comandos detectados por los archivos del proyecto. Se utiliza `Ctrl+B w` para seleccionar la ventana por nombre; cada ejecución requiere confirmación. Si existe `Taskfile.yml`, se ofrecen `task --list`, `check`, `test`, `lint`, `run` y `build` cuando correspondan. Las tareas concretas deben existir en el proyecto. Las listas `tasks.tests` y `tasks.runtime` del override contienen nombres visibles y arrays de argumentos literales; no se evalúan como código shell.

Los ejemplos completos por stack (Java, Python, Node, Serverless, Angular, datos, IA e infraestructura) están en [tutoriales.md](tutoriales.md).

## Containers

Se requiere Docker CLI y acceso autorizado al daemon, mediante Docker Engine (o Podman con socket compatible) configurado aparte; en WSL también sirve Docker Desktop con integración WSL. No se instala ni arranca el daemon desde AXiZ. El acceso al socket Docker es privilegiado; se verifica el contexto antes de administrar recursos.

```bash
docker context ls
docker context show
axiz docker
```

Se selecciona `Containers (incluye detenidos)` para consultar estado e imágenes asociadas. Se revisan `Images`, `Volumes`, `Networks`, `Storage usage` y `Compose projects` para investigar dependencias y espacio. Se selecciona `Container metrics (snapshot)` para una lectura puntual de CPU y memoria. Desde `Lazydocker` se inspeccionan los logs y métricas de un contenedor en ejecución y se navega entre servicios Compose; la herramienta también permite operaciones de escritura.

En un proyecto que ya disponga de Compose se puede levantar únicamente la infraestructura definida en sus servicios y después ejecutar la aplicación desde `runtime`. Si el propio proyecto proporciona una composición completa, se utiliza esa configuración:

```bash
project="$HOME/projects/payments-api"
# Los nombres postgres y redis deben existir en el compose del proyecto.
docker compose --project-directory "$project" -f "$project/compose.yaml" config --services
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d postgres redis
# Alternativa, solo si el proyecto define también el servicio de aplicación:
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d --build
# Reutilización de imágenes existentes, si el proyecto soporta esta modalidad:
docker compose --project-directory "$project" -f "$project/compose.yaml" up -d --no-build
docker compose --project-directory "$project" -f "$project/compose.yaml" ps
```

Estas modalidades pertenecen al proyecto inspeccionado, no a AXiZ. Los scripts de precarga y puertos corresponden a ese Compose. Se selecciona el contenedor afectado en Lazydocker para revisar logs y reinicios. No se ejecutan `prune`, borrado de volúmenes, reinicio de contenedores ni otros cambios automáticamente.

## Kubernetes

Se requiere un kubeconfig autorizado, `kubectl` compatible y RBAC que permita las consultas necesarias. K9s, Stern y Helm complementan el inspector. Se empieza en Deployments del namespace seleccionado.

```bash
kubectl config get-contexts
axiz kube
```

### Investigación de un Deployment

- Se selecciona contexto y namespace, después el Deployment afectado. Se revisan las réplicas listas y actualizadas.
- Se abre `Deployment · manifiesto JSON (valores ocultos)` para revisar la estrategia, imagen y plantilla de pods.
- Se navega a `replicasets` y `pods`. Dentro de un pod se selecciona `Detalles y contenedores` para comprobar reinicios, estado, probes, montajes y requests/limits.
- Se selecciona `Logs` y el contenedor; se eligen los últimos 200 registros o la instancia anterior. Para métricas se necesita Metrics Server. Stern permite seguir logs del Deployment tras confirmación.
- Se abre `configmaps` para consultar las claves y, de forma explícita, sus valores. `secrets` solo lista referencias; no se obtienen los objetos Secret ni se muestran valores.
- Se navega a `persistentvolumeclaims`, `PersistentVolumes` y `StorageClasses` para comprobar los volúmenes y su enlace. Se contrasta el montaje con el manifiesto del pod.
- Se revisan `services`, `endpointslices`, `ingresses`, `httproutes`, `hpa`, `pdb`, `networkpolicies`, `rolebindings`, `serviceaccounts`, `Nodes` y `events` según la investigación.
- Se selecciona `Actualizar relaciones` para repetir la consulta tras un cambio observado. K9s se abre desde el menú de Deployments en modo `--readonly` para navegación adicional.

Las relaciones Deployment → ReplicaSet → Pod se calculan mediante `ownerReferences` por UID. Las configuraciones se obtienen a partir de `env`, `envFrom`, volúmenes y referencias declaradas. Los Services se relacionan mediante selectores o EndpointSlices; los demás recursos utilizan sus campos de referencia disponibles. No se presupone una relación por similitud de nombres. Los recursos inaccesibles se indican; no se interpretan como inexistentes.

Para contrastar resultados con el cliente nativo se utiliza un contexto y namespace explícitos:

```bash
contexto=development
namespace=payments
kubectl --context "$contexto" -n "$namespace" get deployments
kubectl --context "$contexto" -n "$namespace" get pods
kubectl --context "$contexto" -n "$namespace" get pvc
kubectl --context "$contexto" -n "$namespace" get events --sort-by=.lastTimestamp
```

Se sustituyen los valores por los autorizados. El inspector no ejecuta `apply`, `delete`, `exec` ni lee Secret. La cobertura de operadores, CRD, referencias entre namespaces y almacenamiento específico depende del clúster. La información de Helm se limita al inventario del namespace. Los logs y ConfigMaps pueden contener datos sensibles aunque se oculten ciertos campos de los manifiestos. El modo readonly de K9s no reemplaza RBAC.

## Cloud

Explorador de infraestructura AWS mediante operaciones de lectura de AWS CLI. Se requiere un perfil, una región y permisos IAM adecuados. No se inicia sesión automáticamente.

```bash
aws configure list-profiles
# Cuando se utiliza AWS IAM Identity Center y el perfil ya está configurado:
aws sso login --profile development
axiz cloud
```

Si el perfil todavía no existe, se configura mediante `aws configure sso`. En el explorador se seleccionan el perfil y la región. Se comprueba la identidad STS mostrada y se confirma la apertura del inventario. Los valores de cuenta y región no se deducen del nombre del proyecto.

| Área | Inventario |
| --- | --- |
| Compute y contenedores | EC2, EBS, Lambda, ECS, ECR y EKS. |
| Networking | VPC, subnets, Security Groups, route tables y NAT Gateways. |
| Datos | S3, RDS, DynamoDB, Glue jobs/crawlers y Athena workgroups. |
| Integraciones | API Gateway REST/v2, SQS, SNS, EventBridge y Step Functions. |
| Seguridad y observabilidad | Roles IAM, CloudWatch Log Groups y alarmas. |
| IA | Modelos Bedrock, runtimes y gateways AgentCore. |

### Investigación de una Lambda

Se selecciona `Lambda` y la función que se investiga. En `Consultar configuración` se revisan runtime, memoria y timeout. Se consulta `Versions` para identificar versiones publicadas, `Event source mappings` para conocer fuentes de eventos y `Resource policy (metadatos)` para revisar la política de invocación tras confirmación. Se selecciona `Execution role` para consultar el rol y las políticas adjuntas, y `VPC / security groups / subnets` para revisar la red. Finalmente, se consultan `CloudWatch Logs` y `CloudWatch Metrics` bajo demanda; las métricas de Lambda incluyen invocaciones, errores y duración media de la última hora.

Para verificar el destino y contrastar el inventario:

```bash
perfil=development
region=us-east-1
aws --profile "$perfil" --region "$region" sts get-caller-identity
aws --profile "$perfil" --region "$region" lambda list-functions \
  --query 'Functions[].{Name:FunctionName,Runtime:Runtime,Memory:MemorySize}'
```

En EC2 se consultan los volúmenes, security groups y AMI; en ECS los servicios y tasks; en EKS los node groups; en ECR las imágenes; en S3 la configuración de ubicación, versionamiento, cifrado y acceso público; en API Gateway sus recursos, stages, rutas e integraciones. AgentCore incorpora consultas de versiones, endpoints y targets de gateway. Algunos tipos ofrecen únicamente inventario y configuración JSON. No se resuelve un grafo universal de dependencias AWS.

Se dispone de las ventanas `terraform` y `terminal` para comandos manuales. No se presupone que hereden la selección realizada en el explorador; se indica el perfil y región explícitamente. TAWS se abre como cliente opcional en modo readonly. Las consultas de métricas, logs y recursos pueden tener costo; se ejecutan según los permisos y necesidades de investigación. Azure se utiliza mediante sus clientes propios, no mediante el inventario AWS.

## Databases

Se utilizan perfiles locales de conexión definidos en `connections.toml`, con los ejemplos de `config/axiz/connections.toml.example`. Se requiere que las bases de datos existan, tengan conectividad y dispongan de identidades de lectura autorizadas. No se aprovisionan servidores, esquemas ni datos de prueba desde AXiZ.

```bash
axiz db
```

En el menú se selecciona `Conexión configurada (cliente nativo)` y el perfil correspondiente. Se revisan ambiente, motor y destino antes de confirmar. La ventana `database` de Developer utiliza el mismo selector. Los clientes avanzados se pueden configurar con sus propios perfiles de conexión.

### PostgreSQL

Se selecciona un perfil `postgres`. Si Harlequin está disponible se ofrece su IDE SQL; como alternativa se abre `psql`. La conexión nativa solicita la contraseña y establece la preferencia de transacciones de solo lectura; se utiliza de todas formas un rol de lectura real. Se prueban primero consultas que no dependen de datos específicos:

```sql
SELECT current_database(), current_user;
SELECT version();
```

Se consulta después el esquema, índices y tablas autorizadas. `EXPLAIN` permite investigar un plan sin ejecutar la consulta; `EXPLAIN ANALYZE` sí la ejecuta y se reserva para casos aprobados. En psql se utiliza `\dt` para listar tablas, `\d nombre_tabla` para describir una tabla y `\q` para salir. En Harlequin se utiliza el explorador y el editor SQL, según los atajos de su versión.

### MySQL / MariaDB

Se selecciona un perfil `mysql`. El cliente nativo solicita contraseña; para Harlequin se configura previamente un perfil nativo y se referencia mediante `harlequin_profile`. Para destinos remotos se requiere TLS con una CA y verificación de identidad.

```sql
SELECT DATABASE(), CURRENT_USER();
SHOW TABLES;
```

Se exploran columnas e índices con `SHOW COLUMNS FROM nombre_tabla` y `SHOW INDEX FROM nombre_tabla`; se utiliza `EXPLAIN` sobre consultas autorizadas. Se sale mediante `exit`. Las restricciones de escritura se aplican en los grants del motor, no en el menú.

### MongoDB

Se selecciona un perfil `mongo`, con `auth_db` según la base de autenticación. Se abre `mongosh` y se revisan las colecciones disponibles:

```javascript
show collections
// Solo sobre una colección existente y autorizada:
db.events.find({}, { _id: 1 }).limit(5)
```

Se utilizan `getIndexes()` y `explain()` sobre la colección o consulta seleccionada para investigar índices y planes. Vi Mongo se ofrece como cliente opcional con sus propios perfiles para explorar documentos y agregaciones. Se sale de mongosh con `exit`. No se visualizan ni exportan automáticamente documentos completos.

### Redis

Se selecciona un perfil `redis`. Se solicita la contraseña si `auth` está habilitado. Se abre el inspector y se selecciona `SCAN: page of keys`. Se revisa el cursor siguiente y se selecciona una clave para consultar tipo, TTL y tamaño estimado. `INFO memory`, `INFO stats`, `LATENCY LATEST` y `DBSIZE` permiten investigar consumo de memoria, operaciones y latencia disponible.

En `Native CLI` se pueden contrastar las consultas de lectura con el cliente Redis/Valkey:

```text
SCAN 0 COUNT 100
TYPE clave
TTL clave
MEMORY USAGE clave
INFO memory
INFO stats
LATENCY LATEST
DBSIZE
```

Se sustituye `clave` por una clave autorizada obtenida del SCAN. `COUNT` es una sugerencia de tamaño de página; se repite el cursor hasta que vuelva a 0 cuando se requiere completar el recorrido. Un TTL de -1 indica que no existe expiración y -2 que la clave no existe. El inspector no ejecuta `KEYS *`, `MONITOR` ni comandos de modificación. La cuenta ACL debe restringir las operaciones efectivas.

## Integrations

Se utiliza este espacio para investigar contratos HTTP/REST, GraphQL, gRPC y Kafka. Posting requiere una colección o URL autorizada; grpcurl necesita un servicio accesible, con reflection o su definición `.proto`; kcat requiere el broker y configuración de autenticación correspondientes. Los servicios y brokers pertenecen a los proyectos externos.

```bash
axiz api
```

### HTTP y GraphQL

Se selecciona `HTTP / REST / GraphQL · Posting`. Se registra la URL del servicio, método, headers y cuerpo de acuerdo con su contrato. Para una primera prueba se utiliza una operación GET de solo lectura, se confirma el destino y se ejecuta la petición desde la interfaz. Se inspeccionan el estado HTTP, headers, cuerpo y tiempo de respuesta. En GraphQL se registra la operación y sus variables conforme al esquema del servicio. Los tokens se gestionan en la configuración del cliente y no en el repositorio AXiZ.

Se puede contrastar una ruta real desde la terminal (la variable se define con un endpoint de laboratorio existente):

```bash
url='http://127.0.0.1:8000/health'
curl -fsS --max-time 10 -i "$url"
```

Este ejemplo solo aplica a un servicio que publique `/health`. Se espera el código y cuerpo especificados por su contrato; AXiZ no provee esa ruta. En la ventana `testing` se ejecutan suites Hurl o k6 del proyecto. No se generan ni se ejecutan pruebas de carga automáticamente.

### gRPC

Se abre la ventana `grpc` o se selecciona `gRPC · reflection`. Se introduce `host:port`, se confirma la conexión y se listan los servicios. Se selecciona el nombre del servicio para describir métodos y mensajes. Si no hay reflection, se usa la definición `.proto` del proyecto en la terminal:

```bash
grpcurl -plaintext 127.0.0.1:50051 list
```

El ejemplo sin TLS se limita a un servidor local de laboratorio con reflection. Las invocaciones concretas requieren el método y payload reales. Para un servicio remoto se utiliza TLS y los parámetros de autenticación autorizados.

### Kafka y pruebas de integración

Se registra un perfil `[kafka.*]` en `connections.toml`, con brokers y ruta al archivo de configuración nativo de kcat. El archivo nativo contiene las opciones TLS/SASL necesarias y queda protegido fuera del checkout. Se abre `Kafka · topics, partitions, consume`, se selecciona el perfil y `Topics and partitions`. Para investigar mensajes se introduce topic y partición, y se confirma `Read up to 20 recent messages`. Se utiliza lectura acotada sin registrar un consumer group para ese consumo; no se publica ningún evento automáticamente.

En la ventana `testing` se ejecutan las pruebas del contrato existente:

```bash
project="$HOME/projects/payments-api"
(cd "$project" && hurl --test suite.hurl)
# Solo en un destino de carga explícitamente autorizado:
(cd "$project" && k6 run script.js)
```

Los archivos deben existir en el proyecto. Las pruebas de carga pueden afectar la disponibilidad y no se lanzan contra producción por defecto. HTTPie y websocat permiten complementar las consultas manuales.

## AI Engineering

Se agrupan vLLM, Ollama y Hugging Face en Model Explorer. Se requiere un servidor accesible o un catálogo autorizado. No se instala el motor, no se descargan modelos y no se realizan inferencias al abrir el layout. Se definen perfiles `model` en `connections.toml`; si no hay perfiles, se ofrecen los endpoints locales habituales de Ollama y vLLM como opciones, sin conectarse automáticamente.

```bash
axiz ia "$HOME/projects/credit-agent"
```

| Ventana | Función |
| --- | --- |
| `models` | Inventario e inspección. |
| `serving` | Métricas y estado del servidor. |
| `playground` | Comparación de dos modelos. |
| `agents` | Ejecución de tareas de agentes y apertura de trazas. |
| `evals` | Ejecución de tareas de evaluación y apertura de reportes. |
| `training` | Tareas de entrenamiento e interfaces nativas de seguimiento. |
| `gpu` | GPU local, cuando esté disponible. |
| `terminal` | Consola del proyecto. |

### vLLM

Se selecciona `vLLM / Ollama / compatible OpenAI` y el perfil del servidor vLLM. En `Estado / versión` se verifica conectividad y versión; en `Inventario e inspección de modelos` se consultan los identificadores expuestos. En `Serving metrics` se obtienen dos muestras de `/metrics`. Se calculan tasas de generación y medias a partir de los contadores disponibles, además de solicitudes en ejecución/espera, gauges de KV cache y ratio de prefix cache. Los contadores que retroceden no se utilizan para calcular deltas. No se inventa p95, TPOT o TTFT cuando la serie no está disponible.

En `Playground · chat` se selecciona el modelo, se introduce un prompt no sensible y los límites de generación; se confirma el envío. Se revisan la respuesta, el tiempo total y los tokens de salida disponibles. `Embeddings` permite comprobar cantidad y dimensiones de los vectores en modelos compatibles.

### Ollama

Se selecciona el perfil local o remoto. Se consultan los modelos descargados (`/api/tags`) y los cargados en memoria (`/api/ps`). Se selecciona un modelo para consultar su configuración mediante `/api/show`, incluidas cuantización, detalles y tamaño cuando el servidor los publica. `Serving metrics` muestra la información de modelos activos que devuelve Ollama. El chat y embeddings requieren una acción explícita; el tiempo y los tokens de generación provienen de la respuesta del motor.

### Hugging Face

Se selecciona `Hugging Face Hub / cache / endpoints`. En `Model Hub` o `Dataset Hub` se introduce un término de búsqueda y se confirma la consulta; se inspecciona la ficha devuelta. Se consultan metadatos y licencias cuando estén publicados. En `Local cache` se invoca `hf cache ls --revisions` y en `Inference Endpoints` se invoca `hf endpoints ls` con la autenticación del cliente HF. Se requiere `hf` para estas últimas dos operaciones. El token opcional `HF_TOKEN` se configura fuera de Git. No se descarga ni se elimina ningún modelo automáticamente.

### Comparación, agentes y entrenamiento

En `playground` se seleccionan dos pares servidor/modelo. Se introduce el mismo prompt, temperatura y máximo de tokens y se confirma el envío a ambos destinos. Se comparan el contenido y los tiempos observados; la velocidad de generación informada por Ollama y la velocidad calculada por tiempo total para APIs compatibles OpenAI se presentan como métricas distintas. Las muestras no son un benchmark estadístico ni un cálculo de percentiles.

Para desarrollar un agente se registran las tareas de ejecución, evaluación y entrenamiento en las secciones `[jobs.agents.*]`, `[jobs.evals.*]` y `[jobs.training.*]` de `connections.toml`. Se abre el layout con el directorio del proyecto que contiene los scripts. Se selecciona la tarea de la ventana correspondiente y se confirma. Se pueden utilizar los entornos Conda propios mediante `conda run`, tal como se muestra en el archivo de ejemplo. Para revisar resultados se selecciona `Abrir reporte/traza local` y se indica un archivo JSON, JSONL, CSV o texto existente (hasta 8 MiB). Promptfoo, DeepEval, Ragas, MLflow y TensorBoard son dependencias de los proyectos, no del núcleo de AXiZ.

En `gpu` se selecciona nvtop o nvidia-smi. Se observan únicamente los recursos locales visibles desde Fedora (en WSL, los que exponga el host); la GPU de un servidor remoto necesita telemetría independiente. Las interfaces web de MLflow/TensorBoard, si se utilizan, se inician manualmente en un puerto local protegido. No se abren puertos ni se exponen dashboards de AXiZ.

### APIs externas utilizadas por el visor

AXiZ es cliente de estas APIs; no implementa los endpoints. Se muestran en el orden de consulta típico. Los resultados dependen de la versión y capacidades del servidor.

| Motor | Método y ruta | Función técnica y funcional |
| --- | --- | --- |
| vLLM | `GET /health`, `GET /version` | Verificar disponibilidad y versión. |
| vLLM / compatible OpenAI | `GET /v1/models` | Identificar modelos disponibles. |
| vLLM | `GET /metrics` | Obtener series Prometheus para las muestras de inferencia. |
| vLLM / compatible OpenAI | `POST /v1/chat/completions` | Generar respuesta a un prompt tras confirmación. |
| vLLM / compatible OpenAI | `POST /v1/embeddings` | Consultar embeddings de un modelo compatible. |
| Ollama | `GET /api/version` | Verificar versión. |
| Ollama | `GET /api/tags`, `GET /api/ps` | Inventario de modelos y estado cargado. |
| Ollama | `POST /api/show` | Detalles del modelo seleccionado. |
| Ollama | `POST /api/chat` | Inferencia de conversación, sin streaming en el visor. |
| Ollama | `POST /api/embed` | Embeddings y verificación dimensional. |
| Hugging Face Hub | `GET /api/models`, `GET /api/datasets` | Búsqueda acotada de recursos por término. |
| Hugging Face Hub | `GET /api/models/{id}`, `GET /api/datasets/{id}` | Inspección del recurso seleccionado. |

Se utiliza HTTPS fuera de loopback, con validación de certificados. Las URLs no incluyen credenciales, query ni fragmento; el cliente no sigue redirecciones y limita las respuestas a 8 MiB. Si se declara `token_env`, se requiere el valor de esa variable para conectar. No se almacenan tokens o respuestas remotas de forma persistente desde el inspector.

## System

Se consulta el estado de los recursos de Fedora. En WSL corresponden a la máquina virtual, no al host Windows.

```bash
axiz system
```

Se abre btop para revisar CPU, memoria, swap, red, disco y procesos. Se identifica el proceso que consume recursos y se revisa su comando antes de realizar cualquier acción. Se utiliza la ventana `diagnostics` para seleccionar `Services`, `Journal (last 200)`, `Listening sockets`, `Disk usage`, `Disk explorer · ncdu (read-only)` o `Logs · lnav (select file)`. Las consultas a systemd requieren que esté habilitado.

Para contrastar la causa de consumo se pueden utilizar los comandos locales:

```bash
free -h
df -h
ss -ltn
ps -eo pid,comm,%cpu,%mem --sort=-%cpu | head -n 15
```

Se usa ncdu en modo lectura para investigar el directorio que ocupa espacio y lnav para leer el archivo de log seleccionado. En WSL, los sensores y la GPU del host pueden no estar visibles. Los recursos Docker y los pods se investigan en sus espacios específicos.
