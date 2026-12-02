import io,json,os,tempfile,unittest
from pathlib import Path
import app
class TestApp(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();app.DB=Path(self.tmp.name)/'test.db';os.environ['ADMIN_TOKEN']='test-secret'
 def tearDown(self): self.tmp.cleanup();os.environ.pop('ADMIN_TOKEN',None)
 def request(self,path,method='GET',body=None,token=''):
  raw=json.dumps(body).encode() if body is not None else b'';status=[]
  out=b''.join(app.application({'PATH_INFO':path,'REQUEST_METHOD':method,'CONTENT_LENGTH':str(len(raw)),'wsgi.input':io.BytesIO(raw),'HTTP_AUTHORIZATION':token},lambda s,h:status.append(s)))
  return int(status[0].split()[0]),out
 def test_catalog(self):
  s,b=self.request('/api/resources');self.assertEqual(s,200);rows=json.loads(b);self.assertEqual(len(rows),10)
  for r in rows:self.assertEqual(self.request(r['url'])[0],200)
  self.assertEqual(self.request('/')[0],200);self.assertEqual(self.request('/static/script.js')[0],200);self.assertEqual(self.request('/static/../app.py')[0],404)
 def test_moderation(self):
  d=dict(title='Prueba',author='Docente',topic='Alimentación',type='Guía',description='Descripción',objective='Objetivo',url='https://example.org/resource',license='CC BY 4.0',format='PDF',keywords='animal')
  self.assertEqual(self.request('/api/submit','POST',d)[0],201);self.assertEqual(len(json.loads(self.request('/api/resources')[1])),10)
  self.assertEqual(self.request('/api/admin/pending')[0],401); token='Bearer test-secret';r=json.loads(self.request('/api/admin/pending',token=token)[1]);self.assertEqual(len(r),1)
  self.assertEqual(self.request(f'/api/admin/{r[0]["id"]}/approve','POST',token=token)[0],200);self.assertEqual(len(json.loads(self.request('/api/resources')[1])),11)
  d['url']='javascript:alert(1)';self.assertEqual(self.request('/api/submit','POST',d)[0],400)
if __name__=='__main__': unittest.main()
