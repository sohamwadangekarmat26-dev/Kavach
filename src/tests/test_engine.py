import unittest
from unittest.mock import patch, MagicMock
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import math
import sys
from engine import (classify, load_references, unit, embed, load_index,
                    normalize_message, DetectorError, analyze, INDICATORS)

RECORDS=[
    {"id":"s1","language":"English","label":"suspicious","indicators":["urgency","threat"],"text":"sample"},
    {"id":"s2","language":"Hindi","label":"suspicious","indicators":["urgency"],"text":"sample"},
    {"id":"l1","language":"English","label":"legitimate","indicators":[],"text":"sample"},
    {"id":"l2","language":"Marathi","label":"legitimate","indicators":[],"text":"sample"},
]
VECTORS=[[1,0,0],[1,0,0],[0,1,0],[0,1,0]]

class TestCore(unittest.TestCase):
    def test_suspicious(self):
        r=classify([1,0,0],RECORDS,VECTORS)
        self.assertEqual(r["decision"],"SUSPICIOUS")
        self.assertIn("urgency",[i["id"] for i in r["candidate_indicators"]])
    def test_legitimate(self):
        r=classify([0,1,0],RECORDS,VECTORS)
        self.assertEqual(r["decision"],"LOWER CONCERN")
        self.assertEqual(r["candidate_indicators"],[])
    def test_uncertain_close(self):
        self.assertEqual(classify([1,1,0],RECORDS,VECTORS)["decision"],"UNCERTAIN")
    def test_uncertain_unrelated(self):
        self.assertEqual(classify([0,0,1],RECORDS,VECTORS)["decision"],"UNCERTAIN")
    def test_dimensions(self):
        with self.assertRaises(DetectorError):
            classify([1,0],RECORDS,VECTORS)
    def test_normalization(self):
        self.assertEqual(unit([3,4]),[0.6,0.8])
        with self.assertRaises(DetectorError): unit([0,0])
    def test_redaction(self):
        message=normalize_message("Use https://example.test and abc@example.test with 123456.")
        self.assertNotIn("example.test",message)
        self.assertNotIn("123456",message)
    def test_short_input(self):
        with patch("engine.embed") as api:
            self.assertEqual(analyze("Hi","x",RECORDS,VECTORS)["decision"],"UNCERTAIN")
            api.assert_not_called()
    def test_corpus(self):
        r=load_references()
        self.assertEqual(len(r),156)
        self.assertEqual(len({x["id"] for x in r}),156)
        self.assertEqual(len({x["text"] for x in r}),156)
        for label in ["suspicious","legitimate"]:
            self.assertEqual(sum(x["label"]==label for x in r),78)
        self.assertEqual(len({x["language"] for x in r}),23)
        self.assertTrue(all(set(x["indicators"])<=set(INDICATORS) for x in r))
    def test_api_format(self):
        requests=MagicMock()
        requests.RequestException=type("RequestException",(Exception,),{})
        response=requests.post.return_value
        response.status_code=200
        response.json.return_value={"data":[{"embedding":[3,4]}]}
        with patch.dict(sys.modules,{"requests":requests}):
            self.assertEqual(embed("नमस्ते","fake-test-key"),[.6,.8])
        self.assertEqual(requests.post.call_args.kwargs["json"],{"model":"param2-embedding","input":"नमस्ते"})
        self.assertEqual(requests.post.call_args.kwargs["headers"]["Authorization"],"Bearer fake-test-key")
    def test_challenge_separation(self):
        from engine import ROOT
        challenges=json.loads((ROOT/"data"/"challenges.json").read_text(encoding="utf-8"))
        self.assertEqual(len(challenges),16)
        self.assertFalse(set(x["text"] for x in challenges)&set(x["text"] for x in load_references()))
    def test_v1_cache_migration(self):
        from engine import ENDPOINT,MODEL
        import hashlib
        refs=load_references()
        fp=hashlib.sha256(json.dumps([ENDPOINT,MODEL,refs[:48]],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        with TemporaryDirectory() as tmp, patch("engine.embed",return_value=[1,0]) as api:
            p=Path(tmp)/"vectors.json"
            p.write_text(json.dumps({"fingerprint":fp,"vectors":{r["id"]:[1,0] for r in refs[:48]}}))
            self.assertEqual(len(load_index(refs,"fake",lambda _:None,p)),156)
            self.assertEqual(api.call_count,108)
    def test_v2_cache_migration(self):
        from engine import ENDPOINT,MODEL
        import hashlib
        refs=load_references()
        fp=hashlib.sha256(json.dumps([ENDPOINT,MODEL,refs[:80]],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        with TemporaryDirectory() as tmp, patch("engine.embed",return_value=[1,0]) as api:
            p=Path(tmp)/"vectors.json"
            p.write_text(json.dumps({"fingerprint":fp,"vectors":{r["id"]:[1,0] for r in refs[:80]}}))
            self.assertEqual(len(load_index(refs,"fake",lambda _:None,p)),156)
            self.assertEqual(api.call_count,76)
    def test_cache(self):
        with TemporaryDirectory() as tmp, patch("engine.embed",return_value=[1,0]) as api:
            p=Path(tmp)/"vectors.json"
            load_index(RECORDS,"fake",lambda _:None,p)
            load_index(RECORDS,"fake",lambda _:None,p)
            self.assertEqual(api.call_count,4)
            self.assertNotIn("fake",p.read_text())

if __name__=="__main__":
    unittest.main()
