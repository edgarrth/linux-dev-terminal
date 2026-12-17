# Alias y funciones de terminal gestionados por axiz-dev-terminal ($AXIZ_DIR/commands.zsh).
# Se cargan con aliases = true en user.toml. El prefijo identifica la herramienta (gt: Git,
# dk: Docker, kc: Kubernetes...). fd:al [texto] lista los alias disponibles.
# Rutas o datos personales no van aquí: se definen en ~/.zshrc, después del bloque de AXiZ.

##### SISTEMA Y TERMINAL

## Fedora
# Elimina archivos Zone.Identifier del directorio indicado o del actual.
alias fd:dzi='fd_delete_zone_identifiers'
# Descomprime un zip de Descargas en $WORKSPACE_DIR/<carpeta>/<nombre-del-zip-sin-versión>.
alias fd:uz='fd_unzip_workspace'
alias fd:ws='echo $WORKSPACE_DIR'
alias fd:ds='echo $DATASETS_PATH'

# Diagnóstico y administración del sistema.
alias fd:al='fd_aliases'
alias fd:rl='cat /etc/fedora-release'
alias fd:essh='mkdir -p -m 700 -- "$HOME/.ssh" && "${EDITOR:-vim}" "$HOME/.ssh/config"'
alias fd:ports='ss -lntup'
alias fd:disk='df -hT'
alias fd:doctor='fd_doctor'
alias fd:off='sudo shutdown -h now'

## Rutas compartidas: usa WIN_* cuando estén definidas.
alias wd:ws='printf "%s\n" "${WIN_WORKSPACE:-${WORKSPACE_DIR:-$HOME/Workspace}}"'
alias wd:dl='printf "%s\n" "${WIN_DOWNLOADS:-${XDG_DOWNLOAD_DIR:-$HOME/Downloads}}"'
alias wd:dt='printf "%s\n" "${WIN_DESKTOP:-${XDG_DESKTOP_DIR:-$HOME/Desktop}}"'

## WSL: integración con el explorador de Windows.
if [[ -n ${WSL_DISTRO_NAME:-} ]]; then
  alias fd:open='explorer.exe .'
  alias gt:ws='wslpath -w /usr/bin/git'
fi

## tmux
alias tm:up='tmux new -A -s'
alias tm:keys='tmux list-keys -T prefix'

##### DESARROLLO

## Git
# Revisión de cambios, ramas y árboles de trabajo.
alias gt:st='git status'
alias gt:df='git diff'
alias gt:df:st='git diff --staged'
alias gt:co='git checkout'
alias gt:cob='git checkout -b'
alias gt:wt:ls='git worktree list'

# Preparación de commits y sincronización con el remoto.
alias gt:ad='git add .'
alias gt:cm='git commit -m'
alias gt:pl='git pull'
alias gt:ps='git push'
alias gt:in='vim "$HOME/.gitignore_global"'

## Java
alias jv:v='java --version'
alias jv:al='jv_select_java'
alias jv:alc='sudo alternatives --config javac'

## Maven
# Diagnóstico del entorno y fases de compilación.
alias mv:vs='mvn --version'
alias mv:dr='mvn dependency:resolve'
alias mv:cn='mvn clean'
alias mv:cv='mvn clean validate'
alias mv:t='mvn test'
alias mv:pc='mvn package'
alias mv:vr='mvn verify'
alias mv:it='mvn install'
alias mv:ci='mvn clean install'

## Spring Boot
alias sb:run='mvn spring-boot:run'

##### CONTENEDORES Y KUBERNETES

## Docker
# Servicio y consulta de contenedores, imágenes, espacio y red.
alias dk='docker'
alias dk:up='sudo systemctl start docker'
alias dk:st='sudo systemctl status docker'
alias dk:dw='sudo systemctl stop docker'
alias dk:ps='docker ps'
alias dk:psa='docker ps -a'
alias dk:im='docker images'
alias dk:df='docker system df'
alias dk:inb='docker network inspect bridge --format="{{(index .IPAM.Config 0).Gateway}}"'

# Estado y logs del proyecto Compose del directorio actual.
alias dk:dc:ps='docker compose ps'
alias dk:dc:lg='docker compose logs --tail=100 -f'

# Construcción de imágenes y gestión de contenedores.
alias dk:b='dk_build'
alias dk:bd='docker build -t'
alias dk:stp='docker stop'
alias dk:rm='docker rm'
alias dk:rmi='docker rmi'

# Limpieza (dk-clean.sh). Las variantes :dry simulan la limpieza sin ejecutarla.
# wipe: Docker completo · clean: sistema y usuario · deep: ambas.
alias dk:wipe='bash "$AXIZ_DIR/dk-clean.sh" wipe'
alias dk:clean='bash "$AXIZ_DIR/dk-clean.sh" system'
alias dk:deep='bash "$AXIZ_DIR/dk-clean.sh" deep'
alias dk:deep:dry='DK_DRY_RUN=1 bash "$AXIZ_DIR/dk-clean.sh" deep'
# Las variantes :max incluyen las salidas de build ignoradas por Git en ~/Workspace,
# ~/.m2/repository, cachés de Gradle, módulos de Go, todo ~/.cache y temporales
# que llevan más de un minuto sin usarse.
alias dk:deep:max='DK_CLEAN_BUILD_OUTPUTS=1 DK_CLEAN_DEV_CACHES=1 DK_CACHE_KEEP= DK_TMP_MIN_AGE=1 DK_JOURNAL_LIMIT=10M DK_SHOW_USAGE=0 bash "$AXIZ_DIR/dk-clean.sh" deep'
alias dk:deep:max:dry='DK_DRY_RUN=1 DK_CLEAN_BUILD_OUTPUTS=1 DK_CLEAN_DEV_CACHES=1 DK_CACHE_KEEP= DK_TMP_MIN_AGE=1 DK_JOURNAL_LIMIT=10M DK_SHOW_USAGE=0 bash "$AXIZ_DIR/dk-clean.sh" deep'
alias dk:clean:max='DK_CLEAN_BUILD_OUTPUTS=1 DK_CLEAN_DEV_CACHES=1 DK_CACHE_KEEP= DK_TMP_MIN_AGE=1 DK_JOURNAL_LIMIT=10M DK_SHOW_USAGE=0 bash "$AXIZ_DIR/dk-clean.sh" system'

## Kubernetes
alias kc='kubectl'

# Contexto y namespace del clúster.
alias kc:c:cc='kubectl config current-context'
alias kc:c:gc='kubectl config get-contexts'
alias kc:c:vm='kubectl config view --minify'
alias kc:c:uc='kubectl config use-context'
alias kc:c:sc='kc_set_namespace'
alias kc:k3='kubectl config use-context k3d-local'
alias kc:mk='kubectl config use-context minikube'

# Consulta de cargas, configuración e infraestructura.
alias kc:g:pd='kubectl get pods'
alias kc:g:dp='kubectl get deployments'
alias kc:g:sv='kubectl get services'
alias kc:g:ev='kubectl get events --sort-by=.metadata.creationTimestamp'
alias kc:g:cm='kubectl get configmaps'
alias kc:g:sc='kubectl get secrets'
alias kc:g:sa='kubectl get serviceaccounts'
alias kc:g:crd='kubectl get crd'
alias kc:g:ns='kubectl get namespaces'
alias kc:g:nd='kubectl get nodes'

# Diagnóstico y acceso local.
# Usa kc:lg:pr pod/mi-pod para ver los logs de la instancia anterior.
# Usa kc:pf svc/mi-api 8080:8080 para reenviar un puerto a un servicio.
alias kc:dc='kubectl describe'
alias kc:lg='kubectl logs -f'
alias kc:lg:pr='kubectl logs --previous'
alias kc:rf='kubectl rollout status'
alias kc:ex='kc_exec'
alias kc:pf='kubectl port-forward'

# Compara, aplica, crea o elimina recursos definidos en manifiestos.
alias kc:diff='kubectl diff -f'
alias kc:a:f='kubectl apply -f'
alias kc:ct='kubectl create -f'
alias kc:dt='kubectl delete -f'

# Mantenimiento de nodos.
alias kc:cd='kc_cordon'
alias kc:ucd='kc_uncordon'
alias kc:rs:n='kc_restart_not_ready'
alias kc:restart-not-ready='kc_restart_not_ready'

## Helm
# Lista releases en todos los namespaces del contexto actual.
alias hm:ls='helm list -A'

## Minikube
alias mk='minikube'
alias mk:up='minikube start'
alias mk:dk='mk_docker_env'
alias mk:dk:off='mk_docker_env_unset'
alias mk:b='mk_build'
alias mk:i:ls='minikube image ls'
# Uso: mk:url <servicio>
alias mk:url='minikube service --url'
alias mk:tn='sudo minikube tunnel'

## k3d
alias k3:ls='k3d cluster list'
alias k3:up='k3d cluster start local'
alias k3:dw='k3d cluster stop local'

##### DATOS Y MENSAJERÍA LOCAL

alias pg:up='_axiz_compose Postgres up'
alias pg:dw='_axiz_compose Postgres down'
alias rd:up='_axiz_compose Redis up'
alias rd:dw='_axiz_compose Redis down'
alias mg:up='_axiz_compose Mongodb up'
alias mg:dw='_axiz_compose Mongodb down'
alias kk:up='_axiz_compose Kafka up'
alias kk:dw='_axiz_compose Kafka down'

## Kafka: herramientas de administración en $KAFKA_HOME/bin (por defecto ~/kafka).
alias kk:ls='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-topics.sh" --list --bootstrap-server localhost:9092'
alias kk:dc='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-topics.sh" --describe --bootstrap-server localhost:9092 --topic'
alias kk:ct='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-topics.sh" --create --bootstrap-server localhost:9092'
alias kk:al='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-topics.sh" --alter --bootstrap-server localhost:9092 --topic'
alias kk:dl='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-topics.sh" --delete --bootstrap-server localhost:9092 --topic'

# Producción, consumo y grupos. kk:ro aplica el reinicio de offsets al inicio.
alias kk:pd='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-console-producer.sh" --bootstrap-server localhost:9092 --topic'
alias kk:cs='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-console-consumer.sh" --bootstrap-server localhost:9092 --from-beginning --topic'
alias kk:cg='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-console-consumer.sh" --bootstrap-server localhost:9092 --group'
alias kk:lg='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-consumer-groups.sh" --bootstrap-server localhost:9092 --list'
alias kk:dg='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-consumer-groups.sh" --bootstrap-server localhost:9092 --describe --group'
alias kk:dl:g='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-consumer-groups.sh" --bootstrap-server localhost:9092 --delete --group'
alias kk:ro='"${KAFKA_HOME:-$HOME/kafka}/bin/kafka-consumer-groups.sh" --bootstrap-server localhost:9092 --reset-offsets --to-earliest --execute --group'

##### NUBE, INFRAESTRUCTURA Y CREDENCIALES

## AWS
# Muestra la cuenta y la identidad de las credenciales efectivas de AWS CLI.
alias aws:who='aws sts get-caller-identity'

## Terraform
alias tf='terraform'
alias tf:in='terraform init'
alias tf:pn='terraform plan'
alias tf:op='terraform output'
# Aplica cambios o destruye recursos sin pedir confirmación.
alias tf:ap='terraform apply -auto-approve'
alias tf:dt='terraform destroy -auto-approve'

## Password Store
alias ps:ls='pass ls'
alias ps:sh='pass show'
alias ps:is='pass insert'
alias ps:ed='pass edit'
alias ps:gr='pass generate'
alias ps:rm='pass rm'

##### PYTHON Y MODELOS LOCALES

## Python y Conda
alias py='python'
alias cd:ls='conda env list'
alias cd:if='conda info --envs'
alias cd:ev='printf "%s\n" "${CONDA_ENVS:-${CONDA_PREFIX:+$CONDA_PREFIX/bin}}"'
alias cd:at='conda activate'
alias cd:dt='conda deactivate'
alias cd:ct='conda create -n'
alias cd:rm='conda remove -n'

## Jupyter
# JupyterLab se inicia desde Conda base sin abrir un navegador.
alias jp:lab='conda run --no-capture-output -n base jupyter lab --no-browser'
alias jp:lk='jupyter kernelspec list'
alias jp:ck='jp_create_kernel'
alias jp:ck:env='jp_create_conda_kernel'

## TensorFlow y GPU
alias ts:pd='python3 -c "import tensorflow as tf; print(tf.config.list_physical_devices('\''GPU'\''))"'
alias ts:lgpu='nvidia-smi'

## Ollama
# Servicio local, modelos y actualización.
alias ol:up='sudo systemctl start ollama'
alias ol:st='sudo systemctl status ollama'
alias ol:dw='sudo systemctl stop ollama'
alias ol:ls='ollama list'
alias ol:ps='ollama ps'
alias ol:rn='ollama run'
alias ol:stp='ollama stop'
alias ol:update='curl -fsSL https://ollama.com/install.sh | sh'

##### ASISTENTES DE DESARROLLO

# :rs retoma una sesión elegida. :rs:lt continúa la última del directorio actual.
# Usa :rc para habilitar el control desde otro dispositivo.

## Codex
alias cx:rs='codex resume'
alias cx:rs:lt='codex resume --last'
alias cx:rc='codex remote-control'
alias cx:ro='codex --sandbox read-only --ask-for-approval never'
alias cx:rv='codex review --uncommitted'

## Claude Code
alias cl:rs='claude --resume'
alias cl:rs:lt='claude --continue'
alias cl:rc='claude --remote-control'
alias cl:pn='claude --permission-mode plan'
alias cl:wt='claude --worktree'

## Antigravity
# Para ag:rs indica el ID de la conversación.
alias ag:rs='agy --conversation'
alias ag:rs:lt='agy --continue'
alias ag:rc='agy --remote-control'
alias ag:pn='agy --mode=plan'
alias ag:md='agy models'

##### FUNCIONES
# Las que cambian la shell actual (variables, directorio) deben ser funciones; el resto
# son atajos con validación de argumentos.

_axiz_compose() (
  cd -- "$HOME/Apps/$1" || return
  shift
  docker compose --env-file "$AXIZ_DIR/compose/.env" --file axiz-compose.yml "$@"
)

fd_aliases() {
  if [[ -z ${1:-} ]]; then
    alias
  else
    alias | grep -i -- "$1"
  fi
}

fd_delete_zone_identifiers() {
  local root=${1:-.}
  if [[ ! -d $root ]]; then
    print -u2 "No existe el directorio: $root"
    return 1
  fi
  find "$root" -type f -name '*:Zone.Identifier' -print -delete
}

fd_doctor() {
  local tool
  local -a entries=(${(s.:.)PATH})
  for tool in java javac mvn python pip node npm conda jupyter docker kubectl codex claude agy; do
    if (( $+functions[$tool] )); then
      printf '%-10s %s\n' "$tool" 'función de Zsh'
    elif (( $+commands[$tool] )); then
      printf '%-10s %s\n' "$tool" "$commands[$tool]"
    else
      printf '%-10s %s\n' "$tool" 'fuera del PATH'
    fi
  done
  printf 'JAVA_HOME  %s\n' "${JAVA_HOME:-sin definir}"
  printf 'Entradas duplicadas en PATH: %d\n' $(( ${#entries} - ${#${(u)entries}} ))
}

# Descomprime un zip en $WORKSPACE_DIR/<carpeta>/<nombre> y entra en la carpeta.
# Uso: fd:uz <zip> <carpeta> [nombre]
#   zip      nombre en la carpeta de descargas (con o sin .zip) o una ruta. La carpeta de
#            descargas es $WIN_DOWNLOADS, $XDG_DOWNLOAD_DIR o ~/Downloads, en ese orden.
#   nombre   por defecto, el del zip sin versión ni sufijo de copia:
#            agent-skills-v1.21.0.zip -> agent-skills.
# Si el zip trae una sola carpeta raíz, se usa su contenido. Si el proyecto ya existe, se
# borra lo visible de su primer nivel y se conservan las entradas ocultas (.git, .idea...);
# las ocultas del zip sobrescriben a las locales, salvo .git, que nunca se copia.
fd_unzip_workspace() {
  if (( $# < 2 || $# > 3 )); then
    print -u2 'Uso: fd:uz <zip> <carpeta> [nombre]'
    return 2
  fi
  local zip=$1 folder=$2 name=${3:-}
  local downloads=${WIN_DOWNLOADS:-${XDG_DOWNLOAD_DIR:-$HOME/Downloads}}
  local workspace=${WORKSPACE_DIR:-$HOME/Workspace}
  [[ $zip == *.zip ]] || zip=$zip.zip
  [[ $zip == */* ]] || zip=$downloads/$zip
  if [[ ! -f $zip ]]; then
    print -u2 "No existe el archivo: $zip"
    return 1
  fi
  if [[ -z $name ]]; then
    name=$(sed -E 's/ \([0-9]+\)$//; s/-v?[0-9]+(\.[0-9]+)+.*$//' <<<"${zip:t:r}")
  fi
  if [[ -z $name || $name == */* || $name == . || $name == .. ]]; then
    print -u2 "Nombre de carpeta no válido: $name"
    return 1
  fi
  if [[ -z $folder || $folder == /* || /$folder/ == */../* || /$folder/ == */./* ]]; then
    print -u2 "Carpeta no válida: $folder"
    return 1
  fi

  local parent=$workspace/$folder staging src rc=0
  local target=$parent/$name
  mkdir -p -- "$parent" || return
  staging=$(mktemp -d "$parent/.fd-unzip.XXXXXX") || return
  if ! unzip -q -o -- "$zip" -d "$staging"; then
    rm -rf -- "$staging"
    print -u2 "No se pudo descomprimir: $zip"
    return 1
  fi
  local -a entries=("$staging"/*(ND))
  if (( ${#entries} == 0 )); then
    rm -rf -- "$staging"
    print -u2 "El zip está vacío: $zip"
    return 1
  fi
  src=$staging
  (( ${#entries} == 1 )) && [[ -d ${entries[1]} ]] && src=${entries[1]}
  # El historial local manda: un .git dentro del zip nunca reemplaza al existente.
  rm -rf -- "$src/.git"
  if [[ -d $target ]]; then
    find "$target" -mindepth 1 -maxdepth 1 ! -name '.*' -exec rm -rf -- {} + || rc=$?
  fi
  if (( rc == 0 )); then
    mkdir -p -- "$target" && cp -a -- "$src/." "$target/"
    rc=$?
  fi
  rm -rf -- "$staging"
  (( rc == 0 )) || return $rc
  print "Descomprimido en $target"
  cd -- "$target"
}

# Elige la alternativa de Java del sistema y actualiza JAVA_HOME en la shell actual.
jv_select_java() {
  local executable
  sudo alternatives --config java || return
  executable=$(readlink -f /usr/bin/java)
  if [[ $executable != */bin/java || ! -x $executable ]]; then
    print -u2 'No se pudo resolver el JAVA_HOME de la alternativa de Java seleccionada.'
    return 1
  fi
  export JAVA_HOME=${executable%/bin/java}
  print "JAVA_HOME=$JAVA_HOME"
}

dk_build() {
  if [[ -z ${1:-} ]]; then
    print -u2 'Uso: dk:b <imagen:tag> [Dockerfile] [contexto]'
    return 2
  fi
  docker build -t "$1" -f "${2:-Dockerfile}" "${3:-.}"
}

kc_set_namespace() {
  if [[ -z ${1:-} ]]; then
    print -u2 'Uso: kc:c:sc <namespace>'
    return 2
  fi
  kubectl config set-context --current --namespace="$1"
}

# Uso: kc:ex <pod> [comando ...]; sin comando abre /bin/sh.
kc_exec() {
  if [[ -z ${1:-} ]]; then
    print -u2 'Uso: kc:ex <pod> [comando ...]'
    return 2
  fi
  local pod=$1
  shift
  (( $# )) || set -- /bin/sh
  kubectl exec -it "$pod" -- "$@"
}

# Marca (cordon) o desmarca (uncordon) los nodos que tienen un label.
_kc_cordon() {
  local action=$1 usage=$2 label=${3:-} nodes
  if [[ -z $label ]]; then
    print -u2 "Uso: $usage <label=value>"
    return 2
  fi
  nodes=$(kubectl get nodes -l "$label" -o name) || return
  if [[ -z $nodes ]]; then
    print "No se encontraron nodos con el label $label."
    return 0
  fi
  kubectl "$action" ${(f)nodes}
}
kc_cordon() { _kc_cordon cordon kc:cd "$@"; }
kc_uncordon() { _kc_cordon uncordon kc:ucd "$@"; }

# Reinicia los contenedores de los nodos NotReady (clústeres locales k3d o kind).
kc_restart_not_ready() {
  local nodes
  nodes=$(kubectl get nodes --no-headers | awk '$2 ~ /NotReady/ {print $1}') || return
  if [[ -z $nodes ]]; then
    print 'No hay nodos en estado NotReady.'
    return 0
  fi
  print 'Reiniciando contenedores de nodos:'
  printf '  - %s\n' ${(f)nodes}
  docker restart ${(f)nodes}
}

mk_build() {
  if [[ -z ${1:-} ]]; then
    print -u2 'Uso: mk:b <imagen:tag> [Dockerfile] [contexto]'
    return 2
  fi
  minikube image build -t "$1" -f "${2:-Dockerfile}" "${3:-.}"
}

# Apunta la CLI de Docker de esta shell al daemon de Minikube (mk:dk:off lo revierte).
mk_docker_env() {
  local profile=${1:-minikube} environment
  environment=$(minikube -p "$profile" docker-env --shell zsh) || return
  eval "$environment"
  print "Docker CLI configurado para el perfil Minikube: $profile"
}

mk_docker_env_unset() {
  local environment
  environment=$(minikube docker-env --shell zsh --unset) || return
  eval "$environment" || return
  print 'Variables de Docker configuradas por Minikube retiradas.'
}

jp_create_kernel() {
  if [[ -z ${1:-} ]]; then
    print -u2 'Uso: jp:ck <nombre> [nombre visible]'
    return 2
  fi
  python -m ipykernel install --user --name="$1" --display-name="${2:-$1}"
}

jp_create_conda_kernel() {
  if [[ -z ${1:-} || $# -gt 2 ]]; then
    print -u2 'Uso: jp:ck:env <entorno Conda> [nombre visible]'
    return 2
  fi
  conda run --no-capture-output --name "$1" \
    python -m ipykernel install --user --name="$1" --display-name="${2:-$1}"
}
