"""Local Proton Control HTTP API. Binds to loopback only; no remote exposure by default."""
from __future__ import annotations
import json, os, secrets, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HOME = Path.home() / ".local" / "share" / "proton"
HOST, PORT = "127.0.0.1", int(os.environ.get("PROTON_CONTROL_PORT", "8787"))
MAX_BODY = 5 * 1024 * 1024

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args): pass
    def send_json(self, code, data):
        body=json.dumps(data,ensure_ascii=False).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(body)
    def read_json(self):
        n=int(self.headers.get("Content-Length","0"))
        if n<0 or n>MAX_BODY: raise ValueError("payload fora do limite")
        return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/api/status": self.send_json(200,{"ok":True,"platform":"LOCAL · Proton","home":str(HOME)}); return
        if path=="/api/files":
            root=HOME.resolve(); root.mkdir(parents=True,exist_ok=True)
            entries=[]
            for p in sorted(root.iterdir())[:200]: entries.append({"name":p.name,"kind":"pasta" if p.is_dir() else "arquivo"})
            self.send_json(200,{"entries":entries}); return
        if path in ("/","/control.css","/control.js"):
            name={" /":"index.html","/":"index.html","/control.css":"control.css","/control.js":"control.js"}[path]
            file=Path(__file__).resolve().parent.parent/"control-panel"/name
            if path.endswith(".ts") or not file.is_file(): self.send_error(404); return
            body=file.read_bytes(); self.send_response(200)
            self.send_header("Content-Type",{"index.html":"text/html; charset=utf-8","control.css":"text/css; charset=utf-8","control.js":"text/javascript; charset=utf-8"}[name]); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body); return
        self.send_error(404)
    def do_POST(self):
        path=urlparse(self.path).path
        if path=="/api/plugins/upload":
            # Multipart upload is intentionally deferred to a dedicated hardened parser.
            self.send_json(501,{"detail":"Upload será habilitado com validação de pacote e quarentena."}); return
        if path in ("/api/chat","/api/settings/model","/api/settings/combo","/api/terminal"):
            self.send_json(501,{"detail":"Integração em desenvolvimento; nenhuma ação foi executada."}); return
        self.send_error(404)

def start_server(open_browser=False):
    HOME.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer((HOST,PORT),Handler)
    thread=threading.Thread(target=server.serve_forever,name="proton-control",daemon=True); thread.start()
    print(f"Proton Control: http://{HOST}:{PORT}")
    return server

def main():
    server=start_server()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=="__main__": main()
