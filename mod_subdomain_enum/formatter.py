import json
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel

# Tema Dark Pastel estandarizado para la Suite Synapse
pastel_theme = Theme({
    "accent": "#7dcfff",     # Cian suave para títulos y resaltados
    "muted": "#565f89",      # Gris tenue para bordes y texto secundario
    "success": "#9ece6a",    # Verde pastel para subdominios encontrados
    "warning": "#e0af68",    # Ámbar para avisos
    "danger": "#f7768e",     # Rojo suave para errores
    "text": "#c0caf5"        # Texto claro
})

console = Console(theme=pastel_theme)

def render_banner():
    """Muestra la cabecera estilizada de la herramienta."""
    banner_text = "[accent]SUBDOMAIN ENUMERATOR[/accent]\n[muted]Synapse Security Suite | Módulo 02[/muted]"
    console.print(Panel(banner_text, border_style="muted", expand=False))

def render_results(target: str, results: list):
    """Genera una tabla limpia con los subdominios descubiertos."""
    if not results:
        console.print(f"\n[warning]No se encontraron subdominios activos para {target}.[/warning]")
        return

    table = Table(border_style="muted", header_style="accent")
    table.add_column("Subdominio", justify="left")
    table.add_column("Dirección IP", justify="center")
    table.add_column("Método / Fuente", justify="center")

    for item in results:
        subdomain = f"[success]{item['subdomain']}[/success]"
        ip = item["ip"] if item["ip"] else "[muted]Sin IP (DNS público)[/muted]"
        source = f"[text]{item['source']}[/text]"
        
        # Corregido: add_row en lugar de add.row
        table.add_row(subdomain, ip, source)

    console.print(f"\n[text]Subdominios descubiertos para:[/text] [accent]{target}[/accent]")
    console.print(table)

def export_to_json(target: str, results: list, filepath: str = "resultado.json"):
    """Guarda los hallazgos en un formato JSON listo para la UI en Electron."""
    payload = {
        "tool": "mod_subdomain_enum",
        "target": target,
        "total_found": len(results),
        "results": results
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    console.print(f"[muted]✔ Reporte exportado en:[/muted] [accent]{filepath}[/accent]")