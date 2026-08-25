import asyncio
import sys
from rich.prompt import Prompt
from enumerator import run_enumeration
from formatter import console, export_to_json, render_banner, render_results

async def main():
    render_banner()

    # 1. Modo Interactivo: Pedir el dominio objetivo
    console.print("[accent] MODO INTERACTIVO[/accent]\n")
    target_domain = Prompt.ask(
        "[text]Ingresa el dominio objetivo (ej. github.com o nmap.org)[/text]", 
        default="nmap.org"
    )

    # Limpieza básica del input (remover http://, https:// o slashes)
    target_domain = target_domain.replace("http://", "").replace("https://", "").strip("/")

    # 2. Selección de fuente de búsqueda
    console.print("\n[text]Selecciona el método de búsqueda:[/text]")
    console.print(" [accent]1.[/accent] Completo (Registros SSL/CRT.sh + Fuerza Bruta DNS)")
    console.print(" [accent]2.[/accent] Solo Fuerza Bruta DNS (Usa wordlist.txt)")
    console.print(" [accent]3.[/accent] Solo Registros SSL / Certificados (Pasivo)")
    
    option = Prompt.ask("\n[text]Elige una opción[/text]", choices=["1", "2", "3"], default="1")

    # 3. Preguntar sobre la exportación
    save_json = Prompt.ask("\n[text]¿Guardar reporte en JSON para la Suite?[/text]", choices=["s", "n"], default="s")

    console.print("")
    
    # 4. Ejecución con animación spinner
    with console.status(
        f"[accent]Buscando subdominios para {target_domain}...[/accent]",
        spinner="dots"
    ):
        results = await run_enumeration(target_domain, "wordlist.txt")

        # Filtrar si el usuario eligió una opción específica
        if option == "2":
            results = [r for r in results if r["source"] == "DNS Bruteforce"]
        elif option == "3":
            results = [r for r in results if r["source"] == "CRT.sh Logs"]

    # 5. Renderizar tabla de resultados
    render_results(target_domain, results)

    # 6. Exportar JSON si eligió 's'
    if save_json.lower() == "s":
        export_to_json(target_domain, results, "resultado.json")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[warning]Búsqueda cancelada por el usuario.[/warning]")
        sys.exit(0)