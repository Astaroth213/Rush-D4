# Monta o Rush D4.exe usando o Electron que ja foi baixado (sem o electron-packager)
$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$zip = Get-ChildItem "$env:LOCALAPPDATA\electron\Cache" -Recurse -Filter 'electron-v*-win32-x64.zip' -ErrorAction SilentlyContinue |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $zip) { throw 'Nao achei o Electron baixado na pasta AppData\Local\electron\Cache.' }
$out = Join-Path $base 'dist\Rush D4-win32-x64'
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory -Path $out -Force | Out-Null
Write-Host "  Extraindo $($zip.Name)..."
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::ExtractToDirectory($zip.FullName, $out)
Rename-Item (Join-Path $out 'electron.exe') 'Rush D4.exe'
$res = Join-Path $out 'resources'
Remove-Item (Join-Path $res 'default_app.asar') -ErrorAction SilentlyContinue
$app = Join-Path $res 'app'
New-Item -ItemType Directory -Path $app -Force | Out-Null
foreach ($f in 'package.json','main.js','preload.js','index.html','icon.ico','LICENCA.txt') { Copy-Item (Join-Path $base $f) $app }
Copy-Item (Join-Path $base 'data') $app -Recurse
$rc = Get-ChildItem (Join-Path $base 'node_modules') -Recurse -Filter 'rcedit-x64.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($rc) {
  & $rc.FullName (Join-Path $out 'Rush D4.exe') --set-icon (Join-Path $base 'icon.ico') --set-version-string ProductName 'Rush D4' --set-version-string FileDescription 'Rush D4'
  Write-Host '  Icone aplicado.'
} else {
  Write-Host '  (Icone do arquivo nao aplicado; o programa funciona normalmente.)'
}
Write-Host '  Montagem concluida.'
