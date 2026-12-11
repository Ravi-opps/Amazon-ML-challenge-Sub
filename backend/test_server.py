import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from backend.server import Handler


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def post(self, body):
        req = urllib.request.Request(self.base + "/match", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    def test_health(self):
        with urllib.request.urlopen(self.base + "/health") as r:
            self.assertEqual(json.load(r), {"status": "ok"})

    def test_match(self):
        q = {"entity_id": "S1-1", "business_name": "Acme Corporation Pvt Ltd",
             "business_address": "12 MG Road, Pune", "country": "India"}
        c = [
            {"entity_id": "S2-1", "business_name": "ACME CORP PRIVATE LIMITED",
             "business_address": "12 M G Rd Pune", "country": "India"},
            {"entity_id": "S2-2", "business_name": "Zenith Bakery",
             "business_address": "5 Main St", "country": "India"},
            {"entity_id": "S2-3", "business_name": "Acme Corporation Pvt Ltd",
             "business_address": "12 MG Road, Pune", "country": "US"},
        ]
        status, out = self.post({"query": q, "candidates": c})
        self.assertEqual(status, 200)
        self.assertEqual([m["entity_id"] for m in out["matches"]], ["S2-1"])

    def test_bad_request(self):
        self.assertEqual(self.post({"query": {}, "candidates": []})[0], 400)


if __name__ == "__main__":
    unittest.main()
