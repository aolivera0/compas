#!/bin/sh
# Corre todas las pruebas (pruebas/probar_*.py). Termina con error si alguna falla.
cd "$(dirname "$0")/.." || exit 1
# Python: el de la variable PY si viene definida; si no, el de .venv; si no, python3.
if [ -z "${PY:-}" ]; then
    PY=python3
    [ -x .venv/bin/python ] && PY=.venv/bin/python
fi
fallas=0
for prueba in pruebas/probar_*.py; do
    echo "== $prueba"
    "$PY" "$prueba" || fallas=$((fallas + 1))
done
echo
if [ "$fallas" -eq 0 ]; then echo "TODO EN VERDE"; else echo "$fallas archivo(s) de prueba con fallas"; exit 1; fi
