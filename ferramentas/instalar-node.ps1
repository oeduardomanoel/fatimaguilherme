# Instala o Node.js 24 LTS DENTRO da pasta do Editor (.motor\node), sem administrador (Windows).
# Uso: powershell -ExecutionPolicy Bypass -File ferramentas\instalar-node.ps1 -Destino <pasta>   (o ./editor instalar ja chama)
param([Parameter(Mandatory = $true)][string]$Destino)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$base = "https://nodejs.org/dist/latest-v24.x"
$arq = "x64"   # x64 tambem no Windows ARM (o Remotion so tem a versao x64 para Windows)
try { $lista = (Invoke-WebRequest "$base/SHASUMS256.txt" -UseBasicParsing).Content }
catch { Write-Host "erro: nao consegui acessar nodejs.org (confira a internet)."; exit 1 }
$m = [regex]::Match($lista, "node-v24[0-9.]*-win-$arq\.zip")
if (-not $m.Success) { Write-Host "erro: nao achei o Node 24 para Windows."; exit 1 }
$f = $m.Value
Write-Host "  baixando $f ..."
$pai = Split-Path $Destino -Parent
New-Item -ItemType Directory -Force $pai | Out-Null
$zip = Join-Path $pai "node-download.zip"
Invoke-WebRequest "$base/$f" -OutFile $zip -UseBasicParsing
$tmp = "$Destino.novo"
if (Test-Path $tmp) { Rename-Item $tmp "$tmp.velho.$PID" }
Expand-Archive $zip -DestinationPath $tmp -Force
if (Test-Path $Destino) { Rename-Item $Destino "$Destino.velho.$PID" }
Move-Item (Join-Path $tmp ($f -replace '\.zip$', '')) $Destino
Remove-Item -Force $zip
& (Join-Path $Destino "node.exe") --version
