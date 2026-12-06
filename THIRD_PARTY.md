# Componentes de terceros

Este repositorio no distribuye fuentes TTF, binarios ni paquetes de terceros. Los descarga de sus fuentes originales o usa DNF. La licencia MIT del repositorio no reemplaza las licencias de esas dependencias.

- [Starship](https://github.com/starship/starship), [release v1.27.0 y SHA-256](https://github.com/starship/starship/releases/expanded_assets/v1.27.0).
- [Nerd Fonts / JetBrains Mono](https://github.com/ryanoasis/nerd-fonts), [release v3.5.1 y SHA-256](https://github.com/ryanoasis/nerd-fonts/releases/expanded_assets/v3.5.1). Consulta las licencias originales de JetBrains Mono y Nerd Fonts, incluidas en su distribución.
- [Catppuccin](https://github.com/catppuccin/catppuccin) y [Windows Terminal port](https://github.com/catppuccin/windows-terminal): paleta Mocha e inspiración del diseño. Créditos a sus autores; consulta sus licencias originales.
- [Fedora packages](https://packages.fedoraproject.org/): Zsh, zsh-autosuggestions, zsh-syntax-highlighting, eza, bat, fzf, zoxide, ripgrep, fd y dependencias.
- [Microsoft Windows Terminal](https://learn.microsoft.com/windows/terminal/json-fragment-extensions): mecanismo de fragmentos de perfil; se requiere una instalación existente de Windows Terminal.

La imagen `assets/preview.png` es una ilustración generada, no una captura de una instalación real.

## Dependencias y fuentes añadidas en v1.1.0

- [LazyGit v0.67.0, assets y SHA-256](https://github.com/jesseduffield/lazygit/releases/expanded_assets/v0.67.0).
- [Lazydocker v0.25.2, assets y SHA-256](https://github.com/jesseduffield/lazydocker/releases/expanded_assets/v0.25.2).
- [Yazi v26.9.1, assets y SHA-256](https://github.com/sxyazi/yazi/releases/expanded_assets/v26.9.1).
- [Fastfetch](https://github.com/fastfetch-cli/fastfetch/wiki/Configuration), [tmux](https://github.com/tmux/tmux/wiki/Getting-Started), [btop](https://github.com/aristocratos/btop), [Atuin](https://docs.atuin.sh/18.22/configuration/config/), [Neovim](https://neovim.io), [direnv](https://direnv.net), [K9s](https://k9scli.io), [Git Delta](https://github.com/dandavison/delta), [fzf](https://github.com/junegunn/fzf) y las restantes dependencias DNF. Consulta sus licencias en sus repositorios oficiales y en los paquetes RPM instalados.
- Las variantes Axiz Dark y Tokyo Night son adaptaciones cromáticas del proyecto, no distribuciones completas de temas externos. La paleta Tokyo Night está inspirada en [Tokyo Night](https://github.com/folke/tokyonight.nvim).

Los assets externos se descargan en instalación; no se incluyen ejecutables ni archivos de fuentes en este repositorio. Los hashes de los fallbacks son los publicados por GitHub en los assets de las releases indicadas, no una firma criptográfica del editor. Las dependencias RPM se validan conforme a la configuración de firmas de DNF del sistema.

Consulta `BRANDING.md` para la exclusión de las marcas de la licencia del código.
