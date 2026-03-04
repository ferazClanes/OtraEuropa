---
# Redirección automática a la versión más reciente
redirect: ./{{ ultimaVersion() }}/
---

{# ---------------------------------------------------------
   Obtenemos la versión más reciente y sus metadatos
   --------------------------------------------------------- #}
{% set v = ultimaVersion() %}
{% set meta = camposVersion(v) %}

# {{ meta.title }}

Publicado el {{ meta.date }}
{% if meta.categories %}  
Categoría: {{ meta.categories }}  
{% endif %}

{# ---------------------------------------------------------
   Lista de versiones formateada (Markdown por defecto)
   Si quieres personalizarla, usa listaVersiones() en vez de versiones()
   --------------------------------------------------------- #}
{{ versiones() }}