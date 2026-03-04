from .versionado import VersionadoPlugin

def define_env(env):
    """
    Punto de entrada del plugin para mkdocs-macros.
    Registra las macros disponibles en Jinja.
    """
    plugin = VersionadoPlugin(env)

    env.macro(plugin.listaVersiones)
    env.macro(plugin.versiones)
    env.macro(plugin.ultimaVersion)
    env.macro(plugin.camposVersion)