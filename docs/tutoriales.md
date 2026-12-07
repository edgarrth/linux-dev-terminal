# Tutoriales por tecnología

Flujos de trabajo en el workspace Developer para repositorios existentes. Requieren haber instalado AXiZ y ejecutado `axiz ide setup` (ver [README](../README.md)); los detalles de cada workspace están en [workspaces.md](workspaces.md).

Los siguientes tutoriales se aplican a repositorios existentes. Los nombres de proyectos, módulos, funciones, archivos y tareas son referencias de un entorno de desarrollo; no forman parte del código de AXiZ. Los comandos de construcción se ejecutan en un subshell situado en la raíz del proyecto de destino, sin cambiar la raíz de AXiZ en la shell que los invoca. Desde la ventana `runtime` o `tests` se utilizan los mismos comandos directamente, porque su directorio ya es el del proyecto.

## Microservices: Java y Spring Boot

Se requiere un JDK compatible y Maven o Gradle según el repositorio. Se abre el servicio, se utiliza el árbol de archivos para localizar la clase principal y se consulta `Espacio c s` para navegar por sus métodos. Se revisan errores LSP antes de ejecutar.

```bash
project="$HOME/projects/payments-java"
axiz dev "$project" --conda none
(cd "$project" && ./mvnw test)
(cd "$project" && ./mvnw spring-boot:run)
```

Se utiliza `mvn test` si no existe Maven Wrapper pero Maven está instalado. En un proyecto Gradle se utilizan, según sus tareas, `./gradlew test` y `./gradlew bootRun`. En Neovim se revisan los adaptadores DAP para iniciar una sesión de depuración cuando estén configurados. Se abre Codex con F1 para implementar el cambio, se guarda la clase y se revisan los archivos modificados con F6. La aplicación se detiene con `Ctrl+C` en su terminal de ejecución.

## Microservices: Python y FastAPI

Se utiliza el entorno Conda registrado y el intérprete asociado a Neovim. El módulo ASGI del comando de ejemplo debe coincidir con el del servicio real.

```bash
project="$HOME/projects/payments-api"
axiz dev "$project" --conda payments-env
(cd "$project" && conda run --no-capture-output -n payments-env python -m pytest)
(cd "$project" && conda run --no-capture-output -n payments-env ruff check .)
(cd "$project" && conda run --no-capture-output -n payments-env python -m uvicorn src.main:app --reload)
```

Se valida la implementación de Codex con las pruebas y se consulta el endpoint real mediante Integrations. Si se requiere almacenamiento local, se abre `database` y se selecciona la conexión. Se detiene Uvicorn con `Ctrl+C`. Los paquetes de FastAPI, pytest y Ruff deben existir en el entorno del proyecto.

## Microservices: Node.js, TypeScript y .NET

Se abre el proyecto con sus runtimes compatibles. Se respetan los scripts de `package.json` o del archivo `.csproj`, sin instalar runtimes globalmente desde AXiZ.

```bash
project="$HOME/projects/merchant-api"
axiz dev "$project" --conda none
(cd "$project" && npm run)
(cd "$project" && npm test)
```

Para un proyecto .NET se utiliza otro directorio y las tareas `dotnet build` y `dotnet test` cuando corresponda. Se registra el comando de ejecución en `tasks.runtime` del override si no existe una detección nativa. Se revisa el resultado en `tests`, y el código y las configuraciones en Neovim.

## Serverless: AWS Lambda

Se requiere AWS SAM CLI y, para emulación local de SAM, un Docker daemon autorizado. Se editan el handler, `template.yaml` y los eventos de prueba. La ejecución local no impone una estrategia de despliegue por contenedor en AWS.

```bash
project="$HOME/projects/credit-lambda"
axiz dev "$project" --conda credit-lambda
(cd "$project" && sam validate)
(cd "$project" && sam build)
(cd "$project" && sam local invoke CreditFunction --event events/request.json)
```

`CreditFunction` y `events/request.json` se sustituyen por los identificadores definidos en el template. Si el proyecto expone API Gateway, se puede ejecutar `sam local start-api` y probar sus rutas reales desde Integrations. Se inspeccionan el resultado del handler, las excepciones y los logs. Se utiliza `axiz cloud` para revisar la configuración y observabilidad de una Lambda ya desplegada. No se ejecutan `sam deploy` ni invocaciones remotas automáticamente.

## Serverless: Azure Functions

Se requiere Azure Functions Core Tools y el runtime del proyecto. Cuando se utilice Azurite u otros emuladores, deben estar configurados previamente según el proyecto.

```bash
project="$HOME/projects/merchant-functions"
axiz dev "$project" --conda none
(cd "$project" && func start)
```

Se consulta la lista de rutas que imprime Functions Core Tools y se prueba la función correspondiente desde Integrations. Se detiene el host con `Ctrl+C`. Para funciones Python se selecciona el entorno Conda apropiado en lugar de `none`. El explorador Cloud de AXiZ está especializado en AWS; Azure CLI se utiliza de forma manual si está instalada.

## Angular

Se requiere la versión Node compatible con el `angular.json` y `package.json`. Se selecciona el perfil Angular, se abre un componente `.ts`, su template `.html` y estilos `.scss` desde Neo-tree. Los diagnósticos de TypeScript y Angular se verifican con LSP.

```bash
project="$HOME/projects/merchant-ui"
axiz dev "$project" --conda none
(cd "$project" && npm ci)
(cd "$project" && npm test)
(cd "$project" && npm start)
```

`npm ci` presupone un lockfile compatible y descarga las dependencias del proyecto. Se utilizan los scripts reales si el repositorio emplea otro gestor. Se abre en el navegador el URL local mostrado por el servidor Angular; no se presupone un puerto fijo. Se detiene con `Ctrl+C` y se revisan los cambios de frontend en LazyGit. Los perfiles se combinan si el repositorio contiene también un backend.

## Data Engineering

Se requiere el entorno Conda del pipeline, con las librerías de Spark, Polars, dbt o SQL que corresponda. Se abre el código Python, los manifiestos YAML y las consultas SQL. Se evita utilizar credenciales de producción en las tareas de prueba.

```bash
project="$HOME/projects/datalake-pipeline"
axiz dev "$project" --conda datalake
(cd "$project" && conda run --no-capture-output -n datalake python -m pytest)
# En un proyecto dbt con perfiles de laboratorio configurados:
(cd "$project" && conda run --no-capture-output -n datalake dbt compile)
```

Se registra el comando del pipeline de laboratorio en `tasks.runtime` o se utiliza el `Taskfile.yml` existente. Se inspeccionan los resultados y esquemas con Databases; si el pipeline está desplegado en Glue, se consulta su configuración en Cloud. Las validaciones del proyecto se ejecutan antes de cualquier carga de datos. No se crean tablas, buckets ni datasets de forma automática.

## Data Science

Se selecciona el entorno que contiene Jupyter, las dependencias científicas y los kernels requeridos. Se editan scripts Python y configuraciones en Neovim. Los notebooks se abren con su interfaz nativa cuando no existe un plugin específico.

```bash
project="$HOME/projects/risk-model"
axiz dev "$project" --conda risk-model
(cd "$project" && conda run --no-capture-output -n risk-model python -m pytest)
(cd "$project" && conda run --no-capture-output -n risk-model jupyter lab --ip=127.0.0.1)
```

Se utiliza el enlace autenticado que imprime JupyterLab en una sesión local; no se publica en Git ni se deshabilita su autenticación. Se pueden registrar las tareas de entrenamiento y utilizar MLflow/TensorBoard desde sus herramientas nativas. Se consulta la GPU mediante AI Engineering cuando esté disponible. El entrenamiento y la preparación de datasets quedan bajo control del proyecto.

## AI Agents

Se selecciona el entorno Python con las dependencias de LangGraph, AgentCore, SDK de agentes u otro framework del proyecto. Se inspeccionan los flujos, herramientas y contratos de entrada/salida. Se utiliza Codex para cambios en el código, no como sustituto del agente de negocio que se está implementando.

```bash
project="$HOME/projects/credit-agent"
axiz dev "$project" --conda credit-agent
(cd "$project" && conda run --no-capture-output -n credit-agent python -m pytest)
axiz ia "$project"
```

En IA se selecciona un servidor de modelos configurado, se prueban entradas no sensibles y se revisan métricas disponibles. Las ventanas `agents`, `evals` y `training` ofrecen las tareas registradas en `connections.toml`; por ejemplo, un pipeline Promptfoo, DeepEval o Ragas del proyecto. Se abren los reportes reales generados por esas tareas. No se sintetizan métricas de evaluación ni se llama automáticamente a proveedores externos.

## Infrastructure

Se requiere Terraform/OpenTofu, las credenciales autorizadas y los clientes del proveedor. Se editan los archivos `.tf`, manifiestos Kubernetes y charts Helm en Neovim y se revisan las modificaciones con LazyGit.

```bash
project="$HOME/projects/aws-infrastructure"
axiz dev "$project" --conda none
(cd "$project" && terraform fmt -check -recursive)
(cd "$project" && terraform validate)
```

La validación requiere que los plugins y módulos estén inicializados; se realiza `terraform init` únicamente según la configuración revisada del proyecto. Un plan se ejecuta de forma explícita tras verificar cuenta, región, backend y workspace. No se ejecuta `apply`. Cloud permite investigar la infraestructura AWS existente, y Kubernetes los workloads desplegados. Azure se opera con sus herramientas nativas si están disponibles.

## Perfil personalizado

Se registra en `developer.local.json` un nombre de perfil, los patrones de archivos que lo detectan y los lenguajes que se habilitan. Para un proyecto concreto se indican `profiles`, `languages` y, cuando corresponda, `conda`, `editor` y `tasks`. Se cierra la sesión existente después de guardar el trabajo y se vuelve a abrir para aplicar cambios de configuración. Las listas permiten retirar lenguajes o incorporar otros ya soportados por la configuración del editor. No se modifican las definiciones globales de otros proyectos.
