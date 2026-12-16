# SAF MANAGEMENT - détection de l'environnement Odoo / PostgreSQL (Windows)
# Lecture seule : ne modifie ni votre installation Odoo ni vos bases de données.
# Écrit config\saf_env.bat (variables utilisées par les autres scripts) et config\rapport_environnement.txt
$ErrorActionPreference = 'Stop'
$root   = Split-Path -Parent $PSScriptRoot
$cfgDir = Join-Path $root 'config'
$out    = New-Object System.Collections.Generic.List[string]
function Log($t) { Write-Host $t; $out.Add($t) }

$manual = Join-Path $cfgDir 'chemins_manuels.bat'
$odooBin = $null; $python = $null; $conf = $null; $pgBin = $null

if (Test-Path $manual) {
    Log "Chemins manuels détectés : $manual"
    foreach ($line in Get-Content $manual) {
        if ($line -match '^set "(ODOO_BIN|ODOO_PYTHON|ODOO_CONF|PG_BIN)=(.*)"$') {
            switch ($Matches[1]) { 'ODOO_BIN' { $odooBin = $Matches[2] } 'ODOO_PYTHON' { $python = $Matches[2] }
                                   'ODOO_CONF' { $conf = $Matches[2] } 'PG_BIN' { $pgBin = $Matches[2] } }
        }
    }
} else {
    $roots = @('C:\Program Files', 'C:\Program Files (x86)', 'C:\', 'D:\', "$env:LOCALAPPDATA\Programs")
    $homes = @()
    foreach ($r in $roots) {
        if (Test-Path $r) { $homes += Get-ChildItem -Path $r -Directory -Filter 'Odoo*' -ErrorAction SilentlyContinue }
    }
    $homes = $homes | Sort-Object Name -Descending
    foreach ($h in $homes) {
        $cand = Get-ChildItem -Path $h.FullName -Recurse -Depth 3 -Filter 'odoo-bin' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cand) {
            $odooBin = $cand.FullName
            $py = Join-Path $h.FullName 'python\python.exe'
            if (Test-Path $py) { $python = $py }
            $c = Join-Path (Split-Path $odooBin) 'odoo.conf'
            if (Test-Path $c) { $conf = $c }
            $pg = Join-Path $h.FullName 'PostgreSQL\bin'
            if (Test-Path $pg) { $pgBin = $pg }
            break
        }
    }
}
if (-not $python) { $python = 'python' }
if (-not $pgBin) {
    $pg = Get-ChildItem -Path 'C:\Program Files\PostgreSQL' -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
    if ($pg) { $pgBin = Join-Path $pg.FullName 'bin' }
}

if (-not $odooBin) { Log "ERREUR : odoo-bin introuvable. Copiez config\chemins_manuels.bat.example en config\chemins_manuels.bat et adaptez-le."; $out | Set-Content (Join-Path $cfgDir 'rapport_environnement.txt'); exit 1 }
Log "Odoo (odoo-bin)      : $odooBin"
Log "Python               : $python"

$version = (& $python $odooBin --version 2>&1 | Out-String).Trim()
Log "Version d'Odoo       : $version"
if ($version -notmatch '19\.') { Log "ATTENTION : ce module est écrit pour Odoo 19. Version détectée différente : le module risque de ne pas s'installer." }

$port = '8069'; $dbHost = 'localhost'; $dbPort = '5432'; $dbUser = ''; $addons = ''
if ($conf -and (Test-Path $conf)) {
    Log "Fichier de config    : $conf"
    foreach ($line in Get-Content $conf) {
        if ($line -match '^\s*http_port\s*=\s*(\d+)') { $port = $Matches[1] }
        if ($line -match '^\s*xmlrpc_port\s*=\s*(\d+)') { $port = $Matches[1] }
        if ($line -match '^\s*db_host\s*=\s*(\S+)') { $dbHost = $Matches[1] }
        if ($line -match '^\s*db_port\s*=\s*(\d+)') { $dbPort = $Matches[1] }
        if ($line -match '^\s*db_user\s*=\s*(\S+)') { $dbUser = $Matches[1] }
        if ($line -match '^\s*addons_path\s*=\s*(.+)$') { $addons = $Matches[1].Trim() }
    }
} else { Log "ATTENTION : odoo.conf introuvable (valeurs par défaut utilisées : port 8069)." }
if ($dbHost -eq 'False') { $dbHost = 'localhost' }
if ($dbPort -eq 'False') { $dbPort = '5432' }
Log "Port du serveur      : $port"
Log "PostgreSQL           : ${dbHost}:${dbPort} (utilisateur : $dbUser)"
Log "addons_path actuel   : $addons"

$pgOk = 'inconnu'
if ($pgBin -and (Test-Path (Join-Path $pgBin 'pg_isready.exe'))) {
    $r = & (Join-Path $pgBin 'pg_isready.exe') -h $dbHost -p $dbPort 2>&1 | Out-String
    Log "Test PostgreSQL      : $($r.Trim())"
    if ($r -match 'accepting connections') { $pgOk = 'oui' } else { $pgOk = 'non' }
} else { Log "pg_isready.exe introuvable (test PostgreSQL ignoré)." }

$module = Join-Path $root 'addons'
Log "Dossier module SAF   : $module"

$bat = @(
    '@echo off',
    "set `"ODOO_BIN=$odooBin`"",
    "set `"ODOO_PYTHON=$python`"",
    "set `"ODOO_CONF=$conf`"",
    "set `"PG_BIN=$pgBin`"",
    "set `"ODOO_PORT=$port`"",
    "set `"ODOO_VERSION=$version`"",
    "set `"SAF_ADDONS=$module`""
)
$bat | Set-Content -Encoding ASCII (Join-Path $cfgDir 'saf_env.bat')
$out | Set-Content -Encoding UTF8 (Join-Path $cfgDir 'rapport_environnement.txt')
Log "OK : config\saf_env.bat écrit."
