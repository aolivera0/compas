// Editor de Compás: une el editor de código, el piano roll, el sonido y el servidor.
//
// Sincronización:
//   código -> rollo   al escribir, se compila (POST /compilar) 250 ms después de la última
//                     tecla; si hay errores de sintaxis el rollo conserva lo último válido.
//   rollo -> código   si solo cambia la altura de una nota escrita en el código, se cambia
//                     ese texto y nada más (se conservan patrones, comentarios, ...);
//                     cualquier otra edición regenera el código (POST /generar), con
//                     "Deshacer" para volver al texto anterior.
// Las compilaciones nunca regeneran el código, así que no hay bucles.

import { Editor, resaltar } from "./editor.js";
import { PianoRoll } from "./pianoroll.js";
import { Sonido } from "./sonido.js";

const $ = (id) => document.getElementById(id);

const INSTRUMENTOS = ["piano", "marimba", "organo", "guitarra", "bajo", "violin", "viola",
  "violonchelo", "contrabajo", "coro", "trompeta", "trombon", "saxofon", "oboe", "clarinete", "flauta"];
const SOSTENIDOS = ["do", "do#", "re", "re#", "mi", "fa", "fa#", "sol", "sol#", "la", "la#", "si"];
const BEMOLES = ["do", "reb", "re", "mib", "mi", "fa", "solb", "sol", "lab", "la", "sib", "si"];
const TONALIDADES_CON_BEMOLES = {
  mayor: ["fa", "sib", "mib", "lab", "reb", "solb", "dob"],
  menor: ["re", "sol", "do", "fa", "sib", "mib", "lab"],
};
const GUARDADO = "compas.codigo";
const AYUDA_VISTA = "compas.ayudaVista";
const ESPERA_MS = 250;

const estado = {
  pieza: piezaVacia(),
  diagnosticos: [],
  pedido: 0,            // número de la última compilación pedida (descarta respuestas viejas)
  deshacer: [],         // textos anteriores a cada regeneración
  tocando: false,
  sonandoClave: "",
  uso: null,            // uso de patrón o transformación elegido desde el código
};

function piezaVacia() {
  return { config: { tempo: 100, compas: [4, 4], tonalidad: "do mayor", ppq: 480 }, pistas: [] };
}

// ───────────────────────── Componentes ─────────────────────────

// Rangos de `origen.usos`: [línea, columna, línea final, columna final], el final sin
// incluir (el cursor justo después del texto también cuenta).
const antesOIgual = (l1, c1, l2, c2) => l1 < l2 || (l1 === l2 && c1 <= c2);
const mismoRango = (u, v) => u[0] === v[0] && u[1] === v[1] && u[2] === v[2] && u[3] === v[3];

/** El uso más interno que contiene la posición (línea, columna), o null. */
function usoBajo(notas, linea, columna) {
  let mejor = null;
  for (const n of notas) {
    for (const u of n.origen?.usos || []) {
      if (!antesOIgual(u[0], u[1], linea, columna) || !antesOIgual(linea, columna, u[2], u[3])) continue;
      // El más interno empieza después (o igual) y termina antes.
      if (!mejor || antesOIgual(mejor[0], mejor[1], u[0], u[1]) && antesOIgual(u[2], u[3], mejor[2], mejor[3])) mejor = u;
    }
  }
  return mejor;
}

const sonido = new Sonido();

const editor = new Editor({
  texto: $("texto"), resaltado: $("resaltado"), marcas: $("marcas"),
  alCambiar: () => compilarLuego(),
  alMoverCursor: (linea, columna) => {
    // El cursor sobre una nota del código la elige en el rollo.
    const notas = estado.pieza.pistas.flatMap((p) => p.notas);
    const nota = notas.find((n) => n.origen &&
      n.origen.linea === linea && columna >= n.origen.columna &&
      columna <= n.origen.columna + n.origen.longitud);
    if (nota) { estado.uso = null; rollo.elegirNota(nota); marcar(); return; }
    // Sobre un uso de patrón, una transformación, un repetir o un crescendo: lleva a
    // la primera nota que produce y resalta todas.
    const uso = usoBajo(notas, linea, columna);
    if (!uso) return;
    const grupo = notas.filter((n) => n.origen?.usos?.some((u) => mismoRango(u, uso)));
    const primera = grupo.reduce((a, n) =>
      n.inicio < a.inicio || (n.inicio === a.inicio && n.altura < a.altura) ? n : a);
    estado.uso = uso;
    rollo.elegirNota(primera, true, grupo);
    marcar();
  },
});

const rollo = new PianoRoll($("lienzo-caja"), $("lienzo"), {
  alEditar: (cambio) => editado(cambio),
  alEscuchar: (altura, instrumento) => sonido.escuchar(altura, instrumento),
  alCursor: () => { if (!estado.tocando) $("reloj").textContent = reloj(rollo.cursor); },
  alElegirPista: (i) => { $("pista").value = String(i); mostrarInstrumento(); },
  alElegirNota: () => marcar(),
  alNecesitarPista: () => pistaElegida() ?? nuevaPista(),
});

// ───────────────────────── Servidor ─────────────────────────

async function enviar(ruta, cuerpo) {
  const respuesta = await fetch(ruta, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo),
  });
  let datos = null;
  try { datos = await respuesta.json(); } catch { /* sin JSON */ }
  return { ok: respuesta.ok, datos };
}

function sinServidor() {
  ponerEstado("No hay conexión con el servidor. Ábrelo con: python -m compas servidor", "con-errores");
}

// ───────────────────────── Compilación ─────────────────────────

let temporizador = null;

function compilarLuego(inmediato = false) {
  clearTimeout(temporizador);
  ponerEstado("Compilando…");
  temporizador = setTimeout(compilar, inmediato ? 0 : ESPERA_MS);
}

async function compilar() {
  const codigo = editor.valor;
  localStorage.setItem(GUARDADO, codigo);
  const pedido = ++estado.pedido;
  if (!codigo.trim()) { aplicar(piezaVacia(), []); return; }
  try {
    const { datos } = await enviar("/compilar", { codigo });
    if (pedido !== estado.pedido) return;          // ya hay una compilación más nueva
    if (datos.pistas) aplicar({ config: datos.config, pistas: datos.pistas }, datos.diagnosticos);
    else aplicar(null, datos.diagnosticos);          // errores de sintaxis: el rollo no cambia
  } catch {
    if (pedido === estado.pedido) sinServidor();
  }
}

/** Muestra una pieza (o conserva la actual si es null) y sus diagnósticos. */
function aplicar(pieza, diagnosticos) {
  if (pieza) {
    estado.pieza = pieza;
    rollo.poner(pieza);
    listarPistas();
    // El cambio (notas o tempo) se oye sin volver a tocar, y el reloj usa el tempo nuevo.
    if (estado.tocando) sonido.cambiar(pieza);
    else $("reloj").textContent = reloj(rollo.cursor);
  }
  estado.diagnosticos = diagnosticos;
  mostrarMensajes();
  marcar();
  resumir();
}

// ───────────────────────── Diagnósticos ─────────────────────────

function resumir() {
  const cuenta = (tipo) => estado.diagnosticos.filter((d) => d.tipo === tipo).length;
  const errores = cuenta("error"), advertencias = cuenta("advertencia");
  const partes = [];
  if (errores) partes.push(`${errores} ${errores === 1 ? "error" : "errores"}`);
  if (advertencias) partes.push(`${advertencias} ${advertencias === 1 ? "advertencia" : "advertencias"}`);
  const notas = estado.pieza.pistas.reduce((s, p) => s + p.notas.length, 0);
  const pistas = estado.pieza.pistas.length;
  const resumen = `${pistas} ${pistas === 1 ? "pista" : "pistas"}, ${notas} notas`;
  if (errores) ponerEstado(`${partes.join(" y ")}. ${resumen}.`, "con-errores");
  else ponerEstado(`${partes.length ? partes.join(" y ") : "Sin errores"}. ${resumen}.`);
}

function mostrarMensajes() {
  const lista = $("mensajes");
  lista.replaceChildren(...estado.diagnosticos.map((d) => {
    const li = document.createElement("li");
    li.className = d.tipo;
    li.tabIndex = 0;
    const donde = document.createElement("span");
    donde.className = "donde";
    donde.textContent = d.linea ? `línea ${d.linea}` : "programa";
    const texto = document.createElement("span");
    texto.textContent = d.mensaje;
    li.append(donde, texto);
    const ir = () => { if (d.linea) editor.ir(d.linea, d.columna || 1, d.longitud || 1); };
    li.addEventListener("click", ir);
    li.addEventListener("keydown", (e) => { if (e.key === "Enter") ir(); });
    return li;
  }));
}

/** Subrayados en el código, notas en rojo y compases sombreados en el rollo. */
function marcar() {
  const marcas = estado.diagnosticos.filter((d) => d.linea && d.columna)
    .map((d) => ({ ...d, clase: `m-${d.tipo}` }));
  const conError = new Set();
  const lugares = new Set(estado.diagnosticos.filter((d) => d.tipo !== "info" && d.columna)
    .map((d) => `${d.linea}:${d.columna}`));
  for (const pista of estado.pieza.pistas) {
    for (const n of pista.notas) {
      if (n.origen && lugares.has(`${n.origen.linea}:${n.origen.columna}`)) conError.add(n);
      if (n.origen && (rollo.sonando.has(n))) marcas.push({ ...n.origen, clase: "m-suena" });
    }
  }
  if (rollo.seleccion?.origen) marcas.push({ ...rollo.seleccion.origen, clase: "m-elegida" });
  const u = rollo.seleccion && rollo.grupo.size ? estado.uso : null;
  if (u) marcas.push({ linea: u[0], columna: u[1], lineaFin: u[2], columnaFin: u[3], clase: "m-elegida" });
  const compases = new Set(estado.diagnosticos.filter((d) => d.tipo === "error" && d.compas)
    .map((d) => d.compas));
  editor.marcar(marcas);
  rollo.marcar(conError, compases);
}

// ───────────────────────── Edición desde el rollo ─────────────────────────

function nombreNota(altura, bemoles) {
  return `${(bemoles ? BEMOLES : SOSTENIDOS)[altura % 12]}${Math.floor(altura / 12) - 1}`;
}

function usaBemoles(textoOriginal) {
  if (/^(do|re|mi|fa|sol|la|si)b/.test(textoOriginal)) return true;
  if (/^(do|re|mi|fa|sol|la|si)#/.test(textoOriginal)) return false;
  const [tonica, modo] = (estado.pieza.config.tonalidad || "do mayor").split(" ");
  return (TONALIDADES_CON_BEMOLES[modo] || []).includes(tonica);
}

async function editado(cambio) {
  const { nota } = cambio;
  const o = nota.origen;
  if (cambio.tipo === "altura" && o && !o.transformada) {
    // Solo cambió la altura de una nota escrita: se cambia ese texto y nada más.
    const original = editor.fragmento(o.linea, o.columna, o.longitud);
    if (/^(do|re|mi|fa|sol|la|si)[#b]?\d$/.test(original)) {
      const nuevo = nombreNota(nota.altura, usaBemoles(original));
      editor.reemplazar(o.linea, o.columna, o.longitud, nuevo);
      nota.origen = { ...o, longitud: nuevo.length };
      avisar(o.patron ? `Cambiaste una nota del patrón «${o.patron}»: cambia en todas sus apariciones.` : "");
      compilarLuego(true);
      return;
    }
  }
  await regenerar();
}

/** Escribe todo el código de nuevo a partir de la pieza del rollo. */
async function regenerar() {
  const pieza = structuredClone(estado.pieza);
  // Todas las pistas terminan en el mismo compás completo.
  const [num, den] = pieza.config.compas;
  const compas = num * 1920 / den;
  const fin = Math.max(0, ...pieza.pistas.flatMap((p) => p.notas.map((n) => n.inicio + n.duracion)));
  for (const p of pieza.pistas) p.duracion = Math.ceil(fin / compas) * compas;
  pieza.pistas = pieza.pistas.filter((p) => p.notas.length);
  pieza.opciones = { intensidad: "exacta" };
  ponerEstado("Escribiendo el código…");
  try {
    const { ok, datos } = await enviar("/generar", pieza);
    if (!ok) { avisar(datos?.diagnosticos?.[0]?.mensaje || "No se pudo escribir el código."); return; }
    guardarParaDeshacer();
    editor.poner(datos.codigo);
    avisar("El código se reescribió a partir del piano roll.", true);
    compilarLuego(true);
  } catch {
    sinServidor();
  }
}

function guardarParaDeshacer() {
  estado.deshacer.push(editor.valor);
  if (estado.deshacer.length > 30) estado.deshacer.shift();
}

function avisar(texto, conDeshacer = false) {
  $("aviso").textContent = texto;
  $("deshacer").hidden = !(conDeshacer && estado.deshacer.length);
}

$("deshacer").addEventListener("click", () => {
  const anterior = estado.deshacer.pop();
  if (anterior === undefined) return;
  editor.poner(anterior);
  avisar("");
  compilarLuego(true);
});

// ───────────────────────── Pistas ─────────────────────────

function pistaElegida() { return estado.pieza.pistas[rollo.pistaElegida] ?? null; }

function listarPistas() {
  const select = $("pista");
  select.replaceChildren(...estado.pieza.pistas.map((p, i) => new Option(p.nombre, String(i))));
  select.disabled = !estado.pieza.pistas.length;
  if (estado.pieza.pistas.length) select.value = String(rollo.pistaElegida);
  mostrarInstrumento();
}

function mostrarInstrumento() {
  const pista = pistaElegida();
  if (pista) $("instrumento").value = INSTRUMENTOS.includes(pista.instrumento) ? pista.instrumento : "piano";
}

function nuevaPista() {
  const usados = new Set(estado.pieza.pistas.map((p) => p.nombre));
  let nombre = usados.size ? "voz" : "melodia";
  for (let k = 2; usados.has(nombre); k++) nombre = `voz${k}`;
  const pista = { nombre, instrumento: $("instrumento").value || "piano", duracion: 0, notas: [] };
  estado.pieza.pistas.push(pista);
  rollo.poner(estado.pieza);
  rollo.elegirPista(estado.pieza.pistas.length - 1);
  listarPistas();
  avisar(`Pista «${nombre}» creada: haz clic en el papel para ponerle notas.`);
  return pista;
}

$("instrumento").replaceChildren(...INSTRUMENTOS.map((i) => new Option(i, i)));
$("pista").addEventListener("change", (e) => { rollo.elegirPista(Number(e.target.value)); mostrarInstrumento(); });
$("nueva-pista").addEventListener("click", () => nuevaPista());
$("instrumento").addEventListener("change", (e) => {
  const pista = pistaElegida();
  if (!pista || pista.instrumento === e.target.value) return;
  pista.instrumento = e.target.value;
  if (pista.notas.length) regenerar();
});
$("figura").addEventListener("change", (e) => { rollo.figura = Number(e.target.value); });
$("acercar").addEventListener("click", () => rollo.zoom(1.25));
$("alejar").addEventListener("click", () => rollo.zoom(0.8));

// ───────────────────────── Reproducción ─────────────────────────

function reloj(tick) {
  const { tempo = 100, ppq = 480 } = estado.pieza.config;
  const s = Math.floor(tick * 60 / (tempo * ppq));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function tocar() {
  if (!estado.pieza.pistas.some((p) => p.notas.length)) { avisar("No hay notas para tocar."); return; }
  sonido.tocar(estado.pieza, rollo.cursor);
  estado.tocando = true;
  $("tocar").textContent = "Parar";
  $("tocar").setAttribute("aria-pressed", "true");
  requestAnimationFrame(animar);
}

function parar() {
  sonido.detener();
  estado.tocando = false;
  estado.sonandoClave = "";
  $("tocar").textContent = "Tocar";
  $("tocar").setAttribute("aria-pressed", "false");
  $("reloj").textContent = reloj(rollo.cursor);
  rollo.ponerSonando(new Set(), null);
  rollo.irA(rollo.cursor);               // la vista vuelve a donde empezó a tocar
  marcar();
}

function animar() {
  if (!estado.tocando) return;
  if (sonido.terminado) { parar(); return; }
  const t = sonido.tick;
  const sonando = new Set();
  for (const p of estado.pieza.pistas) {
    for (const n of p.notas) if (n.inicio <= t && t < n.inicio + n.duracion) sonando.add(n);
  }
  rollo.ponerSonando(sonando, t);
  $("reloj").textContent = reloj(t);
  // Las marcas del código solo se repintan cuando cambia lo que suena.
  const clave = [...sonando].map((n) => n.origen ? `${n.origen.linea}:${n.origen.columna}` : "").join(",");
  if (clave !== estado.sonandoClave) { estado.sonandoClave = clave; marcar(); }
  requestAnimationFrame(animar);
}

$("tocar").addEventListener("click", () => (estado.tocando ? parar() : tocar()));
document.addEventListener("keydown", (e) => {
  if (e.key === "F1") { e.preventDefault(); abrirAyuda(); return; }
  if ($("ayuda").open) return;
  const enCampo = e.target.closest?.("textarea, input, select, button");
  if (e.key === " " && !enCampo) { e.preventDefault(); estado.tocando ? parar() : tocar(); }
  // Inicio y Fin también fuera del piano roll (dentro, los maneja él).
  if (!enCampo && !e.target.closest?.("#lienzo-caja")) {
    if (e.key === "Home") { e.preventDefault(); rollo.irAlInicio(); }
    if (e.key === "End") { e.preventDefault(); rollo.irAlFinal(); }
  }
});

// ───────────────────────── Ayuda ─────────────────────────

for (const codigo of document.querySelectorAll("#ayuda code.cps")) {
  codigo.innerHTML = resaltar(codigo.textContent);
}

function abrirAyuda() {
  const ayuda = $("ayuda");
  if (!ayuda.open) ayuda.showModal();
  localStorage.setItem(AYUDA_VISTA, "1");
}

$("abrir-ayuda").addEventListener("click", abrirAyuda);
// Un clic fuera de la ventana (en el fondo oscuro) la cierra.
$("ayuda").addEventListener("click", (e) => { if (e.target === $("ayuda")) $("ayuda").close(); });
$("ayuda").addEventListener("close", () => $("abrir-ayuda").focus());

// ───────────────────────── MIDI y ejemplos ─────────────────────────

$("abrir").addEventListener("click", () => $("archivo").click());
$("archivo").addEventListener("change", async (e) => {
  const archivo = e.target.files[0];
  e.target.value = "";
  if (!archivo) return;
  ponerEstado(`Importando ${archivo.name}…`);
  const formulario = new FormData();
  formulario.append("archivo", archivo);
  try {
    const datos = await (await fetch("/importar", { method: "POST", body: formulario })).json();
    if (estado.tocando) parar();
    if (!datos.codigo) { aplicar(null, datos.diagnosticos || []); return; }
    guardarParaDeshacer();
    estado.pedido++;                       // descarta compilaciones pendientes del texto anterior
    editor.poner(datos.codigo);
    localStorage.setItem(GUARDADO, datos.codigo);
    rollo.centrado = false;
    aplicar({ config: datos.config, pistas: datos.pistas }, datos.diagnosticos);
    const patrones = (datos.codigo.match(/^patrón /gm) || []).length;
    avisar(`${archivo.name} importado${patrones ? ` con ${patrones} patrones detectados` : ""}.`, true);
  } catch {
    sinServidor();
  }
});

$("descargar").addEventListener("click", async () => {
  try {
    const respuesta = await fetch("/exportar", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ codigo: editor.valor }),
    });
    if (!respuesta.ok) {
      const datos = await respuesta.json();
      aplicar(null, datos.diagnosticos || []);
      avisar("Corrige los errores para descargar el MIDI.");
      return;
    }
    const nombre = /filename="([^"]+)"/.exec(respuesta.headers.get("Content-Disposition") || "")?.[1] || "compas.mid";
    const enlace = document.createElement("a");
    enlace.href = URL.createObjectURL(await respuesta.blob());
    enlace.download = nombre;
    enlace.click();
    setTimeout(() => URL.revokeObjectURL(enlace.href), 1000);
    avisar(`Descargado ${nombre}.`);
  } catch {
    sinServidor();
  }
});

let ejemplos = [];
$("ejemplos").addEventListener("change", (e) => {
  const ejemplo = ejemplos.find((x) => x.nombre === e.target.value);
  if (!ejemplo) return;
  if (estado.tocando) parar();
  guardarParaDeshacer();
  editor.poner(ejemplo.codigo);
  rollo.centrado = false;
  avisar(`Ejemplo «${ejemplo.nombre}» cargado.`, true);
  compilarLuego(true);
});

// ───────────────────────── Inicio ─────────────────────────

function ponerEstado(texto, clase = "") {
  const el = $("estado");
  el.textContent = texto;
  el.className = clase;
}

async function iniciar() {
  try {
    ejemplos = await (await fetch("/ejemplos")).json();
    $("ejemplos").append(...ejemplos.map((x) => new Option(x.nombre.replaceAll("_", " "), x.nombre)));
  } catch {
    sinServidor();
  }
  const guardado = localStorage.getItem(GUARDADO);
  const inicial = guardado ?? ejemplos.find((x) => x.nombre === "himno_alegria")?.codigo ?? "";
  editor.poner(inicial);
  compilarLuego(true);
  if (!localStorage.getItem(AYUDA_VISTA)) abrirAyuda();     // la primera vez
}

iniciar();
