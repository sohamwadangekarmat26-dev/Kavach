"""Lexical resources only: no additional AI model. Optional online word lookup."""
import json
import re
from pathlib import Path
from urllib.parse import quote
from engine import ROOT

class Dictionary:
    def __init__(self,folder=None):
        self.folder=Path(folder or ROOT/"dictionaries")
        self.rows=[]
        seen=set()
        for path in [self.folder/"core.json",*sorted(self.folder.glob("*.lexicon.json"))]:
            for row in json.loads(path.read_text(encoding="utf-8")):
                if row["id"] in seen: raise ValueError("Duplicate concept ID: "+row["id"])
                seen.add(row["id"])
                if not isinstance(row["anchor"],str) or not row["anchor"].strip(): raise ValueError("Missing anchor")
                for field in ("terms","definitions","alternatives"):
                    if not isinstance(row[field],dict): raise ValueError("Invalid dictionary field")
                self.rows.append(row)
        self.common=json.loads((self.folder/"common_words.json").read_text(encoding="utf-8"))
        p=self.folder/"frequency.json"
        self.frequency=json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    def ease(self,word,language):
        # Heuristic only: common-list membership, length and optional external counts.
        import math
        terms=word.casefold().split()
        common=self.common.get(language,[])
        freq=self.frequency.get(language,{})
        bonus=sum(math.log1p(max(0,float(freq.get(t,0)))) for t in terms)/max(1,len(terms))
        return .02*sum(t in common for t in terms)/max(1,len(terms))+.003*bonus-.001*len(word)

def wordnet_lookup(word):
    """Read the public lexical graph, not an NLP tagger or model."""
    try:
        from nltk.corpus import wordnet
        senses=wordnet.synsets(word)
        return [{"definition":s.definition(),"candidates":[l.name().replace("_"," ") for l in s.lemmas() if l.name().replace("_"," ").casefold()!=word.casefold()],"pos":s.pos(),"source":"Princeton WordNet","url":"https://wordnet.princeton.edu/","license":"WordNet 3.0"}
                for s in senses[:6]],"WordNet available"
    except (ImportError,LookupError):
        return [],"WordNet is not installed; use the optional download command."

def online_lookup(word):
    """Only explicitly entered, standalone English words. No keys, context or user message."""
    if not re.fullmatch(r"[a-z]{4,32}",word): return [],"Enter a lowercase English dictionary word (4–32 letters)."
    import requests
    try:
        r=requests.get("https://api.dictionaryapi.dev/api/v2/entries/en/"+quote(word,safe=""),timeout=8,allow_redirects=False)
        if r.status_code==404: return [],"No online entry found."
        if r.status_code!=200: return [],f"Online dictionary unavailable (HTTP {r.status_code})."
        items=[]
        for entry in r.json()[:2]:
            lic=entry.get("license") or {}
            urls=entry.get("sourceUrls") or []
            for meaning in entry.get("meanings",[]):
                for sense in meaning.get("definitions",[])[:3]:
                    items.append({"definition":sense.get("definition",""),"candidates":sense.get("synonyms",[])+meaning.get("synonyms",[]),"pos":meaning.get("partOfSpeech",""),"source":"Free Dictionary API","url":urls[0] if urls else "https://dictionaryapi.dev/","license":lic.get("name","See provider terms"),"license_url":lic.get("url","")})
        return items[:8],"Online dictionary lookup complete"
    except (requests.RequestException,ValueError,TypeError,KeyError,AttributeError):
        return [],"Online dictionary unavailable or response malformed."
