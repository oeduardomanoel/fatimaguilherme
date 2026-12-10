param([Parameter(Mandatory=$true)][string]$ZipPath)
$ErrorActionPreference = 'Stop'
$base = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$zip = (Resolve-Path -LiteralPath $ZipPath).Path
if ([IO.Path]::GetExtension($zip).ToLowerInvariant() -ne '.zip') { throw 'O arquivo precisa ter extensão .zip.' }
$temp = Join-Path $env:TEMP ('editor-import-' + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $temp | Out-Null
try {
  Expand-Archive -LiteralPath $zip -DestinationPath $temp -Force
  $roots = @(Get-ChildItem -LiteralPath $temp -Force)
  $src = if ($roots.Count -eq 1 -and $roots[0].PSIsContainer -and $roots[0].Name -match '^Editor$') { $roots[0].FullName } else { $temp }
  $stem = [IO.Path]::GetFileNameWithoutExtension($zip)
  $imported = [System.Collections.Generic.List[string]]::new()
  function Merge-Folder([string]$relative,[string]$destination) {
    $from = Join-Path $src $relative
    if (-not (Test-Path -LiteralPath $from)) { return $false }
    New-Item -ItemType Directory -Force -Path $destination | Out-Null
    Get-ChildItem -LiteralPath $from -Force | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $destination -Recurse -Force }
    return $true
  }
  if (Merge-Folder 'Editing SFX' (Join-Path $base 'Editing SFX')) { $imported.Add('sons') }
  if (Merge-Folder 'assets\Inspiracoes' (Join-Path $base 'assets\Inspiracoes')) { $imported.Add('inspirações') }
  if (Merge-Folder '.claude\skills\editor' (Join-Path $base '.claude\skills\editor')) { $imported.Add('skill Claude Code') }
  if (Merge-Folder '.codex\skills\editor' (Join-Path $base '.codex\skills\editor')) { $imported.Add('skill Codex') }
  foreach ($file in @('AGENTS.md','CLAUDE.md','repos\catalogo.json')) {
    $from = Join-Path $src $file
    if (Test-Path -LiteralPath $from) { $dest=Join-Path $base $file; New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null; Copy-Item -LiteralPath $from -Destination $dest -Force; $imported.Add($file) }
  }
  $media = @(Get-ChildItem -LiteralPath $src -File -Recurse | Where-Object { $_.Extension -match '^\.(mp4|mov|m4v|avi|mkv|webm|wav|mp3|png|jpg|jpeg)$' -and $_.FullName -notmatch '\.claude|\.codex|Editing SFX|assets' })
  if ($media.Count -gt 0) { $dest=Join-Path $base ('meus-videos\importados\'+$stem); New-Item -ItemType Directory -Force -Path $dest | Out-Null; $media | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $dest -Force }; $imported.Add("mídia: $($media.Count) arquivo(s)") }
  & (Join-Path $base 'editor.cmd') instalar
  if ($LASTEXITCODE -ne 0) { throw 'A verificação/instalação do Editor falhou.' }
  Write-Output 'Importação concluída:'; if ($imported.Count -eq 0) { Write-Output '  nenhum conteúdo reconhecido.' } else { $imported | ForEach-Object { Write-Output "  ✅ $_" } }
} finally { if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue } }
