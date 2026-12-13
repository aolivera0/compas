# Guion de la sustentación

El enunciado da **5 minutos** para la presentación y **3 minutos** para la
demostración. El guion está pensado para **4:30** de presentación, así quedan 30
segundos de margen, y **2:40** de demostración.

| Quién        | Diapositivas                                          | Tiempo | Debe terminar en |
|--------------|-------------------------------------------------------|--------|------------------|
| Integrante 1 | 1 a 5: portada, motivación, antecedentes, objetivo, editor | 1:45 | 1:45 |
| Integrante 2 | 6 a 8: el lenguaje, la gramática y cómo funciona      | 1:30   | 3:15             |
| Integrante 3 | 9 a 12: de MIDI a código, pruebas, conclusiones       | 1:15   | 4:30             |
| Integrante 2 | 13: demostración                                      | 2:40   | 7:10             |

Para controlar el tiempo, quien no está hablando lleva el cronómetro y mira la última
columna. Si van atrasados: en la diapositiva 3 se nombran las herramientas sin
explicarlas, en la 7 se omite el mensaje de error y en la 10 se dice solo la primera
idea.

Los textos de abajo son una guía y no hay que leerlos. Cada uno tiene unas 70 palabras
por cada 30 segundos.

---

## Integrante 1: el problema y la propuesta (1:45)

**1. Portada (0:10).** Buenos días. Somos Angel, Santiago y Juan Felipe y les
presentamos Compás, un lenguaje para escribir música como si fuera un programa.

**2. Motivación (0:30).** Hoy la música en el computador se guarda en archivos MIDI. A
la izquierda está cómo guarda un MIDI el primer compás de un minueto: diez mensajes
llenos de números, que nadie puede leer. Y si se edita con un programa, es nota por
nota con el ratón, copiando lo que se repite. A la derecha está ese mismo compás en
Compás: una línea que se lee.

**3. Antecedentes (0:20).** Ya hay herramientas parecidas: LilyPond hace partituras
desde texto, Alda y Sonic Pi convierten código en sonido, y MuseScore se usa con el
ratón. Pero todas van en un solo sentido: ninguna convierte un MIDI que ya existe en
código que se pueda seguir editando.

**4. Objetivo (0:20).** Por eso nuestro objetivo fue un lenguaje para tres cosas:
escribir música y convertirla en MIDI, importar un MIDI y obtener código legible, y
editar con el código y con el piano roll a la vez.

**5. Propuesta: el editor (0:25).** Esto es Compás. A la izquierda se escribe el
código; a la derecha está el piano roll, donde cada nota es una barra: más arriba es
más aguda y más larga dura más. Con *Tocar* se oye en el navegador, y lo que se cambia
en un lado aparece en el otro. [Integrante 2] les cuenta cómo es el lenguaje.

## Integrante 2: el lenguaje, la gramática y cómo funciona (1:30)

**6. Propuesta: el lenguaje (0:25).** El lenguaje está en español. Una nota es su
nombre y su octava, como mi4, y la duración se escribe una vez. Una frase que se
repite se escribe una vez como *patrón* y se usa por su nombre; también se puede
transponer, repetir y hacer crescendos. Las barras marcan los compases.

**7. La gramática (0:40).** Para que el computador entienda este lenguaje escribimos
una gramática para ANTLR 4. A la izquierda hay un pedazo: dice, por ejemplo, que una
pista tiene un nombre y un bloque entre llaves, y que una nota es una altura con una
duración opcional. Con estas 191 líneas, ANTLR genera unas 2300 líneas de Python: el
lexer, que corta el texto en piezas, y el parser, que arma un árbol como el de la
derecha. Y si el texto no encaja, el error se traduce al español y dice dónde está.

**8. Cómo funciona (0:25).** Con el árbol listo siguen tres pasos. Un *Visitor* lo
recorre y saca las notas, con un método por cada etiqueta de la gramática. Luego se
revisa la pieza y se escribe el MIDI. Cada nota recuerda dónde está escrita; por eso
el código y el piano roll coinciden. [Integrante 3] sigue con el camino de vuelta.

## Integrante 3: de MIDI a código, pruebas y cierre (1:15)

**9. De MIDI a código (0:25).** Ir de MIDI a código fue lo más difícil. Compás
reconoce acordes, separa voces, pone nombre a lo que se repite y junta los silencios
largos. Con una canción real de karaoke, de casi 1800 notas, el código pasa de 707
líneas a 375, con 19 patrones y 50 repeticiones.

**10. Pruebas (0:25).** Hay más de 150 pruebas automáticas. La más importante es la
ida y vuelta: de código a MIDI y de vuelta a código salen exactamente las mismas
notas, también con MIDIs que no hicimos nosotros. Y cuando hay un error, el mensaje
dice en español dónde está y qué pasa.

**11. Conclusiones (0:20).** Escribir música como código permite nombrar, repetir y
transformar, como en cualquier lenguaje. Lo difícil no fue compilar a MIDI, sino lo
contrario: generar código que una persona quiera leer. A futuro queremos tresillos,
batería y exportar a partitura.

**12. Referencias (0:05).** Estas son nuestras referencias. Ahora les mostramos
Compás funcionando.

---

## Demostración (2:40, Integrante 2 en el computador)

Antes de empezar:

- Tener el servidor corriendo con `.venv/bin/python -m compas servidor` y el editor
  abierto en otra pestaña.
- Tener el volumen alto.
- Saber dónde está `ejemplos/midi/minueto_en_sol.mid`.
- Probar una vez el recorrido completo con cronómetro.

1. **Escribir y oír (40 s).**
   - En *Ejemplo*, elegir *himno alegria* y tocar unos segundos. Barra espaciadora
     para parar.
   - En el `patrón inicio`, cambiar el primer `mi4` por `sol4`: la nota sube en el
     piano roll.
   - Tocar otra vez.
2. **Un error (30 s).**
   - Borrar una nota de esa misma línea. El compás se subraya en el código, se
     sombrea en el piano roll y el mensaje aparece abajo.
   - Leer el mensaje y deshacer con Ctrl+Z.
3. **Editar en el piano roll (40 s).**
   - Arrastrar una nota hacia arriba: en el código cambia solo ese nombre.
   - Hacer clic en un espacio vacío para agregar una nota: el código se reescribe.
   - Pulsar *Deshacer*.
4. **Importar un MIDI (50 s).**
   - *Abrir MIDI* y elegir el minueto.
   - Mostrar el `patrón motivo_1` y dónde se usa.
   - Tocar unos segundos.
