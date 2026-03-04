"""
Plugin FiltradoPlugin para MkDocs
---------------------------------

Este plugin genera una página de filtrado dinámico de artículos del sitio.
Su función es:

1. Recorrer todas las páginas del sitio y detectar cuáles son artículos.
2. Extraer metadatos relevantes (categoría, etiquetas, versión, fecha…).
3. Normalizar la versión:
     - Si es el index.md raíz → se ignora (no es un artículo real).
     - Si no tiene 'version:' → se asigna 'v1'.
     - Si tiene 'version:' → se usa tal cual.
4. Construir un JSON compacto con todos los artículos.
5. Generar la página /filtrar/ sustituyendo su contenido por:
   - un panel de filtros (categorías, etiquetas…)
   - un <template> HTML para renderizar artículos
   - el JSON incrustado
   - un contenedor vacío donde el JS insertará los resultados

El filtrado NO lo hace el plugin: lo hace un script JS en el navegador.
El plugin solo prepara los datos y la estructura HTML.

Configuración en mkdocs.yml:

plugins:
  - filtrado:
      template: docs/filtrar/articulo.md
      output_page: filtrar/index.md

"""

from mkdocs.plugins import BasePlugin
from mkdocs.structure.pages import Page
from jinja2 import Template
import json
import os
import shutil


class FiltradoPlugin(BasePlugin):
    """
    Plugin principal para generar la página de filtrado.

    Parámetros configurables:
    - template: ruta al template Markdown del artículo (docs/filtrar/articulo.md)
    - output_page: página que se debe transformar (filtrar/index.md)
    """

    config_scheme = (
        ('template', str),
        ('output_page', str),
    )

    def on_config(self, config):
        """
        Inicializa la lista donde iremos acumulando los artículos detectados.

        Se ejecuta una vez al inicio del proceso de build.
        """
        self.articulos = []
        return config

    def on_page_markdown(self, markdown, page, config, files):
        """
        Se ejecuta para cada página Markdown ANTES de convertirla a HTML.

        Aquí detectamos si la página pertenece a la carpeta 'articulos/'
        y, si es así, extraemos sus metadatos y la añadimos a la lista.

        También aplicamos la lógica de versiones:
        - Ignorar index.md raíz.
        - Si no tiene versión → v1.
        - Si tiene versión → usarla tal cual.
        """

        # Ignorar el index.md raíz (puntero a la última versión)
        if page.file.src_path == "index.md":
            return markdown

        # Detectamos artículos por su ruta
        if page.file.src_path.startswith("articulos/"):
            meta = page.meta or {}

            # Normalización de versión
            version = meta.get("version")
            if not version:
                version = "v1"

            articulo = {
                "id": page.file.src_path,     # identificador único
                "titulo": page.title,         # título visible
                "url": page.url,              # URL final del artículo
                "categoria": meta.get("categoria"),
                "etiquetas": meta.get("etiquetas", []),
                "version": version,
                "fecha": meta.get("fecha"),
                # El resumen lo añadiremos más adelante
            }

            self.articulos.append(articulo)

        return markdown

    def on_page_content(self, html, page, config, files):
        """
        Se ejecuta DESPUÉS de generar el HTML de cada página.

        Si la página actual es la definida como 'output_page',
        sustituimos su contenido por la plantilla HTML base
        rellenada con los datos de los artículos.
        """

        # Solo modificamos la página de salida
        if page.file.src_path != self.config['output_page']:
            return html

        # Ruta al archivo HTML base dentro del paquete del plugin
        base_path = os.path.join(os.path.dirname(__file__), "filtro_base.html")

        # Cargamos la plantilla HTML base
        with open(base_path, "r", encoding="utf-8") as f:
            tpl = Template(f.read())

        # Construimos listas únicas de categorías y etiquetas
        categorias = sorted({a["categoria"] for a in self.articulos if a["categoria"]})
        etiquetas = sorted({e for a in self.articulos for e in a.get("etiquetas", [])})

        # Convertimos la lista de artículos a JSON
        data_json = json.dumps(self.articulos, ensure_ascii=False)

        # Renderizamos la plantilla HTML con los datos
        return tpl.render(
            articulos_json=data_json,
            categorias=categorias,
            etiquetas=etiquetas,
        )

def on_post_build(self, config):
    # Copiar el JS del plugin al directorio final del sitio
    destino = os.path.join(config['site_dir'], 'assets', 'filtrado')
    os.makedirs(destino, exist_ok=True)

    origen_js = os.path.join(os.path.dirname(__file__), 'js', 'filtrar.js')
    shutil.copy(origen_js, destino)