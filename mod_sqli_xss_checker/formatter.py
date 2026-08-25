import json
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel

# Tema Dark Pastel estandarizado para Synapse Suite
pastel_theme = Theme({
    "accent": "#7dcfff",     # Cian suave para títulos y resaltados
    "muted": "#565f89",      # Gris tenue para bordes y texto secundario
    "success": "#9ece6a",    # Verde pastel si el objetivo está limpio
    "warning": "#e0af68",    # Ámbar/Amarillo para sospecha o alertas medias
    "danger": "#f7768e",     # Rojo suave para vulnerabilidad confirmada
    "text": "#c0caf5"        # Texto claro
})

console = Console(theme=pastel_theme)

def render_banner():
    """Muestra la cabecera estilizada de la herramienta."""
    banner_text = "[accent]SQLi & XSS VULNERABILITY CHECKER[/accent]\n[muted]Synapse Security Suite | Módulo 04[/muted]"
    console.print(Panel(banner_text, border_style="muted", expand=False))

def render_results(target_url: str, results: list):
    """Genera una tabla limpia reportando los parámetros y hallazgos."""
    if not results:
        console.print(f"\n[success]✔ No se detectaron vulnerabilidades evidentes de SQLi o XSS en {target_url}.[/success]")
        return

    table = Table(border_style="muted", header_style="accent")
    table.add_column("Tipo", justify="center")
    table.add_column("Parámetro", justify="center")
    table.add_column("Estado / Evidencia", justify="left")
    table.add_column("Payload Inyectado", justify="left")

    for item in results:
        vuln_type = item["type"]
        param = f"[accent]{item['parameter']}[/accent]"
        payload = f"[muted]{item['payload']}[/muted]"
        evidence = item["evidence"]

        if item["status"] == "VULNERABLE":
            status_fmt = f"[danger]CRÍTICO: {evidence}[/danger]"
            type_fmt = f"[danger]{vuln_type}[/danger]"
        else:
            status_fmt = f"[warning]{evidence}[/warning]"
            type_fmt = f"[warning]{vuln_type}[/warning]"

        table.add_row(type_fmt, param, status_fmt, payload)

    console.print(f"\n[text]Reporte de Vulnerabilidades para:[/text] [accent]{target_url}[/accent]")
    console.print(table)

def export_to_json(target_url: str, results: list, filepath: str = "resultado.json"):
    """Guarda los hallazgos en formato JSON compatible con la Suite."""
    payload = {
        "tool": "mod_sqli_xss_checker",
        "target": target_url,
        "total_vulnerabilities": len(results),
        "results": results
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    console.print(f"[muted]✔ Reporte exportado en:[/muted] [accent]{filepath}[/accent]")