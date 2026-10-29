# Genera el lexer y el parser de CENTINELA con ANTLR 4.13.2 (antlr4-tools).
# Uso: powershell -ExecutionPolicy Bypass -File scripts/generar_parser.ps1
$ErrorActionPreference = "Stop"

$raiz = Split-Path -Parent $PSScriptRoot
$salida = "src/centinela/frontend/generated"
$antlr4 = Join-Path $raiz ".venv/Scripts/antlr4.exe"
if (-not (Test-Path $antlr4)) { $antlr4 = "antlr4" }

Push-Location $raiz
try {
    if (Test-Path $salida) { Remove-Item -Recurse -Force $salida }
    & $antlr4 -v 4.13.2 -Dlanguage=Python3 -visitor -no-listener -Werror -Xexact-output-dir `
        -o $salida grammar/AntifraudeLexer.g4 grammar/AntifraudeParser.g4
    if ($LASTEXITCODE -ne 0) { throw "ANTLR terminó con código $LASTEXITCODE" }

    Remove-Item -Force (Join-Path $salida "*.interp"), (Join-Path $salida "*.tokens") -ErrorAction SilentlyContinue
    Set-Content -Encoding utf8 -Path (Join-Path $salida "__init__.py") `
        -Value '"""Código generado por ANTLR 4.13.2 a partir de grammar/*.g4. No editar a mano."""'
    Write-Host "Parser generado en $salida"
}
finally {
    Pop-Location
}
