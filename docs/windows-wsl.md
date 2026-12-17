# Integración con Windows (solo WSL)

AXiZ funciona igual en Fedora nativo y en Fedora sobre WSL2 (Fedora WSL oficial, Fedora Remix for WSL u otra imagen). Este documento reúne lo que **solo aplica en WSL**. En Fedora nativo nada de esto se ejecuta.

## Qué hace el instalador en WSL

`install.sh` detecta WSL (por `WSL_DISTRO_NAME` o la interoperabilidad de Windows) y además:

1. Instala **JetBrainsMono Nerd Font Mono** para tu usuario de Windows, sin permisos de administrador, con `config/windows/install-font.ps1`.
2. Crea el perfil **Axiz Dev (nombre de la distribución)** en Windows Terminal si falta su fragmento. Al reinstalar, conserva el fragmento existente y deja la plantilla actual en el respaldo. El archivo `settings.json` y el perfil predeterminado se conservan. [Fragmentos JSON de Windows Terminal](https://learn.microsoft.com/windows/terminal/json-fragment-extensions)
3. Registra los esquemas de color de los tres temas (`Axiz Dark`, `Catppuccin Mocha`, `Tokyo Night`).

Requiere la interoperabilidad de WSL con Windows (`powershell.exe` accesible) y `wslpath`. Con `--skip-windows` no se modifica Windows: el fragmento queda en el respaldo para aplicarlo a mano.

## Primera apertura

Abre Windows Terminal y selecciona **Axiz Dev (…)**. Para usarlo por defecto: **Configuración → Inicio → Perfil predeterminado**. Si la pestaña de Fedora ya estaba abierta, basta con ejecutar `zsh` o abrir una pestaña nueva; no es necesario reiniciar WSL.

Al cambiar de tema con `axiz theme`, selecciona el esquema equivalente en el perfil de Windows Terminal para que los colores de la ventana coincidan.

## Aplicación manual

Si la automatización no se completó, el instalador indica la carpeta de respaldo, cuyo `LEEME.txt` contiene los pasos exactos:

- **Fuente:** abre la carpeta de fuentes con `explorer.exe "$(wslpath -w ~/.local/share/fonts/axiz-dev-terminal)"` y elige **Instalar** en los cuatro `.ttf`.
- **Perfil:** copia `windows-terminal-fragment.json` del respaldo en `%LOCALAPPDATA%\Microsoft\Windows Terminal\Fragments\FedoraWslDev\`. Si `WSL_DISTRO_NAME` no estaba definido, ajusta `--distribution` con el nombre que muestra `wsl.exe --list --quiet`.

El rollback (`bash uninstall.sh`) retira el fragmento usando `windows-bridge-result.json`. La fuente de Windows se conserva y se administra en **Configuración → Personalización → Fuentes**.

## Diferencias de comportamiento en WSL

| Tema | Comportamiento |
| --- | --- |
| Atajos Alt+0…8 | Son widgets de Zsh. Si Windows Terminal los intercepta, usa el comando (`axiz dev`…) o el menú `axiz`. |
| Sesiones tmux | Sobreviven a cerrar la pestaña, pero `wsl --shutdown` o apagar Windows detienen todos los procesos. |
| Docker | Funciona con Docker Desktop (integración WSL activada) o con Docker Engine dentro de Fedora. |
| GPU y sensores | `nvtop`/`nvidia-smi` solo ven lo que WSL expone del host; los sensores de hardware pueden no estar visibles. |
| System | btop y las consultas locales muestran la máquina virtual de WSL, no el host Windows. systemd debe estar habilitado en WSL para `Services` y `Journal`. |
| Navegador | Las URLs locales (Angular, JupyterLab, MLflow) se abren en el navegador de Windows. |

## Problemas frecuentes

| Síntoma | Comprobación |
| --- | --- |
| Iconos incorrectos | Selecciona **JetBrainsMono Nerd Font Mono** en el perfil de Windows Terminal y reinicia la aplicación. |
| No aparece el perfil Axiz Dev | Revisa `windows-bridge-result.json` en el respaldo y aplica el fragmento a mano (ver arriba). |
| "PowerShell no es accesible" | Comprueba que la interoperabilidad de WSL esté activa (`[interop] enabled=true` en `/etc/wsl.conf`). |
