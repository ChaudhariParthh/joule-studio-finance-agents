"""Dependency-free local HTTP server; serves the demo and a JSON endpoint."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import os
from .core import catalog, run_agent

WEB = Path(__file__).resolve().parents[1] / 'web'

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, content_type):
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)
    def json(self, status, data):
        self.reply(status,json.dumps(data,ensure_ascii=False).encode(),'application/json; charset=utf-8')
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/api/catalog': return self.json(200,catalog())
        if path=='/health': return self.json(200,{'status':'ok'})
        files={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
        if path not in files: return self.json(404,{'error':'Not found'})
        file,mime=files[path]
        self.reply(200,(WEB/file).read_bytes(),mime+'; charset=utf-8')
    def do_POST(self):
        if urlsplit(self.path).path!='/api/review': return self.json(404,{'error':'Not found'})
        if self.headers.get_content_type()!='application/json': return self.json(415,{'error':'JSON required'})
        # Browser clients must be same-origin; CLI clients may omit Origin.
        origin=self.headers.get('Origin')
        if origin and urlsplit(origin).netloc!=self.headers.get('Host'):
            return self.json(403,{'error':'Cross-origin requests are not supported'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: return self.json(413,{'error':'Request size invalid'})
            payload=json.loads(self.rfile.read(n))
            if not isinstance(payload,dict): raise ValueError('JSON object required')
            customer=payload.get('customer_id'); entity=payload.get('entity')
            if (customer is not None and not isinstance(customer,str)) or (entity is not None and not isinstance(entity,str)):
                raise ValueError('Invalid selection')
            # Model requests are disabled on the web API unless the operator explicitly enables them.
            model=payload.get('use_model') is True and os.getenv('FINANCE_ENABLE_WEB_MODEL')=='1'
            return self.json(200,run_agent(payload.get('agent'),payload.get('prompt'),customer,entity,model))
        except (ValueError,TypeError): return self.json(400,{'error':'Invalid request. Check the selected agent and input.'})
        except Exception: return self.json(500,{'error':'Review could not be completed.'})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=int(os.getenv('PORT','8000')))
    args=parser.parse_args()
    print(f'Finance Agents Lab: http://{args.host}:{args.port}',flush=True)
    server=ThreadingHTTPServer((args.host,args.port),Handler)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
