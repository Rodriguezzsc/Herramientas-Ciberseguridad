import asyncio
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
import aiohttp

# Firmas de error comunes en motores de bases de datos
SQL_ERRORS = [
    "you have an error in your sql syntax",
    "error in your sql",
    "syntax error",
    "unclosed quotation mark",
    "warning: mysql",
    "mysql_fetch",
    "mysql_num_rows",
    "postgresql query failed",
    "sqlite3.operationalerror",
    "ora-00933"
]

SQLI_PAYLOADS = ["'", "\"", "1' OR '1'='1"]
XSS_PAYLOAD = "<script>alert('Synapse')</script>"

def inject_param(url: str, param_name: str, payload: str, append: bool = True) -> str:
    """Modifica la URL manteniendo los caracteres especiales de inyección sin codificar excesivamente."""
    parsed = urlparse(url)
    query = parse_qs(parsed.query, keep_blank_values=True)
    
    current_val = query.get(param_name, [""])[0]
    query[param_name] = f"{current_val}{payload}" if append else payload
    
    # safe="':<>/()" evita que urlencode transforme comillas o etiquetas en %27 o %3C
    new_query = urlencode(query, doseq=True, safe="':<>/()")
    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))

async def test_sqli_param(session: aiohttp.ClientSession, target_url: str, param: str) -> dict | None:
    """Prueba la presencia de errores de sintaxis SQL al inyectar cargas útiles."""
    for payload in SQLI_PAYLOADS:
        for append in [True, False]:
            test_url = inject_param(target_url, param, payload, append=append)
            try:
                async with session.get(test_url, timeout=10, ssl=False, allow_redirects=True) as resp:
                    # errors='ignore' evita cierres silenciosos si el servidor responde en Latin-1 / ISO-8859-1
                    text = (await resp.text(errors="ignore")).lower()
                    
                    # 1. Verificación por firma de error SQL en el cuerpo
                    for error in SQL_ERRORS:
                        if error in text:
                            return {
                                "type": "SQLi",
                                "parameter": param,
                                "status": "VULNERABLE",
                                "evidence": f"Firma detectada: '{error}'",
                                "payload": payload
                            }
                    
                    # 2. Detección por error interno del servidor (HTTP 500)
                    if resp.status == 500:
                        return {
                            "type": "SQLi",
                            "parameter": param,
                            "status": "VULNERABLE",
                            "evidence": "Servidor devolvió HTTP 500 tras la inyección",
                            "payload": payload
                        }
            except Exception:
                pass
    return None

async def test_xss_param(session: aiohttp.ClientSession, target_url: str, param: str) -> dict | None:
    """Verifica si la aplicación refleja etiquetas HTML/JS sin sanitizar."""
    for append in [True, False]:
        test_url = inject_param(target_url, param, XSS_PAYLOAD, append=append)
        try:
            async with session.get(test_url, timeout=10, ssl=False, allow_redirects=True) as resp:
                text = await resp.text(errors="ignore")
                if XSS_PAYLOAD in text:
                    return {
                        "type": "XSS",
                        "parameter": param,
                        "status": "VULNERABLE",
                        "evidence": "Payload reflejado directamente en el DOM",
                        "payload": XSS_PAYLOAD
                    }
        except Exception:
            pass
    return None

async def run_scanner(target_url: str) -> list[dict]:
    """Coordina la extracción de parámetros y ejecuta las pruebas de diagnóstico."""
    parsed = urlparse(target_url)
    params = parse_qs(parsed.query)

    if not params:
        return []

    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    async with aiohttp.ClientSession(headers=headers) as session:
        tasks = []
        for param in params.keys():
            tasks.append(test_sqli_param(session, target_url, param))
            tasks.append(test_xss_param(session, target_url, param))

        responses = await asyncio.gather(*tasks)
        results = [res for res in responses if res is not None]

    return results