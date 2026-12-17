import unittest, math, json
from unittest.mock import patch,MagicMock
from pathlib import Path
from tempfile import TemporaryDirectory
from engine import ROOT,DetectorError
from prototype_screen import RECORDS, compare_prototypes, contextual_windows, combine, screen, prototype_index, batch_embed, UnsupportedBatch
import sys

class PrototypeTests(unittest.TestCase):
    def test_risk_and_protective(self):
        vectors=[[1,0,0] if r["side"]=="risk" else [0,1,0] for r in RECORDS]
        self.assertEqual(compare_prototypes([1,0,0],vectors)["level"],"HIGH CONCERN")
        self.assertEqual(compare_prototypes([0,1,0],vectors)["level"],"LOWER CONCERN")
        self.assertEqual(compare_prototypes([1,1,0],vectors)["level"],"UNCERTAIN")
        self.assertEqual(compare_prototypes([0,0,1],vectors)["level"],"UNCERTAIN")
    def test_context_conflict(self):
        r={"level":"HIGH CONCERN","margin":.2}
        l={"level":"LOWER CONCERN","margin":-.2}
        self.assertEqual(combine([r,l])["level"],"UNCERTAIN")
    def test_short_one_window(self):
        self.assertEqual(contextual_windows("Never share your code."),["Never share your code."])
    def test_long_context(self):
        s=" ".join([f"word{i}" for i in range(230)])
        windows=contextual_windows(s)
        self.assertGreater(len(windows),1)
        self.assertTrue(all(len(w)<=1200 for w in windows))
        self.assertTrue(all(w in windows[0] or any(w in x for x in windows) for w in s.split()))
        self.assertIn("word229",windows[-1])
    def test_cache(self):
        with TemporaryDirectory() as tmp,patch("prototype_screen.embed_many",side_effect=lambda texts,key,batch:[[1,0] for _ in texts]) as api:
            p=Path(tmp)/"cache.json"
            self.assertEqual(len(prototype_index("dummy",lambda _:None,True,p)),24)
            prototype_index("dummy",lambda _:None,True,p)
            self.assertEqual(api.call_count,3)
    def test_batch_order(self):
        requests=MagicMock()
        requests.RequestException=type("RequestException",(Exception,),{})
        response=requests.post.return_value
        response.status_code=200
        response.json.return_value={"data":[{"index":1,"embedding":[0,1]},{"index":0,"embedding":[1,0]}]}
        with patch.dict(sys.modules,{"requests":requests}):
            self.assertEqual(batch_embed(["a","b"],"dummy"),[[1,0],[0,1]])
            response.status_code=422
            with self.assertRaises(UnsupportedBatch):batch_embed(["a","b"],"dummy",probe=True)
            response.status_code=403
            with self.assertRaises(DetectorError):batch_embed(["a","b"],"dummy",probe=True)
    def test_fresh_unique(self):
        old=json.loads((ROOT/"data"/"challenges.json").read_text(encoding="utf-8"))
        fresh=json.loads((ROOT/"data"/"fresh_challenges.json").read_text(encoding="utf-8"))
        self.assertEqual(len(fresh),16)
        self.assertFalse({r["text"] for r in old}&{r["text"] for r in fresh})
        self.assertFalse({r["text"] for r in RECORDS}&{r["text"] for r in fresh})
if __name__=="__main__":unittest.main()
