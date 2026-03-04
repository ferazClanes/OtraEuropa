import os
import yaml
from pathlib import Path

class VersionadoPlugin:
    """
    Plugin 'versionado' para MkDocs usando mkdocs-macros.

    Proporciona funciones Jinja para gestionar artículos versionados:
    - listaVersiones(): devuelve datos sin formatear
    - versiones(): devuelve Markdown formateado
    - ultimaVersion(): devuelve la versión más reciente
    - camposVersion(): devuelve el YAML de una versión concreta
    """

    def __init__(self, env):
        self.env = env
        self.page = None

        # Capturamos la página actual para saber desde dónde se llama a las macros
        env.on_page_markdown(self._capture_page)

    def _capture_page(self, markdown, page, config, files):
        """Guarda la página actual para resolver rutas relativas."""
        self.page = page
        return markdown

    # ------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------

    def _resolve_dir(self, dir):
        """
        Resuelve el directorio base a usar.

        Parámetros:
        - dir:
            None o "." → directorio del archivo actual
            ruta relativa → relativa al proyecto
            ruta absoluta → se usa tal cual

        Devuelve:
        - Path absoluto al directorio.
        """
        if dir is None or dir == ".":
            return Path(self.page.file.abs_src_path).parent

        base = Path(self.env.project_dir)
        return (base / dir).resolve()

    def _is_version(self, name):
        """
        Determina si un nombre corresponde a una versión válida.

        Criterio:
        - Empieza por 'v'
        - Lo que sigue son números separados por puntos

        Ejemplos válidos:
        - v1
        - v1.0
        - v2.3.4
        """
        if not name.startswith("v"):
            return False
        parts = name[1:].split(".")
        return all(p.isdigit() for p in parts)

    def _parse_version(self, name):
        """
        Convierte 'vX.Y.Z' en una tupla numérica (X, Y, Z).
        Permite ordenar versiones correctamente.
        """
        nums = name.lstrip("v").split(".")
        return tuple(int(n) for n in nums)

    def _read_yaml(self, md_path):
        """
        Lee el frontmatter YAML de un archivo Markdown.

        Devuelve:
        - dict con los campos del YAML
        - {} si no hay YAML
        """
        with open(md_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines or not lines[0].startswith("---"):
            return {}

        yaml_lines = []
        for line in lines[1:]:
            if line.startswith("---"):
                break
            yaml_lines.append(line)

        return yaml.safe_load("".join(yaml_lines)) or {}

    def _collect_versions(self, dir):
        """
        Recorre un directorio y recoge todas las versiones válidas.

        Devuelve una lista de dicts con:
        - name: nombre de la versión (sin .md)
        - tuple: tupla numérica de versión
        - meta: YAML de esa versión
        - path: ruta al archivo .md
        """
        dir = self._resolve_dir(dir)
        versions = []

        for item in os.listdir(dir):
            if not self._is_version(item):
                continue

            path = dir / item

            # Caso 1: directorio con index.md
            if path.is_dir():
                md = path / "index.md"
                if not md.exists():
                    continue
            else:
                # Caso 2: fichero vX.md
                if not item.endswith(".md"):
                    continue
                md = path

            meta = self._read_yaml(md)

            versions.append({
                "name": item.replace(".md", ""),
                "tuple": self._parse_version(item.replace(".md", "")),
                "meta": meta,
                "path": md
            })

        return versions

    # ------------------------------------------------------------
    # Macros públicas (usables desde Jinja)
    # ------------------------------------------------------------

    def listaVersiones(self, dir=None, orden="desc"):
        """
        Devuelve SOLO los datos de las versiones, sin formatear.

        Parámetros:
        - dir: None, ".", ruta relativa o absoluta
        - orden: "desc" (más reciente primero) o "asc"

        Devuelve:
        - lista de dicts con name, tuple, meta, path
        """
        versions = self._collect_versions(dir)
        reverse = (orden == "desc")
        versions.sort(key=lambda v: v["tuple"], reverse=reverse)
        return versions

    def versiones(self, dir=None, orden="desc"):
        """
        Devuelve un bloque Markdown con la lista de versiones.

        Es un formateador por defecto basado en listaVersiones().
        """
        versions = self.listaVersiones(dir, orden)
        if not versions:
            return ""

        md = ["## Versiones disponibles:\n"]
        for v in versions:
            meta = v["meta"]
            date = meta.get("date", "????-??-??")
            cat = meta.get("categories", "sin-categoria")
            title = meta.get("title", "(sin título)")
            md.append(f"- [{v['name']}](./{v['name']}/) — {date} — {cat} — {title}")

        return "\n".join(md) + "\n"

    def ultimaVersion(self, dir=None):
        """
        Devuelve el nombre de la versión más reciente.
        """
        versions = self.listaVersiones(dir, orden="desc")
        return versions[0]["name"] if versions else ""

    def camposVersion(self, version=None, dir=None):
        """
        Devuelve el YAML de una versión concreta.

        Parámetros:
        - version: "vX", "vX.Y", etc. Si es None → usa la última versión.
        - dir: directorio base

        Devuelve:
        - dict con los campos del YAML
        """
        versions = self.listaVersiones(dir)
        if not versions:
            return {}

        if version is None:
            version = versions[0]["name"]

        for v in versions:
            if v["name"] == version:
                return v["meta"]

        return {}