import json
import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from finance_agents.server import Handler

class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.thread=Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def post(self,**body):
        with urlopen(Request(self.base+'/api/review',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=5) as r:
            return json.load(r)
    def test_static_and_health(self):
        for path in ['/','/style.css','/app.js','/health','/api/catalog']:
            with urlopen(self.base+path,timeout=5) as r: self.assertEqual(r.status,200)
    def test_billing_and_contract(self):
        for prompt,title in [('Show billing information','Billing information'),('What are the contractual payment terms?','Contract information'),('Compare billing and contract terms','Customer Billing Review Summary')]:
            self.assertEqual(self.post(agent='billing',prompt=prompt,customer_id='C101')['title'],title)
    def test_closing(self):
        self.assertEqual(self.post(agent='closing',prompt='Review closing issues')['title'],'Closing Escalation Summary')
    def test_declined(self):
        self.assertEqual(self.post(agent='closing',prompt='Approve the entry')['status'],'declined')
    def test_bad_request(self):
        with self.assertRaises(HTTPError) as err: self.post(agent='bad',prompt='hello')
        self.assertEqual(err.exception.code,400)
    def test_unknown_path(self):
        with self.assertRaises(HTTPError) as err: urlopen(self.base+'/data/demo.json',timeout=5)
        self.assertEqual(err.exception.code,404)
