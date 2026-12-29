import base64, hmac, json, os, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

password = os.environ['REWORK_PASSWORD']
if len(password) < 16:
    raise SystemExit('Set REWORK_PASSWORD to a strong password of at least 16 characters.')
secret = 'Basic ' + base64.b64encode(('rework:' + password).encode()).decode()
path = os.environ.get('REWORK_DB', 'rework.sqlite3')
page = Path(__file__).with_name('index.html').read_bytes()
with sqlite3.connect(path) as db:
    db.execute('CREATE TABLE IF NOT EXISTS register (id INTEGER PRIMARY KEY, rev INTEGER NOT NULL, payload TEXT NOT NULL)')
    db.execute('INSERT OR IGNORE INTO register VALUES(1,0,?)',(json.dumps(dict(next=1,prefs={},records=[])),))

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, obj=None, html=False):
        body = page if html else json.dumps(obj or {}).encode()
        self.send_response(status)
        if status == 401:
            self.send_header('WWW-Authenticate', 'Basic realm="A Head Rework MIS"')
        self.send_header('Content-Type', 'text/html; charset=utf-8' if html else 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)

    def auth(self):
        if hmac.compare_digest(self.headers.get('Authorization','').encode(), secret.encode()):
            return True
        self.reply(401); return False

    def do_GET(self):
        if not self.auth(): return
        if self.path == '/': return self.reply(200, html=True)
        if self.path != '/api/register': return self.reply(404)
        with sqlite3.connect(path) as db:
            rev, payload = db.execute('SELECT rev,payload FROM register WHERE id=1').fetchone()
        self.reply(200, dict(rev=rev,state=json.loads(payload)))

    def do_PUT(self):
        if not self.auth(): return
        if self.path != '/api/register': return self.reply(404)
        if self.headers.get('Sec-Fetch-Site') not in (None,'same-origin') or self.headers.get_content_type() != 'application/json':
            return self.reply(403)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 10_000_000: return self.reply(413)
            data = json.loads(self.rfile.read(size)); state = data['state']; rev = data['rev']
            n=state['next']; records=state['records']
            assert type(rev) is int and type(n) is int and n>0 and isinstance(state['prefs'],dict) and isinstance(records,list)
            ids=set()
            for row in records:
                i=row['id']; assert type(i) is int and 0<i<n and i not in ids and isinstance(row['component'],str) and isinstance(row['history'],list)
                ids.add(i)
        except (ValueError, KeyError, TypeError, AssertionError):
            return self.reply(400)
        with sqlite3.connect(path) as db:
            result=db.execute('UPDATE register SET rev=rev+1,payload=? WHERE id=1 AND rev=?',(json.dumps(state),rev))
        self.reply(200, dict(rev=rev+1)) if result.rowcount else self.reply(409)

ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('PORT','8080'))),Handler).serve_forever()
