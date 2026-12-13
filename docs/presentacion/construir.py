"""Construye docs/presentacion.pdf a partir de presentacion.html.

Pasos:
1. Abre el servidor de Compás en un puerto libre y toma una captura del editor con el
   Himno de la Alegría (editor.png).
2. Compila ejemplos/himno_alegria.cps para dibujar el piano roll de la portada.
3. Cuenta las pruebas automáticas (pruebas/probar_*.py) para la diapositiva de pruebas.
4. Pone los integrantes (la línea "Integrantes:" del README), resalta el código con el
   mismo resaltador del editor (web/editor.js) y guarda el PDF.

Necesita Playwright con Chromium (pip install playwright; playwright install chromium).
Compás se corre con el Python de .venv.

Uso, desde la raíz del proyecto:  python3 docs/presentacion/construir.py
"""
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
AQUI = Path(__file__).resolve().parent
PY = RAIZ / ".venv" / "bin" / "python"
if not PY.exists():
    PY = Path(sys.executable)


def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def esperar(url, segundos=15):
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"el servidor no respondió en {url}")


def integrantes():
    texto = (RAIZ / "README.txt").read_text(encoding="utf-8")
    m = re.search(r"^Integrantes:\s*(.+)$", texto, re.MULTILINE)
    return m.group(1).strip() if m else "(completar)"


def contar_pruebas():
    """Corre cada archivo de pruebas y cuenta las que pasan; falla si alguna no pasa."""
    total = 0
    for archivo in sorted((RAIZ / "pruebas").glob("probar_*.py")):
        salida = subprocess.run([str(PY), str(archivo)], cwd=RAIZ, capture_output=True, text=True)
        if salida.returncode != 0:
            raise RuntimeError(f"{archivo.name} tiene pruebas que fallan:\n{salida.stdout}")
        total += sum(1 for linea in salida.stdout.splitlines() if linea.startswith("ok"))
    return total


def captura_del_editor(navegador):
    puerto = puerto_libre()
    servidor = subprocess.Popen([str(PY), "-m", "compas", "servidor", "--puerto", str(puerto)],
                                cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        url = f"http://127.0.0.1:{puerto}/"
        esperar(url)
        pagina = navegador.new_page(viewport={"width": 1280, "height": 760}, device_scale_factor=2)
        # Sin código guardado (carga el himno) y sin la ayuda de la primera vez.
        pagina.add_init_script("localStorage.clear(); localStorage.setItem('compas.ayudaVista', '1');")
        pagina.goto(url)
        pagina.wait_for_function("document.getElementById('estado').textContent.includes('notas')")
        # Alejar el rollo para que se vean varios compases.
        for _ in range(3):
            pagina.click("#alejar")
        pagina.wait_for_timeout(400)
        pagina.screenshot(path=str(AQUI / "editor.png"))
        pagina.close()
    finally:
        servidor.terminate()
        servidor.wait()


def construir():
    ir = subprocess.run([str(PY), "-m", "compas", "ir", "ejemplos/himno_alegria.cps"],
                        cwd=RAIZ, check=True, capture_output=True, text=True).stdout
    pieza = json.loads(ir)
    resaltador = (RAIZ / "web" / "editor.js").read_text(encoding="utf-8").replace("export ", "")
    pruebas = contar_pruebas()

    with sync_playwright() as p:
        navegador = p.chromium.launch()
        captura_del_editor(navegador)
        pagina = navegador.new_page(viewport={"width": 1280, "height": 720})
        pagina.goto((AQUI / "presentacion.html").as_uri())
        pagina.add_script_tag(content=resaltador)
        pagina.evaluate("""([pieza, integrantes, pruebas]) => {
            for (const c of document.querySelectorAll('code.cps')) c.innerHTML = resaltar(c.textContent);
            document.querySelector('[data-integrantes]').textContent = integrantes;
            document.querySelector('[data-pruebas]').textContent = pruebas;
            dibujarRollo(pieza, 8);
        }""", [pieza, integrantes(), pruebas])
        pagina.wait_for_load_state("networkidle")
        pagina.evaluate("document.fonts.ready")
        salida = RAIZ / "docs" / "presentacion.pdf"
        pagina.pdf(path=str(salida), width="1280px", height="720px", print_background=True,
                   prefer_css_page_size=True)
        navegador.close()
    print(f"{salida.relative_to(RAIZ)} listo ({pruebas} pruebas)")


if __name__ == "__main__":
    construir()
