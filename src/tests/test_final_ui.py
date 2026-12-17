import os,sys,unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
from locales import LOCALES
from ui_text import UI,REGION
from theme import hero_html,styles
from key_store import read_key,store_key

class FinalUiTests(unittest.TestCase):
    def test_language_theme_and_artwork(self):
        self.assertEqual(set(UI),set(LOCALES))
        self.assertEqual(set(REGION),set(LOCALES))
        for lang in LOCALES:
            self.assertNotEqual(UI[lang]["light"],UI[lang]["dark"])
            self.assertIn("data:image/jpeg;base64,",hero_html(lang,LOCALES[lang]["name"],LOCALES[lang]["title"],"dark"))
    def test_theme_palettes(self):
        self.assertNotEqual(styles("dark"),styles("light"))
        self.assertIn("#07121f",styles("dark"))
        self.assertIn("#f0f6f8",styles("light"))
    def test_env_precedence(self):
        with patch.dict(os.environ,{"PARAM_API_KEY":" test-key "}):
            self.assertEqual(read_key(),"test-key")
    def test_credential_store(self):
        keyring=MagicMock()
        keyring.get_password.return_value="dummy"
        with patch.dict(sys.modules,{"keyring":keyring}),patch.dict(os.environ,{"PARAM_API_KEY":""}):
            store_key("dummy")
            self.assertEqual(read_key(),"dummy")
            keyring.set_password.assert_called_once()
    def test_empty_key(self):
        with self.assertRaises(ValueError):store_key("  ")
