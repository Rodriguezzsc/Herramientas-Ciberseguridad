import json
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel

# Definición del tema Dark con tonos pasteles neutros válidos (códigos Hex)
pastel_theme = Theme({
    "accent": "#7dcfff",     # Cian suave
    "muted": "#565f89",      # Gris pizarra tenue para bordes y secundarios
    "success": "#9ece6a",    # Verde pastel para puertos abiertos
    "warning": "#e0af68",    # Ámbar suave para advertencias
    "danger": "#f7768e",     # Rojo suave para errores
    "text": "#c0caf5"        # Texto claro principal
})

console = Console(theme=pastel_theme)

def render_banner():
    """Muestra la cabecera estilizada de la herramienta."""
    banner_text = "[accent]PORT & BANNER GRABBER[/accent]\n[muted]Synapse Security Suite | Módulo 01[/muted]"
    console.print(Panel(banner_text, border_style="muted", expand=False))

def render_results(target: str, results: list):
    """Genera una tabla limpia con los resultados del escaneo."""
    if not results:
        console.print(f"\n[warning]No se encontraron puertos abiertos en {target}.[/warning]")
        return

    table = Table(border_style="muted", header_style="accent")
    table.add_column("Puerto", justify="center")
    table.add_column("Estado", justify="center")
    table.add_column("Servicio / Banner Detected", justify="left")

    for item in results:
        port_str = str(item["port"])
        status = f"[success]{item['status']}[/success]" if item['status'] == "OPEN" else f"[warning]{item['status']}[/warning]"
        banner = item["banner"] if item["banner"] else "[muted]Sin respuesta/desconocido[/muted]"
        
        table.add_row(port_str, status, banner)

    console.print(f"\n[text]Resultados para:[/text] [accent]{target}[/accent]")
    console.print(table)

def export_to_json(target: str, results: list, filepath: str = "result.json"):
    """Guarda los resultados en un archivo JSON estructurado."""
    payload = {
        "tool": "mod_port_grabber",
        "target": target,
        "results": results
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    console.print(f"[muted]✔ Reporte exportado en:[/muted] [accent]{filepath}[/accent]")