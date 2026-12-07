# Se ejecuta con powershell.exe -NoProfile -NonInteractive -Command - (desde windows_bridge.py).
# AXIZ_WINDOWS_CONFIG: JSON UTF-8 en base64 con font_dir y backup_dir (rutas de Windows).
# No solicita permisos de administrador ni cambia la ExecutionPolicy.
$ErrorActionPreference = 'Stop'
try {
    $configBytes = [Convert]::FromBase64String($env:AXIZ_WINDOWS_CONFIG)
    $config = [Text.Encoding]::UTF8.GetString($configBytes) | ConvertFrom-Json
    if (-not $config.font_dir -or -not $config.backup_dir) {
        throw 'Faltan font_dir o backup_dir.'
    }
    $fontDirectory = [string]$config.font_dir
    $backupDirectory = Join-Path ([string]$config.backup_dir) 'windows-fonts'
    $destinationDirectory = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
    New-Item -ItemType Directory -Path $backupDirectory -Force | Out-Null
    New-Item -ItemType Directory -Path $destinationDirectory -Force | Out-Null
    $fontRegistry = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
    if (-not (Test-Path -LiteralPath $fontRegistry)) {
        New-Item -Path $fontRegistry -Force | Out-Null
    }
    $fontNames = @(
        'JetBrainsMonoNerdFontMono-Regular.ttf',
        'JetBrainsMonoNerdFontMono-Bold.ttf',
        'JetBrainsMonoNerdFontMono-Italic.ttf',
        'JetBrainsMonoNerdFontMono-BoldItalic.ttf'
    )
    foreach ($fontName in $fontNames) {
        if (-not (Test-Path -LiteralPath (Join-Path $fontDirectory $fontName) -PathType Leaf)) {
            throw ('No se encontro la fuente esperada: ' + $fontName)
        }
    }
    # WM_FONTCHANGE avisa a las demás aplicaciones de que hay una fuente nueva.
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class AxizFontNative {
    [DllImport("gdi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    public static extern int AddFontResourceEx(string file, uint flags, IntPtr reserved);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    public static extern IntPtr SendMessageTimeout(IntPtr window, uint message, UIntPtr wParam,
        IntPtr lParam, uint flags, uint timeout, out UIntPtr result);
}
'@
    $receipt = @()
    foreach ($fontName in $fontNames) {
        $source = Join-Path $fontDirectory $fontName
        $destination = Join-Path $destinationDirectory $fontName
        $style = $fontName -replace '^JetBrainsMonoNerdFontMono-', '' -replace '\.ttf$', ''
        $registryName = 'JetBrainsMono Nerd Font Mono ' + $style + ' (TrueType)'
        $registryKey = Get-Item -LiteralPath $fontRegistry
        $hadValue = $registryKey.GetValueNames() -contains $registryName
        $previousValue = $registryKey.GetValue($registryName, $null)
        $previousBackup = $null
        $changed = $true
        if (Test-Path -LiteralPath $destination) {
            if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -eq
                (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash) {
                $changed = $false
            } else {
                $previousBackup = Join-Path $backupDirectory $fontName
                if (Test-Path -LiteralPath $previousBackup) {
                    $previousBackup = $previousBackup + '.' + [Guid]::NewGuid().ToString('N')
                }
                Copy-Item -LiteralPath $destination -Destination $previousBackup
            }
        }
        $entry = [PSCustomObject]@{
            destination = $destination; previous_backup = $previousBackup
            registry_name = $registryName; registry_had_value = $hadValue
            registry_previous_value = $previousValue; changed = $changed; verified = $false
        }
        $receipt += $entry
        # Se registra el estado antes de escribir: un fallo parcial deja recibo.
        $receipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (
            Join-Path $backupDirectory 'receipt.json') -Encoding UTF8
        if ($changed) {
            Copy-Item -LiteralPath $source -Destination $destination -Force
        }
        New-ItemProperty -Path $fontRegistry -Name $registryName -Value $destination -PropertyType String -Force | Out-Null
        if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne
            (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash) {
            throw ('La copia de la fuente no coincide: ' + $fontName)
        }
        if ((Get-Item -LiteralPath $fontRegistry).GetValue($registryName, $null) -ne $destination) {
            throw ('No se pudo verificar el registro de la fuente: ' + $fontName)
        }
        $entry.verified = $true
        $registered = [AxizFontNative]::AddFontResourceEx($destination, 0, [IntPtr]::Zero)
        if ($registered -eq 0) {
            Write-Warning ('La fuente quedo registrada, pero Windows no la cargo en esta sesion: ' + $fontName)
        }
    }
    $broadcastResult = [UIntPtr]::Zero
    [void][AxizFontNative]::SendMessageTimeout(
        [IntPtr]65535, 29, [UIntPtr]::Zero, [IntPtr]::Zero, 2, 1000, [ref]$broadcastResult)
    # El marcador final evita tomar como éxito una ejecución que no hizo nada.
    [PSCustomObject]@{
        status = 'installed'; font_family = 'JetBrainsMono Nerd Font Mono'
        font_count = $receipt.Count; files = $receipt
    } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (
        Join-Path $backupDirectory 'complete.json') -Encoding UTF8
    Write-Output 'Fuente JetBrainsMono Nerd Font Mono instalada para el usuario de Windows. Reinicia Windows Terminal si aun no aparece.'
    exit 0
} catch {
    [Console]::Error.WriteLine('No se completo la instalacion de fuentes en Windows: ' + $_.Exception.Message)
    [Console]::Error.WriteLine('Instala manualmente los cuatro TTF desde el directorio de fuentes descargado.')
    exit 3
}
