// ===============================
// CARGA DE DATOS
// ===============================

// JSON incrustado por el plugin
const data = JSON.parse(document.getElementById("articulos-data").textContent);

// Template HTML del artículo
const tpl = document.getElementById("articulo-template").innerHTML;

// Contenedor de resultados
const contenedor = document.getElementById("resultados");

// Controles del panel de filtros
const filtroCategoria = document.getElementById("filtro-categoria");
const filtroEtiquetas = document.getElementById("filtro-etiquetas");
const filtroVersion = document.getElementById("filtro-version");
const filtroFechaDesde = document.getElementById("filtro-fecha-desde");
const filtroFechaHasta = document.getElementById("filtro-fecha-hasta");


// ===============================
// UTILIDADES
// ===============================

// Convierte "1.2.3" → [1,2,3]
function parseVersion(v) {
    if (!v) return null;
    return v.replace(/^v/, "").split(".").map(n => parseInt(n));
}

// Compara dos versiones
function compareVersions(a, b) {
    const A = parseVersion(a);
    const B = parseVersion(b);
    if (!A || !B) return 0;

    const len = Math.max(A.length, B.length);
    for (let i = 0; i < len; i++) {
        const x = A[i] || 0;
        const y = B[i] || 0;
        if (x < y) return -1;
        if (x > y) return 1;
    }
    return 0;
}

// Evalúa expresiones como ">1.2", "<=2.0", "1.2..4.5"
function versionMatches(version, filtro) {
    if (!filtro) return true;

    // Rango: 1.2..4.5
    if (filtro.includes("..")) {
        const [min, max] = filtro.split("..");
        return compareVersions(version, min) >= 0 &&
               compareVersions(version, max) <= 0;
    }

    // Operadores
    const m = filtro.match(/^(>=|<=|>|<)?\s*(.*)$/);
    if (!m) return true;

    const op = m[1];
    const val = m[2];

    switch (op) {
        case ">":  return compareVersions(version, val) > 0;
        case "<":  return compareVersions(version, val) < 0;
        case ">=": return compareVersions(version, val) >= 0;
        case "<=": return compareVersions(version, val) <= 0;
        default:   return compareVersions(version, val) === 0;
    }
}


// ===============================
// RENDERIZADO
// ===============================

function render(articulos) {
    contenedor.innerHTML = "";

    articulos.forEach(a => {
        let html = tpl
            .replace(/{{ titulo }}/g, a.titulo)
            .replace(/{{ categoria }}/g, a.categoria || "")
            .replace(/{{ version }}/g, a.version || "")
            .replace(/{{ fecha }}/g, a.fecha || "")
            .replace(/{{ url }}/g, a.url);

        const div = document.createElement("div");
        div.className = "articulo";
        div.innerHTML = html;
        contenedor.appendChild(div);
    });
}


// ===============================
// FILTRADO
// ===============================

function aplicarFiltros() {
    let lista = [...data];

    // Categoría
    const cat = filtroCategoria?.value;
    if (cat) {
        lista = lista.filter(a => a.categoria === cat);
    }

    // Etiquetas (múltiples)
    if (filtroEtiquetas) {
        const seleccionadas = [...filtroEtiquetas.selectedOptions].map(o => o.value);
        if (seleccionadas.length > 0) {
            lista = lista.filter(a =>
                seleccionadas.every(tag => a.etiquetas.includes(tag))
            );
        }
    }

    // Versión
    const v = filtroVersion?.value;
    if (v) {
        lista = lista.filter(a => versionMatches(a.version, v));
    }

    // Fecha desde
    if (filtroFechaDesde?.value) {
        lista = lista.filter(a => a.fecha >= filtroFechaDesde.value);
    }

    // Fecha hasta
    if (filtroFechaHasta?.value) {
        lista = lista.filter(a => a.fecha <= filtroFechaHasta.value);
    }

    render(lista);
}


// ===============================
// EVENTOS
// ===============================

[filtroCategoria, filtroEtiquetas, filtroVersion, filtroFechaDesde, filtroFechaHasta]
    .filter(Boolean)
    .forEach(ctrl => ctrl.addEventListener("change", aplicarFiltros));


// ===============================
// INICIALIZACIÓN
// ===============================

aplicarFiltros();