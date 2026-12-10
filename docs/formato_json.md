# Formato JSON entre el editor web y Python

Es la serialización de la representación intermedia (`compas/ir.py`, métodos
`Pieza.a_json()` y `Pieza.desde_json()`). Lo usan el piano roll, el servidor y
las pruebas.

## Unidades

- **Tiempo:** ticks, con `ppq` = 480 ticks por negra (como MIDI).
  Redonda 1920, blanca 960, negra 480, corchea 240, semicorchea 120.
  El piano roll ajusta las notas a una rejilla de 120 (semicorchea).
- **Altura:** número MIDI. `do4` = 60, `la4` = 69. Una octava = 12.
- **Velocidad:** 1 a 127. `pp` 33, `p` 49, `mp` 64, `mf` 80, `f` 96, `ff` 112.

## Pieza

```json
{
  "config": {
    "titulo": "Himno de la Alegría",
    "autor": "Ludwig van Beethoven",
    "tempo": 108,
    "compas": [4, 4],
    "tonalidad": "do mayor",
    "ppq": 480
  },
  "pistas": [
    {
      "nombre": "melodia",
      "instrumento": "piano",
      "duracion": 30720,
      "notas": [
        { "inicio": 0, "duracion": 480, "altura": 64, "velocidad": 64,
          "origen": { "linea": 11, "columna": 3, "longitud": 9, "patron": "inicio" } }
      ]
    }
  ]
}
```

- `titulo` y `autor` son opcionales.
- `origen` solo existe en notas que vienen del código. El piano roll lo usa para
  resaltar la nota en el editor. Las notas nuevas dibujadas en el piano roll no lo traen.
- `origen.transformada` vale `true` (y si no, no aparece) cuando la nota salió de `transponer`
  o `invertir`: su altura no es la que está escrita en esa posición del código, así que el
  editor no debe reescribir ese texto a partir de la nota.
- `duracion` de la pista incluye los silencios finales. Si falta, se toma el fin
  de la última nota.

## Diagnóstico

```json
{ "tipo": "error", "mensaje": "el compás 2 suma 5 tiempos; un 4/4 admite 4",
  "linea": 9, "columna": 3, "longitud": 1, "compas": 2 }
```

`tipo` es `error`, `advertencia` o `info`. `linea`, `columna` y `compas` son opcionales.

## Rutas del servidor (previstas)

| Ruta | Envía | Recibe |
|---|---|---|
| `POST /compilar` | `{ "codigo": "..." }` | pieza + `"diagnosticos": [...]` |
| `POST /generar` | pieza | `{ "codigo": "..." }` (`generador.generar(pieza)`: sin patrones, intensidad legible) |
| `POST /importar` | archivo `.mid` (multipart) | `{ "codigo": "..." }` + pieza + diagnósticos (`midi_entrada.desde_bytes`) |
| `POST /exportar` | `{ "codigo": "..." }` | archivo `.mid` (`midi_salida.a_bytes`) |

Si el código tiene errores de sintaxis, `/compilar` devuelve solo `diagnosticos` y el
piano roll conserva su último estado válido.
