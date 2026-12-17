import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from engine import ROOT,DetectorError
from intent_screen import RECORDS,OLD_RECORDS,PAIRED,prepare_matrix,classify_scores,compare_intent,intent_index,fingerprint,screen
from run_simplification_challenges import exact_cases,evaluate

def scores(mapping,default=.3):
    return [mapping.get(r["id"],default) for r in RECORDS]

class IntentV8Tests(unittest.TestCase):
    def test_multi_indicator_despite_tied_top(self):
        # V7 observed paired scores; ordinary and ambiguity scores are simulated.
        s=scores({"reported_credentials:risk":.7503,"reported_credentials:protective":.7462,
                  "login_access:risk":.7466,"login_access:protective":.6341,
                  "coercion:risk":.7384,"coercion:protective":.5644})
        out=classify_scores(s)
        self.assertIn(out["level"],("ELEVATED","HIGH CONCERN"))
        self.assertEqual(out["distinct_risk_indicators"],2)
    def test_ambiguous(self):
        out=classify_scores(scores({"ambiguous:payment_question":.79,"ordinary_payment:protective":.74,
                                    "ordinary_payment:risk":.58}))
        self.assertEqual(out["level"],"UNCERTAIN")
    def test_ordinary(self):
        self.assertEqual(classify_scores(scores({"ordinary:workplace":.73}))["level"],"LOWER CONCERN")
    def test_unknown(self):
        self.assertEqual(classify_scores(scores({}))["level"],"UNCERTAIN")
    def test_protective(self):
        self.assertEqual(classify_scores(scores({"direct_credentials:protective":.88,"direct_credentials:risk":.71}))["level"],"LOWER CONCERN")
    def test_conflict(self):
        self.assertEqual(classify_scores(scores({"coercion:risk":.85,"coercion:protective":.55,
                         "direct_credentials:protective":.84,"direct_credentials:risk":.6}))["level"],"UNCERTAIN")
    def test_repeat_topic_not_two(self):
        out=classify_scores(scores({"login_access:risk":.71,"login_access:protective":.60,
                                   "direct_credentials:risk":.72,"direct_credentials:protective":.61}))
        self.assertEqual(out["distinct_risk_indicators"],1)
    def test_numpy_normalization(self):
        m=prepare_matrix([[2,0] if r["id"]=="ordinary:workplace" else [0,1] for r in RECORDS])
        self.assertEqual(compare_intent([3,0],m)["level"],"LOWER CONCERN")
        with self.assertRaises(DetectorError):compare_intent([1,2,3],m)
    def test_migrate_and_cache(self):
        with TemporaryDirectory() as tmp,patch("intent_screen.embed_many",side_effect=lambda texts,key,batch:[[1,0] for t in texts]) as api:
            path=Path(tmp)/"intent_v8.json"
            (path.parent/"contrastive_prototypes.json").write_text(json.dumps({"fingerprint":fingerprint(OLD_RECORDS),"vectors":{r["id"]:[1,0] for r in OLD_RECORDS}}))
            m=intent_index("dummy",lambda _:None,True,path)
            self.assertEqual(m.shape,(len(RECORDS),2))
            self.assertEqual(sum(len(c.args[0]) for c in api.call_args_list),len(RECORDS)-len(PAIRED))
            before=api.call_count
            intent_index("dummy",lambda _:None,True,path)
            self.assertEqual(api.call_count,before)
    def test_short_message_one_embedding(self):
        m=prepare_matrix([[1,0] for r in RECORDS])
        with patch("intent_screen.embed_many",return_value=[[1,0]]) as api:
            result=screen("A completely ordinary message.", "dummy",m)
            self.assertEqual(len(api.call_args.args[0]),1)
            self.assertEqual(result["window_count"],1)
    def test_fresh_dataset(self):
        rows=json.loads((ROOT/"data"/"v8_challenges.json").read_text())
        prior=json.loads((ROOT/"data"/"fresh_challenges.json").read_text())
        self.assertFalse({r["text"] for r in rows}&({r["text"] for r in prior}|{r["text"] for r in RECORDS}))
        self.assertTrue(any(len(r["text"])>720 for r in rows))

class ReadingAidV8Tests(unittest.TestCase):
    def test_46_language_routes(self):
        cases=list(exact_cases())
        self.assertEqual(len(cases),46)
        for row in cases:
            with self.subTest(id=row["id"]):
                out=evaluate(row)
                self.assertTrue(out["exact_topic_set"] and out["routing_ok"] and out["target_catalog_ok"])
                self.assertIn("Do not share OTP.",out["annotated_original"] or row["text"])
    def test_preserves_negation_amount_and_url(self):
        from plain_language import simplify
        text="Never disclose OTP. Pay ₹250 only after checking https://example.test/OTP. OTP."
        out=simplify(text,"English")
        self.assertEqual(out["text"].replace(" (one-time verification code)",""),text)
        self.assertEqual(out["text"].count("one-time verification code"),1)
    def test_paraphrase_catalog_and_abstention(self):
        from semantic_tools import TOPIC_RECORDS
        vectors=[[1,0] if r["id"]=="KYC" else [0,1] for r in TOPIC_RECORDS]
        row=dict(id="mock",source_language="English",target_language="Hindi",text="Confirm customer identity",expected_topics=["KYC"])
        out=evaluate(row,[1,0],vectors)
        self.assertTrue(out["exact_topic_set"] and out["target_catalog_ok"] and out["routing_ok"])
        self.assertIsNone(out["annotated_original"])
        vectors=[[1,0] for r in TOPIC_RECORDS]
        row.update(text="The garden is lovely",expected_topics=[])
        self.assertTrue(evaluate(row,[0,1],vectors)["exact_topic_set"])
