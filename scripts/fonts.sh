# shellcheck shell=bash
install_fonts() {
info 'Descargando JetBrainsMono Nerd Font Mono...'
mkdir -p -- "$FT_FONTS"
ft_fonts_ready=0
ft_font_names=(JetBrainsMonoNerdFontMono-Regular.ttf JetBrainsMonoNerdFontMono-Bold.ttf
               JetBrainsMonoNerdFontMono-Italic.ttf JetBrainsMonoNerdFontMono-BoldItalic.ttf)
ft_font_marker="$FT_FONTS/.version"
if [[ -f "$ft_font_marker" && "$(<"$ft_font_marker")" == "$FT_NERD_FONTS_VERSION" ]]; then
  ft_fonts_ready=1
  for ft_font_name in "${ft_font_names[@]}"; do
    [[ -s "$FT_FONTS/$ft_font_name" ]] || ft_fonts_ready=0
  done
fi
if [[ "$ft_fonts_ready" -eq 0 ]]; then
  # El archivo XZ es mucho menor que el ZIP de toda la familia.
  if fetch "https://github.com/ryanoasis/nerd-fonts/releases/download/$FT_NERD_FONTS_VERSION/JetBrainsMono.tar.xz" "$FT_TEMP/JetBrainsMono.tar.xz" &&
     verify_sha256 "$FT_NERD_FONTS_SHA" "$FT_TEMP/JetBrainsMono.tar.xz"; then
    if /usr/bin/python3 "$FT_ROOT/scripts/extract_fonts.py" "$FT_TEMP/JetBrainsMono.tar.xz" "$FT_FONTS" "$FT_BACKUP"
    then
      printf '%s\n' "$FT_NERD_FONTS_VERSION" > "$ft_font_marker"
      ft_fonts_ready=1
    else
      warn 'No se pudo extraer la fuente. El prompt funciona; los iconos necesitan una Nerd Font.'
    fi
  else
    warn 'No se pudo descargar o verificar el SHA-256 de la fuente. Puedes volver a ejecutar el instalador para reintentarlo.'
  fi
fi
if [[ "$ft_fonts_ready" -eq 1 ]]; then
  FT_FONT_STATUS='descargada e instalada en Fedora; instalacion Windows pendiente'
  if ! fc-cache -f "$FT_FONTS"; then
    warn 'No se pudo actualizar la cache de fuentes de Fedora.'
  fi
else
  FT_FONT_STATUS='descarga pendiente'
fi
}
