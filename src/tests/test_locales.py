import unittest
from locales import LOCALES, FIELDS, DECISION_FIELDS
from engine import load_references

class LocaleTests(unittest.TestCase):
    def test_all_languages(self):
        self.assertEqual(set(LOCALES),{r["language"] for r in load_references()})
        self.assertEqual(len(LOCALES),23)
    def test_required_strings(self):
        for lang,locale in LOCALES.items():
            self.assertEqual(set(locale),set(FIELDS),lang)
            self.assertTrue(all(isinstance(value,str) and value.strip() for value in locale.values()),lang)
            self.assertEqual(len({locale[key] for key in DECISION_FIELDS.values()}),3,lang)
    def test_localization_varies(self):
        for lang,locale in LOCALES.items():
            if lang!="English":
                self.assertNotEqual(locale["warning"],LOCALES["English"]["warning"])
                self.assertNotEqual(locale["title"],LOCALES["English"]["title"])
if __name__=="__main__": unittest.main()
