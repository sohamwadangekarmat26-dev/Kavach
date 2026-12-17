import unittest,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch,MagicMock
from dictionary_manager import Dictionary,online_lookup
from lexical_engine import spans,simplify_message,cached_public

class LexicalTests(unittest.TestCase):
    def test_dictionary_languages(self):
        d=Dictionary()
        self.assertEqual(len(d.rows),40)
        self.assertEqual(len(next(r for r in d.rows if r["id"]=="OTP")["definitions"]),23)
    def test_unicode_boundary(self):
        d=Dictionary()
        self.assertEqual([r["id"] for _,_,r in spans("यह गोपनीय है।",d.rows,"Hindi")],["confidential"])
        self.assertEqual(spans("यह अगोपनीयता है।",d.rows,"Hindi"),[])
    def test_preserve_url_and_email(self):
        r=simplify_message("OTP https://example.test/OTP a@OTP.test OTP","English","English",use_wordnet=False)
        self.assertEqual(r["simplified"],r["original"])
        self.assertEqual(len(r["annotations"]),2)
    def test_cross_language(self):
        r=simplify_message("KYC is mandatory.","English","Hindi",use_wordnet=False)
        self.assertIsNone(r["simplified"])
        self.assertEqual({i["definition"] for i in r["annotations"]},{"पहचान की जाँच","ज़रूरी"})
    def test_no_ai_no_rewrite(self):
        r=simplify_message("This is confidential.","English","English",use_wordnet=False)
        self.assertEqual(r["simplified"],r["original"])
        self.assertEqual(r["query_embedding_count"],0)
    def test_candidate_rank_and_final_verification(self):
        def fake(texts,k,b):
            return [[0,1] if "secret" in t else [1,0] for t in texts]
        text="Do not share confidential data. Amount ₹250."
        r=simplify_message(text,"English","English","dummy",use_wordnet=False,embedder=fake)
        self.assertEqual(r["simplified"],"Do not share private data. Amount ₹250.")
        self.assertEqual(r["applied_count"],1)
        self.assertEqual(r["verification_similarity"],1)
        self.assertEqual(r["annotations"][0]["options"][0]["word"],"private")
    def test_joint_rewrite_rejected(self):
        def fake(texts,k,b):
            return [[0,1] if "private" in t.lower() and ("required" in t.lower() or "necessary" in t.lower()) or "secret" in t.lower() else [1,0] for t in texts]
        text="Confidential information is mandatory."
        r=simplify_message(text,"English","English","dummy",use_wordnet=False,embedder=fake)
        self.assertEqual(r["simplified"],text)
        self.assertEqual(r["applied_count"],0)
    def test_weak_candidates(self):
        def fake(texts,k,b):
            return [[1,0] if "confidential" in t else [0,1] for t in texts]
        r=simplify_message("Keep confidential data.","English","English","dummy",use_wordnet=False,embedder=fake)
        self.assertEqual(r["simplified"],r["original"])
    def test_unknown_unchanged(self):
        r=simplify_message("Zorgleblorb.","English","English",use_wordnet=False)
        self.assertEqual(r["annotations"],[])
    def test_cache_only_public(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"test.sqlite"
            with patch("lexical_engine.embed_many") as unused:
                calls=[]
                def fake(texts,k,b):
                    calls.extend(texts);return [[1,0] for t in texts]
                cached_public(["public topic","another public topic"],"key",path=p,embedder=fake)
                cached_public(["public topic"],"key",path=p,embedder=fake)
                self.assertEqual(len(calls),2)
    def test_online_word_explicit(self):
        with patch("lexical_engine.online_lookup",return_value=([],"mock")) as lookup:
            simplify_message("This is confidential.","English","English",online_word="different",use_wordnet=False)
            lookup.assert_not_called()
            simplify_message("This is confidential.","English","English",online_word="confidential",use_wordnet=False)
            lookup.assert_called_once_with("confidential")
    def test_online_only_word_and_no_key(self):
        requests=MagicMock()
        requests.RequestException=type("RequestException",(Exception,),{})
        with patch.dict(sys.modules,{"requests":requests}):
            api=requests.get
            api.return_value.status_code=200
            api.return_value.json.return_value=[{"license":{"name":"test"},"meanings":[{"partOfSpeech":"noun","definitions":[{"definition":"test","synonyms":["example"]}]}]}]
            rows,_=online_lookup("example")
            self.assertEqual(len(rows),1)
            self.assertEqual(api.call_args.args[0],"https://api.dictionaryapi.dev/api/v2/entries/en/example")
            self.assertNotIn("headers",api.call_args.kwargs)
    def test_public_semantic_fallback(self):
        d=Dictionary()
        target=d.rows[0]["anchor"]
        with TemporaryDirectory() as tmp:
            def fake(texts,k,b):return [[1,0] if t in (target,"Temporary passcode for entry.") else [0,1] for t in texts]
            r=simplify_message("Temporary passcode for entry.","English","Hindi","key",use_wordnet=False,embedder=fake,cache_path=Path(tmp)/"test.sqlite")
            self.assertEqual(r["annotations"][0]["concept"],"OTP")
            self.assertIsNone(r["simplified"])

    def test_dynamic_wordnet_replacement_opt_in(self):
        sense={"definition":"the act of using something","candidates":["use"],"pos":"n","source":"Princeton WordNet"}
        def fake(texts,k,b):return [[1,0] for t in texts]
        with patch("lexical_engine.wordnet_lookup",side_effect=lambda w:([sense],"WordNet available") if w=="utilization" else ([],"WordNet available")):
            r=simplify_message("The utilization of funds is recorded.","English","English","dummy",embedder=fake,semantic_search=False,allow_external_rewrite=True)
            self.assertEqual(r["simplified"],"The use of funds is recorded.")
