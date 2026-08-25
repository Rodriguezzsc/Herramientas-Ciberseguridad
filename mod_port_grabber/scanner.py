import asyncio
import socket

async def scan_port(ip: str, port: int, timeout: float = 1.0) -> dict:
    """
    Intenta abrir una conexión TCP a un puerto específico y extraer su banner.
    """
    result = {"port": port, "status": "CLOSED", "banner": ""}
    
    try:
        # Intenta abrir conexión de red de forma asíncrona
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port), 
            timeout=timeout
        )
        
        result["status"] = "OPEN"
        
        # Intenta leer el banner
        try:
            banner_bytes = await asyncio.wait_for(reader.read(1024), timeout=1.5)
            result["banner"] = banner_bytes.decode("utf-8", errors="ignore").strip()
        except (asyncio.TimeoutError, Exception):
            result["banner"] = "" # Si el servicio no envía mensaje inicial (ej. HTTP)
            
        # Cierra la conexión adecuadamente
        writer.close()
        await writer.wait_closed()

    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        pass
        
    return result

async def run_scan(target_ip: str, ports: list, max_concurrent: int = 50) -> list:
    """
    Coordina el escaneo de múltiples puertos controlando la concurrencia.
    """
    semaphore = asyncio.Semaphore(max_concurrent)

    async def sem_scan(port):
        async with semaphore:
            return await scan_port(target_ip, port)

    # Declaración explícita de la lista de tareas
    tasks = [sem_scan(port) for port in ports]
    all_results = await asyncio.gather(*tasks)

    # Filtrar únicamente los puertos ABIERTOS
    open_ports = [res for res in all_results if res["status"] == "OPEN"]
    return open_ports