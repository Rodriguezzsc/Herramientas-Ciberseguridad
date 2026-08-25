import aiohttp

# Cabeceras críticas de seguridad y ponderación de puntuación
SECURITY_HEADERS = {
    "Strict-Transport-Security": {
        "recommendation": "max-age=31536000; includeSubDomains; preload",
        "points": 20
    },
    "Content-Security-Policy": {
        "recommendation": "default-src 'self'",
        "points": 25
    },
    "X-Frame-Options": {
        "recommendation": "DENY o SAMEORIGIN",
        "points": 15
    },
    "X-Content-Type-Options": {
        "recommendation": "nosniff",
        "points": 15
    },
    "Referrer-Policy": {
        "recommendation": "no-referrer-when-downgrade o strict-origin-when-cross-origin",
        "points": 15
    },
    "Permissions-Policy": {
        "recommendation": "geolocation=(), microphone=()",
        "points": 10
    }
}

async def audit_headers(target_url: str) -> dict:
    """Realiza una petición HTTP/HTTPS y evalúa la presencia y estado de cabeceras de seguridad."""
    if not target_url.startswith(("http://", "https://")):
        target_url = f"https://{target_url}"

    headers_result = {}
    total_score = 0
    server_info = "No expuesto"

    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get(target_url, timeout=10, ssl=False, allow_redirects=True) as resp:
                resp_headers = resp.headers

                # Exposición de tecnología en el servidor (Information Disclosure)
                server = resp_headers.get("Server")
                powered_by = resp_headers.get("X-Powered-By")
                if server or powered_by:
                    server_info = f"{server or ''} {f'({powered_by})' if powered_by else ''}".strip()

                # Auditoría individual de cada cabecera
                for header, meta in SECURITY_HEADERS.items():
                    header_val = resp_headers.get(header)

                    if header_val:
                        # Evaluación de valores débiles o poco permisivos
                        if header == "X-Frame-Options" and header_val.upper() not in ["DENY", "SAMEORIGIN"]:
                            headers_result[header] = {
                                "status": "WEAK",
                                "value": header_val,
                                "issue": "Valor no recomendado; usar DENY o SAMEORIGIN"
                            }
                            total_score += meta["points"] // 2
                        else:
                            headers_result[header] = {
                                "status": "OK",
                                "value": header_val
                            }
                            total_score += meta["points"]
                    else:
                        headers_result[header] = {
                            "status": "MISSING",
                            "value": None,
                            "recommendation": meta["recommendation"]
                        }

    except Exception as e:
        return {"error": str(e)}

    return {
        "headers_evaluated": headers_result,
        "score": total_score,
        "server_info": server_info
    }