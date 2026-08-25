import asyncio
import sys
from rich.prompt import Prompt
from formatter import console, export_to_json, render_banner, render_results
from auditor import audit_headers

async def main():
    render_banner()

    # 1. Modo Interactivo: Captura de objetivo
    console.print("[accent] MODO INTERACTIVO[/accent]\n")
    target_url = Prompt.ask(
        "[text]Ingresa el dominio o URL a auditar[/text]", 
        default="https://github.com"
    )

    # 2. Confirmación de exportación
    save_json = Prompt.ask("[text]¿Guardar reporte en JSON para la Suite?[/text]", choices=["s", "n"], default="s")

    console.print("")

    # 3. Ejecución del análisis con animación
    with console.status(
        f"[accent]Analizando políticas de cabeceras en {target_url}...[/accent]",
        spinner="dots"
    ):
        results = await audit_headers(target_url)

    # 4. Renderizado en pantalla
    if "error" in results:
        console.print(f"\n[danger]Error al conectar con el objetivo: {results['error']}[/danger]\n")
        sys.exit(1)

    render_results(target_url, results)

    # 5. Exportación del reporte
    if save_json.lower() == "s":
        export_to_json(target_url, results, "resultado.json")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[warning]Auditoría cancelada por el usuario.[/warning]")
        sys.exit(0)