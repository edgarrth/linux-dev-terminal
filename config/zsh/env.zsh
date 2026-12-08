# Variables y entornos de desarrollo gestionados por axiz-dev-terminal ($AXIZ_DIR/env.zsh).
# Solo valores genéricos: se respeta cualquier valor que ya exista. Las rutas personales
# (unidades de Windows, entornos Conda concretos) se definen en ~/.zshrc.

[[ -d $HOME/bin ]] && path=("$HOME/bin" $path)

export WORKSPACE_DIR=${WORKSPACE_DIR:-$HOME/Workspace}
export DATASETS_PATH=${DATASETS_PATH:-$HOME/Datasets}
export K3D_FIX_DNS=${K3D_FIX_DNS:-1}
export EDITOR=${EDITOR:-nvim}
export VISUAL=${VISUAL:-$EDITOR}

# Sigue la alternativa de Java de Fedora y respeta un JDK elegido por el llamador.
if [[ -z ${JAVA_HOME:-} && -x /usr/bin/java ]]; then
  _axiz_java=$(readlink -f /usr/bin/java)
  [[ $_axiz_java == */bin/java ]] && export JAVA_HOME=${_axiz_java%/bin/java}
  unset _axiz_java
fi

# nvm y Conda, si están instalados y ~/.zshrc no los cargó antes.
export NVM_DIR=${NVM_DIR:-$HOME/.nvm}
if (( ! $+functions[nvm] )) && [[ -s $NVM_DIR/nvm.sh ]]; then
  source "$NVM_DIR/nvm.sh"
fi
if (( ! $+functions[conda] )); then
  for _axiz_conda in "$HOME/anaconda3" "$HOME/miniconda3" "$HOME/miniforge3"; do
    if [[ -r $_axiz_conda/etc/profile.d/conda.sh ]]; then
      source "$_axiz_conda/etc/profile.d/conda.sh"
      break
    fi
  done
  unset _axiz_conda
fi
