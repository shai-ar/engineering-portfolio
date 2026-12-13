"""Loopback HTTP replica experiment; single coordinator, no consensus."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.client import HTTPConnection
from threading import Thread
from contextlib import contextmanager

@contextmanager
def replica():
    state = {'version': 0, 'value': 0}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def do_GET(self):
            self.send_response(200); self.end_headers()
            self.wfile.write(json.dumps(state).encode())
        def do_POST(self):
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 1 <= length <= 1024:
                    raise ValueError('invalid length')
                incoming = json.loads(self.rfile.read(length))
                if not isinstance(incoming, dict) or set(incoming) != {'version','value'} or any(type(v) is not int for v in incoming.values()) or incoming['version'] < 1:
                    raise ValueError('invalid update')
            except (ValueError, UnicodeError):
                self.send_error(400); return
            if incoming['version'] > state['version']:
                state.update(incoming)
            self.do_GET()
    server = HTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    try: yield server.server_port
    finally: server.shutdown(); server.server_close(); thread.join()

def exchange(port, update=None):
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('invalid port')
    connection = HTTPConnection('127.0.0.1', port, timeout=1)
    try:
        connection.request('GET' if update is None else 'POST', '/', body=None if update is None else json.dumps(update), headers={'Content-Type':'application/json'})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError('replica rejected request')
        return json.loads(response.read(4096))
    finally:
        connection.close()

def replicate(ports, update):
    acknowledged = 0
    for port in ports:
        try:
            if exchange(port, update) == update: acknowledged += 1
        except OSError:
            continue
    return acknowledged
