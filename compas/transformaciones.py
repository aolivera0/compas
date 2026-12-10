"""Transformaciones musicales sobre fragmentos ya expandidos.

PENDIENTE. Un fragmento es una lista de notas con inicio relativo (desde 0) y
su duración total (incluye silencios). Cada función devuelve un fragmento nuevo:

- transponer(f, n): suma n semitonos a cada altura.
- retrogradar(f):   cada nota pasa a empezar en duracion - fin.
- invertir(f):      refleja las alturas respecto a la primera nota: 2*a0 - a.
- aumentar(f):      duplica inicios y duraciones.
- disminuir(f):     divide inicios y duraciones entre 2.
"""
