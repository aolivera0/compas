// Himno de la Alegría — Ludwig van Beethoven, Sinfonía n.º 9 (dominio público).
// Arreglo sencillo: melodía y acompañamiento en acordes.

título "Himno de la Alegría"
autor "Ludwig van Beethoven"
tempo 108
compás 4/4
tonalidad do mayor

patrón inicio {
  mi4:negra mi4 fa4 sol4 | sol4 fa4 mi4 re4 | do4 do4 re4 mi4 |
}

patrón puente {
  re4:negra re4 mi4 do4 |
  re4 mi4:corchea fa4 mi4:negra do4 |
  re4 mi4:corchea fa4 mi4:negra re4 |
  do4 re4 sol3:blanca |
}

patrón acorde_do  { [do3 mi3 sol3]:redonda | }
patrón acorde_sol { [sol2 si2 re3]:redonda | }

pista melodia (piano) {
  dinámica mp
  inicio  mi4:negra. re4:corchea re4:blanca |
  inicio  re4:negra. do4:corchea do4:blanca |

  dinámica mf
  puente

  crescendo f {
    inicio  re4:negra. do4:corchea do4:blanca> |
  }
}

pista acompañamiento (piano) {
  dinámica p
  acorde_do  acorde_sol acorde_do acorde_sol
  acorde_do  acorde_sol acorde_do acorde_do
  acorde_sol acorde_do  acorde_sol acorde_sol
  crescendo mf {
    acorde_do acorde_sol acorde_do
  }
  [do3@60 mi3@60 sol3@60 do4@75]:redonda |
}
