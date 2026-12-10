#!/bin/sh
# Regenera el lexer, el parser y el visitor de ANTLR a partir de gramatica/Compas.g4.
# Requiere Java 11 o superior.
cd "$(dirname "$0")" || exit 1
java -jar herramientas/antlr-4.13.2-complete.jar \
    -Dlanguage=Python3 -visitor -no-listener \
    -Xexact-output-dir -o compas/generado \
    gramatica/Compas.g4 && echo "Parser generado en compas/generado/"
