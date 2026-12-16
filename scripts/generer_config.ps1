# Génère config\saf_odoo.conf = copie de VOTRE odoo.conf + chemin du module SAF.
# Votre odoo.conf d'origine n'est jamais modifié.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $root 'config\saf_env.bat'
$vars = @{}
foreach ($l in Get-Content $envFile) { if ($l -match '^set "([A-Z_]+)=(.*)"$') { $vars[$Matches[1]] = $Matches[2] } }
$src = $vars['ODOO_CONF']; $saf = $vars['SAF_ADDONS']
$lines = @()
if ($src -and (Test-Path $src)) { $lines = Get-Content $src }
else { $lines = @('[options]') }
$new = @(); $done = $false
foreach ($l in $lines) {
    if ($l -match '^\s*addons_path\s*=\s*(.+)$') { $new += "addons_path = $($Matches[1].Trim()),$saf"; $done = $true }
    elseif ($l -match '^\s*db_name\s*=') { continue }
    elseif ($l -match '^\s*list_db\s*=') { continue }
    else { $new += $l }
}
if (-not $done) { $new += "addons_path = $saf" }
$new += 'db_name = saf_management'
$new += 'list_db = True'
$dest = Join-Path $root 'config\saf_odoo.conf'
$new | Set-Content -Encoding UTF8 $dest
Write-Host "OK : $dest"
