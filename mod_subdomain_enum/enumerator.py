import asyncio
import aiohttp
import dns.asyncresolver

async def resolve_subdomain(subdomain: str) -> dict | None:
    """
    Intenta resolver la dirección IP de un subdominio específico usando DNS asíncrono.
    """
    resolver = dns.asyncresolver.Resolver()
    resolver.timeout = 1.5
    resolver.lifetime = 1.5
    
    try:
        answers = await resolver.resolve(subdomain, "A")
        ip = answers[0].to_text()
        return {
            "subdomain": subdomain,
            "ip": ip,
            "source": "DNS Bruteforce"
        }
    except Exception:
        return None

async def query_crtsh(domain: str) -> list[dict]:
    """
    Consulta la API pública de CRT.sh (Certificate Transparency Logs) 
    para extraer subdominios registrados en certificados SSL.
    """
    url = f"https://crt.sh/?q=%.{domain}&output=json"
    discovered = []
    seen = set()

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    for entry in data:
                        name = entry.get("name_value", "").lower()
                        # Un registro puede tener varios nombres separados por salto de línea
                        subdomains = name.split("\n")
                        for sub in subdomains:
                            sub = sub.strip()
                            # Filtrar comodines (*.dominio) y duplicados
                            if sub and not sub.startswith("*") and sub.endswith(domain) and sub not in seen:
                                seen.add(sub)
                                discovered.append({
                                    "subdomain": sub,
                                    "ip": "",  # Se intentará resolver o se dejará vacío si es registro histórico
                                    "source": "CRT.sh Logs"
                                })
    except Exception:
        pass  # Si el servicio CRT.sh está caído o da timeout, continúa sin romper el flujo

    return discovered

async def run_enumeration(domain: str, wordlist_path: str = "wordlist.txt") -> list[dict]:
    """
    Coordina ambos métodos: CRT.sh Logs y Fuerza Bruta DNS.
    """
    results = []
    seen_subdomains = set()

    # 1. Consulta en registros de certificados SSL (CRT.sh)
    crt_results = await query_crtsh(domain)
    for item in crt_results:
        if item["subdomain"] not in seen_subdomains:
            seen_subdomains.add(item["subdomain"])
            results.append(item)

    # 2. Carga de wordlist para fuerza bruta
    words = []
    try:
        with open(wordlist_path, "r", encoding="utf-8") as f:
            words = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        words = []

    # 3. Fuerza bruta DNS asíncrona
    tasks = []
    for word in words:
        candidate = f"{word}.{domain}"
        if candidate not in seen_subdomains:
            tasks.append(resolve_subdomain(candidate))

    if tasks:
        dns_results = await asyncio.gather(*tasks)
        for res in dns_results:
            if res and res["subdomain"] not in seen_subdomains:
                seen_subdomains.add(res["subdomain"])
                results.append(res)

    return results