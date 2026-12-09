"""Serve the demo UI and local API. Loopback only; all data resets on restart."""
import json
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from shop import Shop, CheckoutError

SHOP = Shop()
ROOT = Path(__file__).resolve().parent

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)

    def reply(self,status,payload):
        raw = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/catalog":
            self.reply(200,SHOP.catalog())
        elif self.path in ("/","/index.html","/app.js","/ui.css"):
            super().do_GET()
        else:
            self.reply(404,{"error":"Not found"})

    def do_POST(self):
        if self.path != "/api/checkout":
            return self.reply(404,{"error":"Not found"})
        if self.headers.get("Transfer-Encoding") or self.headers.get_content_type() != "application/json":
            return self.reply(415,{"error":"Expected JSON with content length"})
        try:
            size = int(self.headers.get("Content-Length","-1"))
            if not 1 <= size <= 8192:
                return self.reply(413,{"error":"Invalid body size"})
            self.connection.settimeout(5)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict) or set(data) != {"items","key"}:
                raise CheckoutError("Invalid request fields")
            self.reply(200,SHOP.checkout(data["items"],data["key"]))
        except TimeoutError:
            self.reply(408,{"error":"Request timeout"})
        except (ValueError,TypeError):
            self.reply(400,{"error":"Order rejected: verify stock, quantities and request key"})

if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1",8082),Handler) as server:
        print("Commerce lab: http://127.0.0.1:8082")
        server.serve_forever()
