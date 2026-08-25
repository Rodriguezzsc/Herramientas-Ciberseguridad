import asyncio
import sys
from rich.prompt import Prompt
from formatter import console, export_to_json, render_banner, render_results
from fuzzer import run_fuzzing

async def main():
    render_banner()

    # 1. Modo Interactivo: Solicitud de la URL objetivo
    console.print("[accent] MODO INTERACTIVO[/accent]\n")
    target_url = Prompt.ask(
        "[text]Ingresa la URL objetivo (ej. http://127.0.0.1:8000 o http://192.168.1.1)[/text]", 
        default="http://127.0.0.1:8000"
    )

    # 2. Configuración de concurrencia / velocidad del escaneo
    console.print("\n[text]Selecciona la velocidad de las peticiones:[/text]")
    console.print(" [accent]1.[/accent] Moderado (10 peticiones simultáneas - Seguro / Recomendado)")
    console.print(" [accent]2.[/accent] Rápido (25 peticiones simultáneas)")
    console.print(" [accent]3.[/accent] Conservador / Lento (5 peticiones simultáneas)")
    
    speed_option = Prompt.ask("\n[text]Elige una opción[/text]", choices=["1", "2", "3"], default="1")

    concurrency_map = {"1": 10, "2": 25, "3": 5}
    limit = concurrency_map.get(speed_option, 10)

    # 3. Confirmación de exportación de reporte
    save_json = Prompt.ask("\n[text]¿Guardar reporte en JSON para la Suite?[/text]", choices=["s", "n"], default="s")

    console.print("")

    # 4. Ejecución del motor con animación de estado
    with console.status(
        f"[accent]Escanando rutas en {target_url}...[/accent]",
        spinner="dots"
    ):
        results = await run_fuzzing(target_url, "common_routes.txt", concurrency_limit=limit)

    # 5. Renderizado de la tabla con hallazgos
    render_results(target_url, results)

    # 6. Exportación opcional a archivo JSON
    if save_json.lower() == "s":
        export_to_json(target_url, results, "resultado.json")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[warning]Escaneo cancelado por el usuario.[/warning]")
        sys.exit(0)