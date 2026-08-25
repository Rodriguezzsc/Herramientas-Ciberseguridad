from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class MockVulnerableHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        artist = params.get("artist", [""])[0]

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        # Simular respuesta vulnerable
        if "'" in artist or '"' in artist:
            self.wfile.write(b"Error: You have an error in your SQL syntax near mysql_fetch")
        elif "<script>" in artist:
            self.wfile.write(f"Result: {artist}".encode())
        else:
            self.wfile.write(b"Pagina normal sin errores.")

if __name__ == "__main__":
    print("Servidor de prueba activo en http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), MockVulnerableHandler).serve_forever()