# Guion de la sustentación

El enunciado da **5 minutos** para la presentación y **3 minutos** para la
demostración. El guion está pensado para **4:35** de presentación, así quedan 25
segundos de margen, y **2:40** de demostración.

| Quién        | Diapositivas                                    | Tiempo | Debe terminar en |
|--------------|-------------------------------------------------|--------|------------------|
| Integrante 1 | 1 a 4: portada, motivación, antecedentes, objetivo | 1:30 | 1:30 |
| Integrante 2 | 5 a 7: propuesta e implementación               | 1:35   | 3:05             |
| Integrante 3 | 8 a 11: de MIDI a código, pruebas, conclusiones | 1:30   | 4:35             |
| Integrante 2 | 12: demostración                                | 2:40   | 7:15             |

Para controlar el tiempo, quien no está hablando lleva el cronómetro y mira la última
columna. Si van atrasados, en la diapositiva 3 se nombran las herramientas sin
explicarlas y en la 9 se dice solo la primera viñeta.

Los textos de abajo son una guía y no hay que leerlos. Cada uno tiene unas 70 palabras
por cada 30 segundos.

---

## Integrante 1: el problema y el objetivo (1:30)

**1. Portada (0:10).** Buenos días. Somos Angel, Santiago y Juan Felipe y les presentamos Compás, un
lenguaje para escribir música como si fuera un programa.

**2. Motivación (0:35).** Hoy la música en el computador se guarda en archivos MIDI,
el formato que usan los teclados y los programas de música. A la izquierda está cómo
guarda un MIDI el primer compás de un minueto: diez mensajes llenos de números, que
nadie puede leer. Y si se edita con un programa, es con el ratón, nota por nota: lo
que se repite hay que copiarlo, y no se pueden comparar dos versiones. A la derecha
está ese mismo compás en Compás: una línea que se lee.

**3. Antecedentes (0:25).** Ya hay herramientas parecidas. LilyPond convierte texto
en partituras, Alda y Sonic Pi convierten código en sonido, y MuseScore es un editor
con ratón. Pero todas van en un solo sentido: ninguna toma un MIDI que ya existe y lo
convierte en código que se pueda seguir editando.

**4. Objetivo (0:20).** Por eso nuestro objetivo fue un lenguaje para tres cosas:
escribir música y convertirla en MIDI, importar un MIDI y obtener código legible, y
editar con el código y con el piano roll a la vez. [Integrante 2] les cuenta qué
construimos.

## Integrante 2: qué es y cómo funciona (1:35)

**5. Propuesta: el editor (0:30).** Esto es Compás. A la izquierda se escribe el
código; a la derecha está el piano roll, donde cada nota es una barra: más arriba es
más aguda y más larga dura más. Con *Tocar* se oye en el navegador, y la nota que suena
se marca en los dos lados. Lo que se cambia en uno aparece en el otro.

**6. Propuesta: el lenguaje (0:30).** El lenguaje está en español. Una nota es su
nombre y su octava, como mi4. La duración se escribe una vez y las siguientes la
heredan. Una frase que se repite se escribe una vez como *patrón* y después se usa por
su nombre. Se puede transponer, o sea tocarla más aguda o más grave, repetir y hacer
crescendos. Las barras marcan los compases, y Compás revisa que estén completos.

**7. Implementación (0:35).** Por dentro son cuatro pasos. Primero, una gramática que
escribimos para ANTLR 4 dice qué textos son válidos y convierte el código en un árbol.
Segundo, un *Visitor* recorre ese árbol y saca la lista de notas. Tercero, se revisa la
pieza, por ejemplo compases incompletos o notas que el instrumento no alcanza, y se
explica en español. Cuarto, se escribe el MIDI y el editor lo dibuja y lo toca. La
clave es que cada nota recuerda dónde está escrita; por eso las dos vistas siempre
coinciden. [Integrante 3] sigue con el camino de vuelta.

## Integrante 3: de MIDI a código, pruebas y cierre (1:30)

**8. De MIDI a código (0:30).** Ir de MIDI a código fue lo más difícil. Compás
reconoce los acordes, separa las voces y busca los compases que se repiten para
ponerles nombre, y junta los silencios largos. Con una canción real de karaoke, de casi 1800 notas, el código pasa de
707 líneas a 375, con 19 patrones y 50 repeticiones.

**9. Pruebas (0:30).** Para comprobar que funciona hay 158 pruebas automáticas. La
más importante es la ida y vuelta: pasar de código a MIDI y de vuelta a código da
exactamente las mismas notas, también con MIDIs que no hicimos nosotros. Y cuando hay
un error, el mensaje dice en español dónde está y qué pasa.

**10. Conclusiones (0:25).** Concluimos que escribir música como código permite
nombrar, repetir y transformar, como en cualquier lenguaje de programación. Lo difícil
no fue compilar a MIDI, sino lo contrario: generar código que una persona quiera leer.
A futuro queremos tresillos, batería y exportar a partitura.

**11. Referencias (0:05).** Estas son nuestras referencias. Ahora les mostramos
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
