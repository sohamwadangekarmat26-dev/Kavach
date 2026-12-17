import unittest
from semantic_tools import RISK_RECORDS, TOPIC_RECORDS, risk_assessment, retrieve_explanations, catalog
from locales import LOCALES
from extra_locales import LEVELS,MODES

class SemanticTests(unittest.TestCase):
    def test_catalog_all_languages(self):
        c=catalog()
        self.assertEqual(set(c),set(LOCALES))
        for lang in c:
            self.assertEqual(set(c[lang]),{r["id"] for r in TOPIC_RECORDS})
        self.assertEqual(set(LEVELS),set(LOCALES))
        self.assertEqual(set(MODES),set(LOCALES))
    def test_cross_language_exact(self):
        out=retrieve_explanations("OTP and PIN","English","Marathi")
        self.assertIsNone(out["annotated_original"])
        self.assertEqual(out["matches"][0]["explanation"],"एकदाच वापरायचा पडताळणी कोड")
        self.assertFalse(out["semantic_used"])
    def test_same_language(self):
        out=retrieve_explanations("Never share OTP","English","English")
        self.assertIn("Never share OTP (one-time verification code)",out["annotated_original"])
    def test_semantic_topic_selection(self):
        vectors=[[1,0] if r["id"]=="KYC" else [0,1] for r in TOPIC_RECORDS]
        out=retrieve_explanations("identity checking","English","Hindi",[1,0],vectors)
        self.assertEqual(out["matches"][0]["topic"],"KYC")
        self.assertEqual(out["matches"][0]["explanation"],"पहचान की जाँच")
    def test_semantic_abstention(self):
        vectors=[[1,0,0] for r in TOPIC_RECORDS]
        out=retrieve_explanations("library","English","Tamil",[0,1,0],vectors)
        self.assertEqual(out["matches"],[])
    def test_risk_high(self):
        vectors=[[1,0,0] if r["side"]=="risk" else [0,1,0] for r in RISK_RECORDS]
        self.assertEqual(risk_assessment([1,0,0],vectors)["level"],"HIGH CONCERN")
    def test_risk_elevated(self):
        # risk=0.72, protective=0.64, delta .08
        vectors=[[.72,(1-.72*.72)**.5,0] if r["side"]=="risk" else [.64,0,(1-.64*.64)**.5] for r in RISK_RECORDS]
        self.assertEqual(risk_assessment([1,0,0],vectors)["level"],"ELEVATED")
    def test_risk_uncertain_and_lower(self):
        vectors=[[1,0,0] if r["side"]=="risk" else [0,1,0] for r in RISK_RECORDS]
        self.assertEqual(risk_assessment([1,1,0],vectors)["level"],"UNCERTAIN")
        self.assertEqual(risk_assessment([0,0,1],vectors)["level"],"UNCERTAIN")
        self.assertEqual(risk_assessment([0,1,0],vectors)["level"],"LOWER CONCERN")
if __name__=="__main__": unittest.main()
