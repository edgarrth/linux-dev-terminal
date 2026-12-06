# Changelog

## [1.1.0] - 2026-12-06

### Added
- Branding AXiZ (logo Braille/ANSI basado en el original), Fastfetch, CLI `axiz` y menú fzf.
- Workspaces tmux Standard/Developer/Cloud/Operations/Workspace, con sesiones por modo/proyecto y adaptación a terminal pequeña.
- Tres temas coordinados: Catppuccin Mocha, Axiz Dark y Tokyo Night. Tres esquemas Windows en el mismo fragmento existente.
- Atuin local sin auto-sync ni comprobación de actualización, direnv opt-in y reserva de Ctrl+R.
- LazyGit, btop, Yazi, Neovim, K9s, Lazydocker, Delta y demás CLI de productividad; opciones `--minimal` y `--with-cloud`.
- Fallbacks de LazyGit, Lazydocker y Yazi desde releases oficiales, SHA-256 fijado, extracción restringida y respaldo en manifiesto.
- Alerta de producción basada en nombres de perfiles/contextos, no un control de seguridad.
- Pruebas unitarias adicionales, smoke tmux real para CI, documentación de uso, privacidad, compatibilidad y branding.

### Changed
- Nombre del producto a Axiz Dev Terminal. Se conservan el namespace de datos, respaldos y GUID de Windows de v1.0.0 para migración.
- Instalador autocontenido `axiz-dev-terminal-v1.1.0.sh`; código modular y recursos persistentes independientes de la copia temporal.
- Prompt con segmentos independientes y salida de errores. Se mantienen las versiones fijadas de Starship y Nerd Fonts de v1.0.0.
- El perfil de Windows queda al 96 % de opacidad.

### Known limitations
- Aceptación completa en WSL y Windows pendiente; los conceptos visuales no son capturas reales.
- Extras sujetos a disponibilidad DNF/upstream; soporte GPU/sensores y previsualización gráfica sujeto a WSL/terminal.
- La alerta PROD es heurística. K9s/Lazydocker no se conectan automáticamente salvo solicitud explícita `--live` en sesiones nuevas.

## 1.0.0

- Refactorización modular del instalador original Fedora WSL Dev Terminal.
- Configuraciones independientes de Zsh, alias, Starship y Windows Terminal.
- Descargas fijadas por versión y SHA-256 para Starship y JetBrainsMono Nerd Font.
- Restauración conservadora de archivos, shell y perfil registrado, con respaldos por instalación.
- Pruebas, documentación y workflows CI/Release para construir un instalador único reproducible.
