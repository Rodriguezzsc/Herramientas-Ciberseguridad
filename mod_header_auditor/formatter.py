import json
from rich.console import Console
from rich.theme import Theme
from rich.table import Table
from rich.panel import Panel

# Tema Dark Pastel estandarizado para Synapse Suite
pastel_theme = Theme({
    "accent": "#7dcfff",     # Cian suave para títulos y resaltados
    "muted": "#565f89",      # Gris tenue para bordes y recomendaciones
    "success": "#9ece6a",    # Verde pastel para cabeceras bien configuradas
    "warning": "#e0af68",    # Ámbar/Amarillo para configuraciones débiles
    "danger": "#f7768e",     # Rojo suave para cabeceras críticas faltantes
    "text": "#c0caf5"        # Texto claro
})

console = Console(theme=pastel_theme)

def render_banner():
    """Muestra la cabecera estilizada de la herramienta."""
    banner_text = "[accent]HTTP HEADER & CONFIG AUDITOR[/accent]\n[muted]Synapse Security Suite | Módulo 05[/muted]"
    console.print(Panel(banner_text, border_style="muted", expand=False))

def render_results(target_url: str, results: dict):
    """Genera la tabla con la evaluación de seguridad de cabeceras HTTP."""
    if not results or "headers_evaluated" not in results:
        console.print(f"\n[danger]✖ No se pudieron analizar las cabeceras de {target_url}.[/danger]")
        return

    table = Table(border_style="muted", header_style="accent")
    table.add_column("Cabecera / Directiva", justify="left")
    table.add_column("Estado", justify="center")
    table.add_column("Valor / Observación", justify="left")

    for header, details in results["headers_evaluated"].items():
        status = details["status"]
        value = details.get("value") or "No presente"

        if status == "OK":
            status_fmt = "[success]PRESENTE[/success]"
            val_fmt = f"[text]{value}[/text]"
        elif status == "WEAK":
            status_fmt = "[warning]DÉBIL[/warning]"
            val_fmt = f"[warning]{value} ({details.get('issue', '')})[/warning]"
        else:
            status_fmt = "[danger]FALTANTE[/danger]"
            val_fmt = f"[muted]Recomendado: {details.get('recommendation', '')}[/muted]"

        table.add_row(header, status_fmt, val_fmt)

    console.print(f"\n[text]Resultado de Auditoría para:[/text] [accent]{target_url}[/accent]")
    console.print(table)

    # Métricas adicionales devueltas por el análisis
    score = results.get("score", 0)
    server = results.get("server_info", "No revelado")
    console.print(f"[text]Puntuación de Seguridad:[/text] [accent]{score}/100[/accent] | [text]Servidor Detectado:[/text] [muted]{server}[/muted]\n")

def export_to_json(target_url: str, results: dict, filepath: str = "resultado.json"):
    """Guarda la evaluación en formato JSON estandarizado para Electron."""
    payload = {
        "tool": "mod_header_auditor",
        "target": target_url,
        "score": results.get("score", 0),
        "results": results
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    console.print(f"[muted]✔ Reporte exportado en:[/muted] [accent]{filepath}[/accent]")