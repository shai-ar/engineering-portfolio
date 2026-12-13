"""Independent loopback replica process with SQLite state and counters."""
import json
import sqlite3
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler

def serve(path):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, version INTEGER, value INTEGER)')
    db.execute('INSERT OR IGNORE INTO state VALUES (1,0,0)')
    db.commit()
    metrics = {'reads':0,'writes':0,'rejected':0}
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(2)
        def log_message(self,*args): pass
        def respond(self,status,payload):
            body=json.dumps(payload).encode()
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def state(self):
            version,value=db.execute('SELECT version,value FROM state WHERE id=1').fetchone()
            return {'version':version,'value':value}
        def do_GET(self):
            if self.path=='/metrics': self.respond(200,metrics); return
            if self.path!='/': self.respond(404,{}); return
            metrics['reads']+=1
            self.respond(200,self.state())
        def do_POST(self):
            try:
                length=int(self.headers.get('Content-Length','0'))
                if self.path!='/' or not 1<=length<=1024: raise ValueError()
                data=json.loads(self.rfile.read(length))
                if not isinstance(data,dict) or set(data)!={'version','value'} or any(type(v) is not int or abs(v)>2**62 for v in data.values()) or data['version']<1: raise ValueError()
            except (ValueError,UnicodeError):
                metrics['rejected']+=1
                self.respond(400,{}); return
            current=self.state()
            if data['version']==current['version'] and data!=current:
                metrics['rejected']+=1
                self.respond(409,current); return
            with db:
                db.execute('UPDATE state SET version=?,value=? WHERE id=1 AND version<?',(data['version'],data['value'],data['version']))
            metrics['writes']+=1
            self.respond(200,self.state())
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        print(server.server_port,flush=True)
        try: server.serve_forever()
        finally: db.close()

if __name__=='__main__':
    serve(sys.argv[1])
