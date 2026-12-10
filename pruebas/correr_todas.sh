#!/bin/sh
# Corre todas las pruebas (pruebas/probar_*.py). Termina con error si alguna falla.
cd "$(dirname "$0")/.." || exit 1
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python
fallas=0
for prueba in pruebas/probar_*.py; do
    echo "== $prueba"
    "$PY" "$prueba" || fallas=$((fallas + 1))
done
echo
if [ "$fallas" -eq 0 ]; then echo "TODO EN VERDE"; else echo "$fallas archivo(s) de prueba con fallas"; exit 1; fi
