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
- `origen.usos` (si no hay, no aparece) dice qué hizo sonar la nota donde suena: los usos
  de patrón, transformaciones, `repetir` y crescendos/diminuendos en los que está, de
  afuera hacia adentro. Cada uno es `[línea, columna, línea final, columna final]` del
  texto, con columnas desde 1 y el final sin incluir. Por ejemplo, en
  `transponer(inicio, 2)` las notas de `inicio` traen dos: el `transponer(...)` entero y
  el nombre `inicio`. El editor lo usa para que el cursor sobre ese texto lleve a esas
  notas en el piano roll.
- `duracion` de la pista incluye los silencios finales. Si falta, se toma el fin
  de la última nota.

## Diagnóstico

```json
{ "tipo": "error", "mensaje": "el compás 2 suma 5 tiempos; un 4/4 admite 4",
  "linea": 9, "columna": 3, "longitud": 1, "compas": 2 }
```

`tipo` es `error`, `advertencia` o `info`. `linea`, `columna` y `compas` son opcionales.

## Rutas del servidor

`python -m compas servidor` (puerto 5000; `--puerto`, y `--depurar` solo para desarrollar).
El servidor sirve también los archivos de `web/` (`GET /` es `web/index.html`).

| Ruta | Envía | Recibe |
|---|---|---|
| `GET /ejemplos` | — | `[{ "nombre": "himno_alegria", "codigo": "..." }, ...]` (los `.cps` de `ejemplos/`) |
| `POST /compilar` | `{ "codigo": "..." }` | pieza + `"diagnosticos": [...]` |
| `POST /generar` | pieza (+ `"opciones"` opcional) | `{ "codigo": "..." }` |
| `POST /importar` | formulario multipart: `archivo` (.mid), `patrones`, `intensidad` opcionales | `{ "codigo": "..." }` + pieza + diagnósticos |
| `POST /exportar` | `{ "codigo": "..." }` | archivo `.mid` (`audio/midi`, nombre según el título) |

- **`/compilar`:** cada nota trae su `origen` en el código. Si hay errores de sintaxis
  devuelve solo `diagnosticos` y el piano roll conserva su último estado válido. Si los
  errores son del constructor (patrón no definido, ...), devuelve la pieza parcial y los
  diagnósticos.
- **`/generar`:** `"opciones": {"patrones": false, "intensidad": "legible"}` son los valores
  por defecto. Con `"intensidad": "exacta"` el código conserva cada velocidad (útil si el
  piano roll edita velocidades). El `origen` de las notas se ignora, así que se puede enviar
  la pieza tal como la devolvió `/compilar`. Valores imposibles (altura fuera de 0..127,
  duración 0, ...) responden 400.
- **`/importar`:** por defecto con patrones e intensidad legible. La pieza que devuelve es
  la del **código generado** (compilado otra vez), así que cada nota trae su `origen` en
  ese código. Los diagnósticos son los de la importación más los del código.
- **`/exportar`:** si el código tiene errores responde 422 con los diagnósticos.

Códigos de respuesta: los errores del usuario (código con errores, MIDI dañado) responden
**200** con los diagnósticos, para que el editor los muestre. **400**: petición mal formada
(falta el JSON o el archivo, valores imposibles). **413**: más de 5 MB. **422**:
`/exportar` con errores. En todos los casos de error el cuerpo es
`{"diagnosticos": [...]}`.
