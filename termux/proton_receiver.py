#!/usr/bin/env python3
"""Local Proton panel and authenticated Kaggle API bridge for Termux."""
import json, os, urllib.error, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
CONFIG_FILE=Path.home()/".config"/"proton"/"config.json"
UI_FILE=ROOT/"ui"/"index.html"
def config():
    try: return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError): return {}
def upstream(path,method="GET",payload=None):
    cfg=config(); base=str(cfg.get("endpoint","")).rstrip("/"); key=str(cfg.get("api_key",""))
    if not base or not key: raise RuntimeError("Configure a conexão: proton connect")
    data=json.dumps(payload).encode() if payload is not None else None
    req=urllib.request.Request(base+path,data=data,method=method,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","User-Agent":"Proton-Termux/0.1"})
    try:
        with urllib.request.urlopen(req,timeout=180) as r: return json.loads(r.read(1024*1024).decode())
    except urllib.error.HTTPError as e:
        if e.code==401: raise RuntimeError("Chave recusada. Use proton connect para atualizar.") from e
        raise RuntimeError("API Kaggle HTTP %s: %s"%(e.code,e.read(2048).decode("utf-8","replace"))) from e
    except (urllib.error.URLError,TimeoutError) as e: raise RuntimeError("Kaggle/relay indisponível. Confira a sessão e o túnel.") from e
class Handler(BaseHTTPRequestHandler):
    server_version="ProtonTermux/0.1"
    def json(self,code,obj):
        b=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(b)))
        self.send_header("Cache-Control","no-store"); self.send_header("X-Content-Type-Options","nosniff"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        path=urlparse(self.path).path
        if path in ("/","/index.html"):
            try: b=UI_FILE.read_bytes()
            except OSError: return self.json(500,{"error":"UI não encontrada"})
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(b))); self.send_header("Cache-Control","no-store"); self.end_headers(); return self.wfile.write(b)
        if path=="/api/status":
            cfg=config()
            if not cfg.get("endpoint") or not cfg.get("api_key"): return self.json(200,{"connected":False,"detail":"Configure com proton connect"})
            try: return self.json(200,{"connected":True,"detail":"Kaggle conectado","status":upstream("/v1/status")})
            except Exception as e: return self.json(200,{"connected":False,"detail":str(e)})
        return self.json(404,{"error":"not_found"})
    def do_POST(self):
        if urlparse(self.path).path!="/chat": return self.json(404,{"error":"not_found"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<1 or n>16384: return self.json(413,{"error":"Mensagem vazia ou muito grande"})
            d=json.loads(self.rfile.read(n)); msg=str(d.get("message","")).strip(); effort=str(d.get("effort","Maximum"))
            if not msg: return self.json(400,{"error":"Digite uma mensagem"})
            if effort not in ("Low","Medium","High","Very High","Maximum"): return self.json(400,{"error":"Esforço inválido"})
            result=upstream("/v1/mission","POST",{"prompt":msg,"effort":effort})
            answer=result.get("final_answer") or result.get("reply") or json.dumps(result,ensure_ascii=False,indent=2)
            return self.json(200,{"reply":str(answer),"engine":"generative","mission_id":result.get("id")})
        except Exception as e: return self.json(503,{"detail":str(e)[:500]})
    def log_message(self,fmt,*args): print("[Proton Termux] "+(fmt%args))
if __name__=="__main__":
    port=int(os.environ.get("PROTON_PORT","8080")); server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    print("Proton painel: http://127.0.0.1:%s"%port); server.serve_forever()
