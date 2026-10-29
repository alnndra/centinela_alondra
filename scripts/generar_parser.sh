#!/usr/bin/env sh
# Genera el lexer y el parser de CENTINELA con ANTLR 4.13.2 (antlr4-tools).
# Uso: sh scripts/generar_parser.sh
set -eu

raiz="$(cd "$(dirname "$0")/.." && pwd)"
salida="src/centinela/frontend/generated"

if [ -x "$raiz/.venv/bin/antlr4" ]; then
    antlr4="$raiz/.venv/bin/antlr4"
elif [ -x "$raiz/.venv/Scripts/antlr4.exe" ]; then
    antlr4="$raiz/.venv/Scripts/antlr4.exe"
else
    antlr4="antlr4"
fi

cd "$raiz"
rm -rf "$salida"
"$antlr4" -v 4.13.2 -Dlanguage=Python3 -visitor -no-listener -Werror -Xexact-output-dir \
    -o "$salida" grammar/AntifraudeLexer.g4 grammar/AntifraudeParser.g4

rm -f "$salida"/*.interp "$salida"/*.tokens
printf '%s\n' '"""Código generado por ANTLR 4.13.2 a partir de grammar/*.g4. No editar a mano."""' \
    > "$salida/__init__.py"
echo "Parser generado en $salida"
