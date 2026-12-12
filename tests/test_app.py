import os, tempfile, unittest
from pathlib import Path

class PocketShareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ['POCKETSHARE_DATA_DIR']=str(Path(cls.tmp.name)/'data')
        os.environ['POCKETSHARE_TOKEN_FILE']=str(Path(cls.tmp.name)/'token')
        os.environ['POCKETSHARE_TOKEN']='test-secret-token'
        import app as module
        cls.module=module
        cls.client=module.app.test_client()
        cls.auth={'X-Access-Token':'test-secret-token'}

    def setUp(self):
        import shutil
        for item in self.module.DATA_DIR.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_health_public(self): self.assertEqual(self.client.get('/api/health').status_code,200)
    def test_auth_required(self): self.assertEqual(self.client.get('/api/files').status_code,401)
    def test_upload_list_download_delete(self):
        r=self.client.post('/api/upload',headers=self.auth,data={'file':( __import__('io').BytesIO(b'hello'),'hello.txt')},content_type='multipart/form-data')
        self.assertEqual(r.status_code,201); self.assertEqual(r.json['file']['name'],'hello.txt')
        self.assertEqual(self.client.get('/api/files',headers=self.auth).json['count'],1)
        d=self.client.get('/api/download/hello.txt',headers=self.auth); self.assertEqual(d.data,b'hello')
        self.assertEqual(self.client.delete('/api/files/hello.txt',headers=self.auth).status_code,200)
    def test_duplicate_does_not_overwrite(self):
        import io
        for content in (b'one',b'two'):
            r=self.client.post('/api/upload',headers=self.auth,data={'file':(io.BytesIO(content),'same.txt')},content_type='multipart/form-data')
            self.assertEqual(r.status_code,201)
        names=[x['name'] for x in self.client.get('/api/files',headers=self.auth).json['files']]
        self.assertEqual(names,['same.txt','same_1.txt'])
    def test_invalid_path(self): self.assertEqual(self.client.get('/api/download/..%2Ftoken',headers=self.auth).status_code,404)
    def test_bad_token(self): self.assertEqual(self.client.get('/api/files',headers={'X-Access-Token':'wrong'}).status_code,401)

if __name__=='__main__': unittest.main()
