import asyncio
import aiohttp

async def check_route(session: aiohttp.ClientSession, base_url: str, route: str, valid_codes: list[int]) -> dict | None:
    """
    Realiza una petición HTTP/HTTPS asíncrona a una ruta específica.
    """
    # Limpiar slashes para evitar URL dobles tipo http://target.com//admin
    target_path = route.strip("/")
    full_url = f"{base_url.rstrip('/')}/{target_path}"

    headers = {
        "User-Agent": "Synapse-Suite-Fuzzer/1.0"
    }

    try:
        async with session.get(full_url, headers=headers, allow_redirects=False, timeout=5) as response:
            if response.status in valid_codes:
                content = await response.read()
                return {
                    "path": f"/{target_path}",
                    "full_url": full_url,
                    "status": response.status,
                    "size": len(content)
                }
    except Exception:
        pass  # Ignorar timeouts o fallos de conexión individuales

    return None

async def run_fuzzing(base_url: str, wordlist_path: str = "common_routes.txt", concurrency_limit: int = 20) -> list[dict]:
    """
    Coordina el envío masivo de peticiones HTTP controlando el número de peticiones simultáneas.
    """
    # Asegurar formato del protocolo
    if not base_url.startswith(("http://", "https://")):
        base_url = f"http://{base_url}"

    # Cargar rutas
    routes = []
    try:
        with open(wordlist_path, "r", encoding="utf-8") as f:
            routes = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []

    # Códigos de estado que nos interesan (200 OK, Redirecciones y 403 Forbidden)
    interesting_codes = [200, 301, 302, 307, 308, 403]
    
    # Semáforo para cuidar los recursos y no congelar la red/procesador
    semaphore = asyncio.Semaphore(concurrency_limit)

    async def worker(session, route):
        async with semaphore:
            return await check_route(session, base_url, route, interesting_codes)

    # Reutilizar una sola sesión HTTP eficiente
    connector = aiohttp.TCPConnector(ssl=False) # Ignorar errores de certificados SSL auto-firmados
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [worker(session, route) for route in routes]
        responses = await asyncio.gather(*tasks)

    # Filtrar resultados nulos
    results = [r for r in responses if r is not None]
    
    # Ordenar resultados por código de estado (200 primero)
    results.sort(key=lambda x: x["status"])
    return results