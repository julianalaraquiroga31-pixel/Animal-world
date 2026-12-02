"""Animal World: Python WSGI app, SQLite catalog and moderated submissions."""
import os, json, sqlite3, mimetypes, re, hmac
from pathlib import Path
from contextlib import contextmanager
from urllib.parse import parse_qs, urlsplit
from wsgiref.simple_server import make_server
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('DATABASE_PATH', str(ROOT/'data'/'catalog.sqlite3')))

@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS resources (id INTEGER PRIMARY KEY, payload TEXT NOT NULL, status TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY)')
    with c:
        if c.execute("INSERT OR IGNORE INTO settings VALUES ('seed_v1')").rowcount:
            c.executemany("INSERT INTO resources(payload,status) VALUES (?, 'approved')",[(json.dumps(r,ensure_ascii=False),) for r in json.loads((ROOT/'recursos.json').read_text(encoding='utf-8'))])
        if c.execute("INSERT OR IGNORE INTO settings VALUES ('seed_v3')").rowcount:
            existing={json.loads(row['payload']).get('url') for row in c.execute('SELECT payload FROM resources')}
            for item in json.loads((ROOT/'recursos.json').read_text(encoding='utf-8')):
                if item['url'] not in existing:
                    c.execute("INSERT INTO resources(payload,status) VALUES (?, 'approved')",(json.dumps(item,ensure_ascii=False),))
    try:
        with c: yield c
    finally:
        c.close()

def response(start, data, status='200 OK', mime='application/json; charset=utf-8'):
    if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
    start(status,[('Content-Type',mime),('Content-Length',str(len(data))),('X-Content-Type-Options','nosniff'),('Cache-Control','no-store')]); return [data]

def application(env,start):
    path=env.get('PATH_INFO','/'); method=env.get('REQUEST_METHOD','GET')
    try:
        if path.startswith('/api/'):
            if path=='/api/health' and method=='GET': return response(start,{'ok':True})
            if path=='/api/resources' and method=='GET':
                with connect() as c: rows=c.execute("SELECT id,payload FROM resources WHERE status='approved' ORDER BY id").fetchall()
                return response(start,[dict(json.loads(r['payload']),id=r['id']) for r in rows])
            if path=='/api/submit' and method=='POST':
                try:
                    size=int(env.get('CONTENT_LENGTH') or 0)
                    if not 0<size<=16000: raise ValueError()
                    d=json.loads(env['wsgi.input'].read(size))
                    fields=['title','author','topic','type','description','objective','url','license','format','keywords']
                    if not isinstance(d,dict): raise ValueError()
                    d={k:str(d.get(k,'')).strip() for k in fields}
                    if any(not v or len(v)>1200 for v in d.values()): raise ValueError()
                    if d['topic'] not in ['Domésticos y salvajes','Vertebrados e invertebrados','Alimentación'] or d['type'] not in ['Guía','Juego','Simulador','Video','Evaluación'] or d['license'] not in ['CC BY 4.0','CC BY-SA 4.0','CC0 1.0']: raise ValueError()
                    u=urlsplit(d['url']);
                    if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError()
                    d.update(grade='4° primaria',language='Español / Inglés',access='Requiere conexión',rights='Declaración del aportante; requiere revisión',date='Pendiente de validación')
                except (ValueError,TypeError,UnicodeError): return response(start,{'error':'Verifica los campos, licencia y enlace HTTPS.'},'400 Bad Request')
                with connect() as c: c.execute("INSERT INTO resources(payload,status) VALUES (?, 'pending')",(json.dumps(d,ensure_ascii=False),))
                return response(start,{'message':'Aporte recibido para revisión; aún no está publicado.'},'201 Created')
            if path.startswith('/api/admin'):
                token=os.environ.get('ADMIN_TOKEN',''); supplied=env.get('HTTP_AUTHORIZATION','')
                if not token or not hmac.compare_digest(supplied.encode(),('Bearer '+token).encode()): return response(start,{'error':'Acceso no autorizado'},'401 Unauthorized')
                if path=='/api/admin/pending' and method=='GET':
                    with connect() as c: rows=c.execute("SELECT id,payload FROM resources WHERE status='pending'").fetchall()
                    return response(start,[dict(json.loads(r['payload']),id=r['id']) for r in rows])
                m=re.fullmatch(r'/api/admin/(\d+)/(approve|reject)',path)
                if m and method=='POST':
                    with connect() as c: n=c.execute("UPDATE resources SET status=? WHERE id=? AND status='pending'",('approved' if m[2]=='approve' else 'rejected',int(m[1]))).rowcount
                    return response(start,{'message':'Decisión registrada'} if n else {'error':'Aporte no encontrado'},'200 OK' if n else '404 Not Found')
            return response(start,{'error':'Ruta no encontrada'},'404 Not Found')
        if method!='GET': return response(start,{'error':'Método no permitido'},'405 Method Not Allowed')
        if path=='/': f=ROOT/'index.html'
        elif path.startswith(('/static/','/recursos/','/documentacion/')): f=ROOT/path.lstrip('/')
        else: return response(start,{'error':'No encontrado'},'404 Not Found')
        f=f.resolve()
        if not f.is_relative_to(ROOT) or not f.is_file() or (path!='/' and not any(f.is_relative_to(ROOT/x) for x in ['static','recursos','documentacion'])): return response(start,{'error':'No encontrado'},'404 Not Found')
        mime=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
        return response(start,f.read_bytes(),mime=mime+('; charset=utf-8' if mime.startswith('text/') else ''))
    except (sqlite3.Error,OSError): return response(start,{'error':'Servicio temporalmente no disponible'},'503 Service Unavailable')

class ThreadedServer(ThreadingMixIn,WSGIServer): daemon_threads=True
if __name__=='__main__':
    with make_server('0.0.0.0',int(os.environ.get('PORT','8000')),application,server_class=ThreadedServer) as server:
        print(f'Animal World listo: http://localhost:{server.server_port}',flush=True); server.serve_forever()
