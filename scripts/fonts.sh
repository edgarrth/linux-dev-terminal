# shellcheck shell=bash
# JetBrainsMono Nerd Font Mono en ~/.local/share/fonts (los iconos del prompt y de las TUIs).
install_fonts() {
  info 'Preparando JetBrainsMono Nerd Font Mono...'
  mkdir -p -- "$AX_FONTS"
  local marker=$AX_FONTS/.version archive=$AX_TEMP/JetBrainsMono.tar.xz name
  local -a names=(JetBrainsMonoNerdFontMono-{Regular,Bold,Italic,BoldItalic}.ttf)
  if [[ -f $marker && $(<"$marker") == "$AX_NERD_FONTS_VERSION" ]]; then
    AX_FONTS_READY=1
    for name in "${names[@]}"; do
      [[ -s $AX_FONTS/$name ]] || AX_FONTS_READY=0
    done
  fi
  if [[ $AX_FONTS_READY -eq 0 ]]; then
    # El .tar.xz es mucho menor que el ZIP de toda la familia.
    if ! fetch "https://github.com/ryanoasis/nerd-fonts/releases/download/$AX_NERD_FONTS_VERSION/JetBrainsMono.tar.xz" "$archive" ||
      ! verify_sha256 "$AX_NERD_FONTS_SHA" "$archive"; then
      warn 'No se pudo descargar o verificar la fuente. Vuelve a ejecutar el instalador para reintentarlo.'
    elif /usr/bin/python3 "$AX_ROOT/scripts/extract_fonts.py" "$archive" "$AX_FONTS" "$AX_BACKUP"; then
      printf '%s\n' "$AX_NERD_FONTS_VERSION" >"$marker"
      AX_FONTS_READY=1
    else
      warn 'No se pudo extraer la fuente. El prompt funciona; los iconos necesitan una Nerd Font.'
    fi
  fi
  if [[ $AX_FONTS_READY -eq 1 ]]; then
    AX_FONT_STATUS="instalada en $AX_FONTS"
    fc-cache -f "$AX_FONTS" || warn 'No se pudo actualizar la cache de fuentes.'
  else
    AX_FONT_STATUS='descarga pendiente'
  fi
}
