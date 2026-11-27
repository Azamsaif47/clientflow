import tempfile
import unittest
from pathlib import Path
from app import create_app


class ClientFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.app=create_app({'TESTING':True,'SECRET_KEY':'test-only','DATABASE':str(Path(self.tmp.name)/'db'),'DEMO_MODE':False})
        self.client=self.app.test_client()

    def tearDown(self):self.tmp.cleanup()

    def post(self,path,data=None,client=None):
        client=client or self.client
        client.get('/login')
        with client.session_transaction() as session:csrf=session['csrf']
        return client.post(path,data={**(data or {}),'csrf':csrf})

    def register(self,client=None,email='owner@example.com'):
        return self.post('/register',{'name':'Studio Owner','email':email,'password':'a-long-test-password'},client)

    def project(self):
        self.register()
        response=self.post('/new',{'name':'Website','client':'Fieldwork','description':'Brief','due_date':'2026-12-15'})
        self.assertEqual(response.status_code,302)
        return int(response.location.rsplit('/',1)[1])

    def test_auth_and_csrf(self):
        self.assertEqual(self.client.get('/').status_code,302)
        self.assertEqual(self.client.post('/register').status_code,403)
        self.register();self.assertEqual(self.client.get('/').status_code,200)
        self.post('/logout');self.assertEqual(self.client.get('/export').status_code,302)
        self.assertEqual(self.post('/login',{'email':'owner@example.com','password':'a-long-test-password'}).status_code,302)

    def test_isolation(self):
        project=self.project()
        other=self.app.test_client();self.register(other,'other@example.com')
        self.assertEqual(other.get(f'/projects/{project}').status_code,404)
        self.assertEqual(self.post(f'/projects/{project}/stage',{'stage':'completed'},other).status_code,404)
        self.assertEqual(other.get('/export').json['projects'],[])

    def test_client_approval_and_revocation(self):
        project=self.project()
        self.post(f'/projects/{project}/deliverables',{'title':'Design','description':'Review','due_date':'2026-12-01'})
        self.post('/deliverables/1/status',{'status':'review'})
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(self.app.config['DATABASE'])) as db:key=db.execute('SELECT portal_key FROM projects WHERE id=?',(project,)).fetchone()[0]
        guest=self.app.test_client()
        self.assertEqual(guest.get('/client/'+key).status_code,200)
        self.assertEqual(self.post(f'/client/{key}/decision/1',{'decision':'approved','feedback':'Looks good'},guest).status_code,302)
        self.assertEqual(self.client.get('/export').json['projects'][0]['deliverables'][0]['status'],'approved')
        self.assertEqual(self.post(f'/client/{key}/decision/1',{'decision':'approved'},guest).status_code,409)
        self.post(f'/projects/{project}/rotate-link')
        self.assertEqual(guest.get('/client/'+key).status_code,404)

    def test_validation_and_client_only_decision(self):
        project=self.project()
        self.assertEqual(self.post(f'/projects/{project}/deliverables',{'title':'Design','due_date':'not-a-date'}).status_code,400)
        self.post(f'/projects/{project}/deliverables',{'title':'Design','due_date':''})
        self.assertEqual(self.post('/deliverables/1/status',{'status':'approved'}).status_code,400)
        self.assertEqual(self.post(f'/projects/{project}/stage',{'stage':'invalid'}).status_code,400)

    def test_escaping_and_exports(self):
        project=self.project()
        self.post(f'/projects/{project}/comments',{'body':'<script>alert(1)</script>'})
        rendered=self.client.get(f'/projects/{project}').text
        self.assertIn('&lt;script&gt;',rendered)
        self.assertNotIn('<script>alert(1)</script>',rendered)
        self.assertNotIn('portal_key',self.client.get('/export').text)
        self.assertEqual(self.client.get('/demo').status_code,404)


if __name__=='__main__':unittest.main()
