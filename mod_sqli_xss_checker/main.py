import asyncio
import sys
from rich.prompt import Prompt
from formatter import console, export_to_json, render_banner, render_results
from scanner import run_scanner

async def main():
    render_banner()

    # 1. Modo Interactivo: URL con parámetros
    console.print("[accent] MODO INTERACTIVO[/accent]\n")
    target_url = Prompt.ask(
        "[text]Ingresa la URL objetivo con parámetros (ej. http://testphp.vulnweb.com/artists.php?artist=1)[/text]", 
        default="http://testphp.vulnweb.com/artists.php?artist=1"
    )

    # Validar que contenga un signo '?' indicando presencia de parámetros GET
    if "?" not in target_url:
        console.print("\n[warning]Aviso: La URL no incluye parámetros GET (ej. ?id=1). El escáner requiere parámetros en la consulta.[/warning]\n")

    # 2. Confirmación de exportación
    save_json = Prompt.ask("[text]¿Guardar reporte en JSON para la Suite?[/text]", choices=["s", "n"], default="s")

    console.print("")

    # 3. Ejecución del escáner con animación
    with console.status(
        f"[accent]Analizando parámetros de {target_url}...[/accent]",
        spinner="dots"
    ):
        results = await run_scanner(target_url)

    # 4. Mostrar reporte en consola
    render_results(target_url, results)

    # 5. Exportar archivo si fue solicitado
    if save_json.lower() == "s":
        export_to_json(target_url, results, "resultado.json")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[warning]Escaneo cancelado por el usuario.[/warning]")
        sys.exit(0)