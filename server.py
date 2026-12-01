from http.server import SimpleHTTPRequestHandler,HTTPServer
from urllib.parse import urlparse,parse_qs
from pathlib import Path
import json
from demo_api import calculate
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw):super().__init__(*args,directory=str(Path(__file__).parent/'web'),**kw)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path!='/api':return super().do_GET()
        try: body=json.dumps(calculate({k:v[0] for k,v in parse_qs(u.query).items()}),allow_nan=False).encode();status=200
        except (ValueError,OverflowError) as e:body=json.dumps({'error':str(e)}).encode();status=400
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
if __name__=='__main__':
    print('http://127.0.0.1:8503',flush=True);HTTPServer(('127.0.0.1',8503),Handler).serve_forever()
