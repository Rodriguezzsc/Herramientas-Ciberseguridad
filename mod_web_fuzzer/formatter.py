import json
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel

# Tema Dark Pastel estandarizado para Synapse Suite
pastel_theme = Theme({
    "accent": "#7dcfff",     # Cian suave para títulos y resaltados
    "muted": "#565f89",      # Gris tenue para bordes y texto secundario
    "success": "#9ece6a",    # Verde pastel para Código 200 (OK)
    "redirect": "#7aa2f7",   # Azul pastel para Códigos 301/302 (Redirección)
    "warning": "#e0af68",    # Ámbar/Amarillo para Código 403 (Prohibido)
    "danger": "#f7768e",     # Rojo suave para errores
    "text": "#c0caf5"        # Texto claro
})

console = Console(theme=pastel_theme)

def render_banner():
    """Muestra la cabecera estilizada de la herramienta."""
    banner_text = "[accent]WEB FUZZER / DIRECTORY BUSTER[/accent]\n[muted]Synapse Security Suite | Módulo 03[/muted]"
    console.print(Panel(banner_text, border_style="muted", expand=False))

def render_results(target_url: str, results: list):
    """Genera una tabla limpia clasificando las rutas encontradas por código HTTP."""
    if not results:
        console.print(f"\n[warning]No se encontraron rutas expuestas en {target_url}.[/warning]")
        return

    table = Table(border_style="muted", header_style="accent")
    table.add_column("Ruta / Endpoint", justify="left")
    table.add_column("Código Estado", justify="center")
    table.add_column("Tamaño (Bytes)", justify="center")

    for item in results:
        path = f"[text]{item['path']}[/text]"
        status = item["status"]
        size = f"[muted]{item['size']}[/muted]"

        # Formato visual según código HTTP
        if status == 200:
            status_fmt = f"[success]{status} OK[/success]"
        elif status in (301, 302, 307, 308):
            status_fmt = f"[redirect]{status} Redirect[/redirect]"
        elif status == 403:
            status_fmt = f"[warning]{status} Forbidden[/warning]"
        else:
            status_fmt = f"[text]{status}[/text]"

        table.add_row(path, status_fmt, size)

    console.print(f"\n[text]Resultados del Fuzzing para:[/text] [accent]{target_url}[/accent]")
    console.print(table)

def export_to_json(target_url: str, results: list, filepath: str = "resultado.json"):
    """Guarda las rutas descubiertas en formato JSON para Electron."""
    payload = {
        "tool": "mod_web_fuzzer",
        "target": target_url,
        "total_found": len(results),
        "results": results
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    console.print(f"[muted]✔ Reporte exportado en:[/muted] [accent]{filepath}[/accent]")