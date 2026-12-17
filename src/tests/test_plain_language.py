import unittest
from locales import LOCALES
from plain_language import PLAIN, simplify, KEYS

class PlainLanguageTests(unittest.TestCase):
    def test_language_coverage(self):
        self.assertEqual(set(PLAIN),set(LOCALES))
        for d in PLAIN.values():
            self.assertEqual(set(d),set(KEYS))
            self.assertTrue(all(isinstance(x,str) and x.strip() for x in d.values()))
    def test_english_explains_terms(self):
        r=simplify("Do not share OTP, PIN or CVV.","English")
        self.assertEqual(set(r["terms"]),{"OTP","PIN","CVV"})
        self.assertIn("Do not share OTP (one-time verification code)",r["text"])
        self.assertIn("CVV (card security code).",r["text"])
    def test_hindi_original_negation_preserved(self):
        r=simplify("अपना ओटीपी किसी को न बताएं।","Hindi")
        self.assertIn("अपना ओटीपी (एक बार इस्तेमाल होने वाला सत्यापन कोड) किसी को न बताएं।",r["text"])
    def test_no_match(self):
        original="I will meet you tomorrow at 5.30."
        self.assertEqual(simplify(original,"English"),{"text":original,"terms":{}})
    def test_protect_urls_and_email(self):
        original="https://example.test/OTP and KYC@example.test"
        self.assertEqual(simplify(original,"English"),{"text":original,"terms":{}})
    def test_expands_once_and_preserves_values(self):
        r=simplify("OTP is private. Do not share OTP. ₹100.50 and 1234.","English")
        self.assertEqual(r["text"].count("one-time verification code"),1)
        self.assertIn("₹100.50 and 1234.",r["text"])
    def test_every_language_outputs_definition(self):
        for lang in LOCALES:
            self.assertEqual(simplify("OTP",lang)["terms"]["OTP"],PLAIN[lang]["OTP"])
if __name__=="__main__": unittest.main()
