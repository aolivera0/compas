#!/usr/bin/env bash
# Arma el zip de la entrega: Compas_usuario1_usuario2_usuario3.zip
#
#     ./empaquetar.sh usuario1 usuario2 usuario3
#
# Los usuarios son los nombres de usuario UNAL de los integrantes (lo pide el PDF).
# Pasos:
#   1. Exige que no haya cambios sin commit (el zip sale del último commit).
#   2. Corre todas las pruebas; si alguna falla, no arma el zip.
#   3. Copia los archivos del repositorio (git archive), sin docs/plan_de_trabajo.md.
#   4. Genera las salidas de los ejemplos:
#        ejemplos/salidas/X.mid   y  X.json   a partir de ejemplos/X.cps
#        ejemplos/midi/X.cps                   a partir de ejemplos/midi/X.mid
#   5. Revisa lo que pide el PDF (gramática, README, presentación en PDF, integrantes).
#   6. Comprime y prueba el zip: lo descomprime en otra carpeta y corre las pruebas ahí.
#
# Opciones:  -f  arma el zip aunque falte la presentación o haya "(pendiente)"
#               en el README (sirve para ensayar; no para la entrega).
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")" && pwd)"
cd "$RAIZ"

forzar=0
if [ "${1:-}" = "-f" ]; then forzar=1; shift; fi

if [ "$#" -lt 1 ]; then
    echo "uso: ./empaquetar.sh [-f] usuario1 [usuario2 usuario3]" >&2
    exit 2
fi
for usuario in "$@"; do
    if ! [[ "$usuario" =~ ^[a-z0-9._-]+$ ]]; then
        echo "usuario no válido: '$usuario' (se espera el usuario UNAL, p. ej. ferestrepoca)" >&2
        exit 2
    fi
done

NOMBRE="Compas_$(IFS=_; echo "$*")"
ZIP="$RAIZ/$NOMBRE.zip"
PY=python3
[ -x "$RAIZ/.venv/bin/python" ] && PY="$RAIZ/.venv/bin/python"

paso() { printf '\n== %s\n' "$1"; }
faltas=()

paso "Revisando que todo esté en un commit"
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    git status --short --untracked-files=no
    echo "Hay cambios sin commit: el zip se arma desde el último commit y no los incluiría." >&2
    exit 1
fi
echo "commit $(git rev-parse --short HEAD) en la rama $(git rev-parse --abbrev-ref HEAD)"

paso "Corriendo las pruebas"
if ! ./pruebas/correr_todas.sh > /dev/null 2>&1; then
    ./pruebas/correr_todas.sh | grep -v '^ok' || true
    echo "Hay pruebas que fallan: no se arma el zip." >&2
    exit 1
fi
echo "todas las pruebas pasan"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
DESTINO="$TMP/armado/Compas"
mkdir -p "$DESTINO"

paso "Copiando el repositorio"
git archive HEAD | tar -x -C "$DESTINO"
rm -f "$DESTINO/docs/plan_de_trabajo.md"          # documento interno del equipo
echo "$(find "$DESTINO" -type f | wc -l) archivos"

paso "Generando las salidas de los ejemplos"
mkdir -p "$DESTINO/ejemplos/salidas"
(
    cd "$DESTINO"
    export PYTHONDONTWRITEBYTECODE=1
    for cps in ejemplos/*.cps; do
        base="$(basename "$cps" .cps)"
        "$PY" -m compas compilar "$cps" -o "ejemplos/salidas/$base.mid"
        "$PY" -m compas ir "$cps" > "ejemplos/salidas/$base.json"
    done
    for mid in ejemplos/midi/*.mid; do
        [ -e "$mid" ] || continue
        "$PY" -m compas importar "$mid" -o "${mid%.mid}.cps"
    done
)

paso "Revisando lo que pide el PDF"
[ -f "$DESTINO/gramatica/Compas.g4" ] || faltas+=("falta la gramática gramatica/Compas.g4")
[ -f "$DESTINO/README.txt" ] || faltas+=("falta README.txt")
if ! ls "$DESTINO"/ejemplos/*.cps > /dev/null 2>&1; then
    faltas+=("no hay ejemplos de entrada en ejemplos/")
fi
presentacion="$(git ls-files 'docs/presentacion*.pdf' | head -n 1)"
if [ -z "$presentacion" ]; then
    faltas+=("falta la presentación en PDF (docs/presentacion.pdf)")
fi
if ! ls "$DESTINO"/ejemplos/midi/*.mid > /dev/null 2>&1; then
    faltas+=("no hay MIDI importados de ejemplo en ejemplos/midi/")
fi
if grep -q "(completar)" "$DESTINO/README.txt"; then
    faltas+=("README.txt: faltan los nombres de los integrantes")
fi
if grep -q "(pendiente)" "$DESTINO/README.txt"; then
    faltas+=("README.txt: todavía dice (pendiente) en $(grep -c '(pendiente)' "$DESTINO/README.txt") línea(s)")
fi
if [ "${#faltas[@]}" -gt 0 ]; then
    for falta in "${faltas[@]}"; do echo "FALTA: $falta"; done
    if [ "$forzar" -eq 0 ]; then
        echo "No se arma el zip. Con -f se arma igual (solo para ensayar)." >&2
        exit 1
    fi
    echo "(se sigue porque se usó -f)"
else
    echo "está todo"
fi

paso "Comprimiendo"
rm -f "$ZIP"
(cd "$TMP/armado" && zip -q -r -X "$ZIP" Compas)
echo "$ZIP ($(du -h "$ZIP" | cut -f1), $(unzip -Z1 "$ZIP" | grep -vc '/$') archivos)"

paso "Probando el zip"
mkdir -p "$TMP/prueba"
unzip -q "$ZIP" -d "$TMP/prueba"
if ! (cd "$TMP/prueba/Compas" && PYTHONDONTWRITEBYTECODE=1 PY="$PY" ./pruebas/correr_todas.sh > /dev/null 2>&1); then
    echo "Las pruebas fallan dentro del zip: algo quedó por fuera." >&2
    rm -f "$ZIP"
    exit 1
fi
echo "el zip descomprimido pasa todas las pruebas"

if [ "${#faltas[@]}" -gt 0 ]; then
    printf '\nZip de ensayo listo, pero NO sirve para la entrega todavía (%d falta(s)).\n' "${#faltas[@]}"
else
    printf '\nListo para subir: %s\n' "$ZIP"
fi
