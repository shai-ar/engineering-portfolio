"""Loopback HTTP replica experiment; single coordinator, no consensus."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen, Request
from urllib.error import URLError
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
            incoming = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if incoming['version'] > state['version']:
                state.update(incoming)
            self.do_GET()
    server = HTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    try: yield 'http://127.0.0.1:%d' % server.server_port
    finally: server.shutdown(); server.server_close(); thread.join()

def exchange(url, update=None):
    data = None if update is None else json.dumps(update).encode()
    with urlopen(Request(url, data=data), timeout=1) as response:
        return json.load(response)

def replicate(urls, update):
    acknowledged = 0
    for url in urls:
        try:
            if exchange(url, update) == update: acknowledged += 1
        except (URLError, TimeoutError): pass
    return acknowledged
