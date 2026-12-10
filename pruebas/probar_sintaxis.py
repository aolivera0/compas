"""Pruebas del análisis léxico y sintáctico.

- Todo programa de ejemplos/ debe analizarse sin errores.
- Cada programa de pruebas/errores/ debe producir exactamente los errores
  guardados en su archivo .esperado.

    python pruebas/probar_sintaxis.py               # correr las pruebas
    python pruebas/probar_sintaxis.py --actualizar  # reescribir los .esperado
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from compas.sintaxis import parsear  # noqa: E402


def mensajes(ruta):
    _, diagnosticos = parsear(ruta.read_text(encoding="utf-8"))
    return "".join(f"{d}\n" for d in diagnosticos)


def main():
    actualizar = "--actualizar" in sys.argv
    fallas = 0

    for ruta in sorted((RAIZ / "ejemplos").glob("*.cps")):
        salida = mensajes(ruta)
        if salida:
            fallas += 1
            print(f"FALLA {ruta.name}: se esperaban 0 errores\n{salida}")
        else:
            print(f"ok    {ruta.name}")

    for ruta in sorted((RAIZ / "pruebas" / "errores").glob("*.cps")):
        salida = mensajes(ruta)
        esperado = ruta.with_suffix(".esperado")
        if actualizar:
            esperado.write_text(salida, encoding="utf-8")
            print(f"guardado {esperado.name}")
            continue
        if not salida:
            fallas += 1
            print(f"FALLA {ruta.name}: se esperaba al menos un error")
        elif not esperado.exists() or esperado.read_text(encoding="utf-8") != salida:
            fallas += 1
            print(f"FALLA {ruta.name}: los errores cambiaron\n{salida}")
        else:
            print(f"ok    {ruta.name}")

    print(f"\n{'todas las pruebas pasaron' if not fallas else f'{fallas} prueba(s) fallaron'}")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
