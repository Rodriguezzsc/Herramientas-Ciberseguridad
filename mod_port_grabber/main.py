import asyncio
import socket
import sys
from rich.prompt import Prompt
from formatter import console, export_to_json, render_banner, render_results
from scanner import run_scan

async def main():
    render_banner()

    # 1. Modo Interactivo: Pedir la IP o Dominio al usuario
    console.print("[accent] MODO INTERACTIVO[/accent]\n")
    target_input = Prompt.ask("[text]Ingresa la IP o dominio a escanear[/text]", default="127.0.0.1")

    # 2. Resolver Dominio a Dirección IP
    try:
        target_ip = socket.gethostbyname(target_input)
        if target_ip != target_input:
            console.print(f"[muted]IP resuelta:[/muted] [accent]{target_ip}[/accent]")
    except socket.gaierror:
        console.print(f"[danger]Error:[/danger] No se pudo resolver '{target_input}'. Revisa la IP o tu conexión.")
        sys.exit(1)

    # 3. Menú de opciones de puertos
    console.print("\n[text]Selecciona qué quieres escanear:[/text]")
    console.print(" [accent]1.[/accent] Puertos más comunes (21, 22, 80, 443, 3306, 8080...)")
    console.print(" [accent]2.[/accent] Rango rápido (1-100)")
    console.print(" [accent]3.[/accent] Rango completo ligero (1-1024)")
    console.print(" [accent]4.[/accent] Personalizado (ej. 80,443 o 20-50)")
    
    option = Prompt.ask("\n[text]Elige una opción[/text]", choices=["1", "2", "3", "4"], default="1")

    ports_to_scan = []
    if option == "1":
        ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 3306, 8080, 8443]
    elif option == "2":
        ports_to_scan = list(range(1, 101))
    elif option == "3":
        ports_to_scan = list(range(1, 1025))
    elif option == "4":
        custom_p = Prompt.ask("[text]Ingresa los puertos (ej. 80,443 o 20-80)[/text]")
        try:
            if "-" in custom_p:
                start, end = map(int, custom_p.split("-"))
                ports_to_scan = list(range(start, end + 1))
            else:
                ports_to_scan = [int(p.strip()) for p in custom_p.split(",")]
        except ValueError:
            console.print("[danger]Error:[/danger] Formato de puertos no válido.")
            sys.exit(1)

    # 4. Preguntar si desea guardar en JSON
    save_json = Prompt.ask("\n[text]¿Guardar reporte en JSON para la Suite?[/text]", choices=["s", "n"], default="s")

    # 5. Ejecutar escaneo con spinner sutil
    console.print("")
    with console.status(
        f"[accent]Escaneando {len(ports_to_scan)} puertos en {target_ip}...[/accent]",
        spinner="dots"
    ):
        results = await run_scan(target_ip, ports_to_scan)

    # 6. Mostrar resultados
    render_results(target_input, results)

    # 7. Exportar si eligió 's'
    if save_json.lower() == "s":
        export_to_json(target_input, results, "resultado.json")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[warning]Escaneo cancelado por el usuario.[/warning]")
        sys.exit(0)