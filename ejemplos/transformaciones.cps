// Las transformaciones de Compás aplicadas a un motivo corto.
// Se pueden anidar y aplicar a patrones o a bloques escritos en el momento.

título "Transformaciones"
tempo 120
compás 4/4
tonalidad do mayor

patrón motivo { do4:corchea re4 mi4 fa4 sol4:negra mi4 }

pista tema (piano) {
  motivo |                               // original
  transponer(motivo, +5) |               // una cuarta arriba
  transponer(motivo, -12) |              // una octava abajo
  retrogradar(motivo) |                  // de atrás hacia adelante
  invertir(motivo) |                     // intervalos reflejados
  aumentar(motivo) |                     // el doble de largo: 2 compases
  disminuir(motivo) disminuir(retrogradar(motivo)) |
  transponer({ do4:blanca mi4 }, +7) |   // bloque escrito en el momento
  crescendo ff {
    repetir 2 { [do4 mi4 sol4]:negra> [do4 mi4 sol4]:corchea silencio }
  } |
  [do4 mi4 sol4 do5@110]:redonda |
}
