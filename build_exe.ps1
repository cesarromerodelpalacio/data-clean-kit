# Construye DataCleanKit.exe (icono CESARION) y lo deja en la RAIZ.
param([switch]$Clean)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if ($Clean) { Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue }
$icon = Join-Path $PSScriptRoot "assets\cesarion.ico"
.\.venv\Scripts\pyinstaller.exe --onefile --windowed --name DataCleanKit `
  --icon "$icon" `
  --paths src --collect-all openpyxl `
  --hidden-import cleankit.clean --hidden-import cleankit.reader `
  --distpath dist --workpath build\_work --specpath build `
  src\cleankit\gui.py
Copy-Item dist\DataCleanKit.exe . -Force
Write-Host "OK -> DataCleanKit.exe (icono CESARION) en la raiz." -ForegroundColor Green
