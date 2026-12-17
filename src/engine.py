"""Kavach core. Param 2 embeddings + deterministic cosine-based screening."""
import hashlib, json, math, os, re, unicodedata
from pathlib import Path
from getpass import getpass

ROOT = Path(__file__).resolve().parent
ENDPOINT = "https://api-3cf4b59f.bharatgen.com/v1/embeddings"
MODEL = "param2-embedding"
# Initial hypotheses, not measured/calibrated fraud probabilities.
MIN_SIMILARITY = 0.68
CLASS_MARGIN = 0.080
INDICATOR_WINDOW = 0.06
INDICATOR_MIN = 0.65
INDICATORS = {
    "urgency":"Pressure to act before verifying",
    "threat":"Threat or intimidation",
    "impersonation":"Possible authority impersonation",
    "credential_request":"Request for sensitive authentication details",
    "payment_request":"Request for money or fees",
    "reward":"Unexpected reward or incentive",
    "secrecy":"Pressure not to consult others",
}
class DetectorError(Exception):
    pass

def unit(values):
    try:
        x = [float(v) for v in values]
        norm = math.sqrt(sum(v*v for v in x))
        if not x or not math.isfinite(norm) or norm <= 0:
            raise ValueError()
        return [v/norm for v in x]
    except (TypeError, ValueError, OverflowError):
        raise DetectorError("Invalid embedding vector.") from None

def embed(text, key):
    """Use the requests transport verified by the participant."""
    import requests
    try:
        response = requests.post(ENDPOINT,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            json={"model": MODEL, "input": text}, timeout=60, allow_redirects=False)
        if response.status_code != 200:
            raise DetectorError(f"API returned HTTP {response.status_code}. Check key, access window or rate limit.")
        return unit(response.json()["data"][0]["embedding"])
    except requests.RequestException:
        raise DetectorError("Unable to contact BharatGen. Check internet access.") from None
    except (KeyError, IndexError, TypeError, ValueError):
        raise DetectorError("Unexpected API response.") from None

def get_key():
    from key_store import read_key
    key = read_key()
    if not key:
        key = getpass("Enter your BharatGen API key (hidden): ").strip()
    if not key:
        raise DetectorError("API key required.")
    return key

def load_references():
    return json.loads((ROOT/"data"/"references.json").read_text(encoding="utf-8"))

def normalize_message(text):
    # Limited redaction; cannot identify all personal data. No links opened.
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"https?://\S+|www\.\S+", "[URL]", text, flags=re.IGNORECASE)
    text = re.sub(r"\b[^\s@]+@[^\s@]+\.[^\s@]+\b", "[EMAIL]", text)
    text = re.sub(r"(?<!\w)\d(?:[\s.-]?\d){3,}(?!\w)", "[NUMBER]", text)
    return " ".join(text.split())

def load_index(records, key, progress=print, cache_path=None):
    """Cache only synthetic reference vectors; resume interrupted indexing."""
    path = cache_path or ROOT/".cache"/"reference_vectors.json"
    fingerprint = hashlib.sha256(json.dumps([ENDPOINT,MODEL,records],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    cache = {"fingerprint":fingerprint,"vectors":{}}
    try:
        old=json.loads(path.read_text(encoding="utf-8"))
        if isinstance(old.get("vectors"),dict):
            if old.get("fingerprint")==fingerprint:
                cache=old
            else:
                # V1/v2 migration: only reuse exact unchanged prefix fingerprints.
                for size in (80,48):
                    if len(records)<=size:
                        continue
                    old_fp=hashlib.sha256(json.dumps([ENDPOINT,MODEL,records[:size]],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
                    if old.get("fingerprint")==old_fp:
                        old_ids={r["id"] for r in records[:size]}
                        cache["vectors"]={k:v for k,v in old["vectors"].items() if k in old_ids}
                        progress(f"Reusing {len(cache['vectors'])} unchanged original reference vectors.")
                        break
    except (OSError,ValueError,AttributeError):
        pass
    vectors=cache["vectors"]
    path.parent.mkdir(parents=True,exist_ok=True)
    for i, record in enumerate(records,1):
        rid=record["id"]
        if rid not in vectors:
            progress(f"Indexing synthetic reference {i}/{len(records)}...")
            vectors[rid]=embed(record["text"],key)
            tmp=path.with_suffix(".tmp")
            tmp.write_text(json.dumps(cache),encoding="utf-8")
            tmp.replace(path)
    result=[unit(vectors[r["id"]]) for r in records]
    if not result or len({len(v) for v in result}) != 1:
        raise DetectorError("Inconsistent reference dimensions. Delete .cache and retry.")
    return result

def classify(vector, records, vectors):
    vector=unit(vector)
    if len(records)!=len(vectors) or any(len(v)!=len(vector) for v in vectors):
        raise DetectorError("Reference and query dimensions differ. Delete .cache and retry.")
    ranked=sorted([(r,sum(a*b for a,b in zip(vector,v))) for r,v in zip(records,vectors)],
                  key=lambda p:p[1],reverse=True)
    suspicious=[p for p in ranked if p[0]["label"]=="suspicious"]
    legitimate=[p for p in ranked if p[0]["label"]=="legitimate"]
    if not suspicious or not legitimate:
        raise DetectorError("Both reference classes are required.")
    def avg_top(items):
        selected=items[:2]
        return sum(s for _,s in selected)/len(selected)
    s,l=avg_top(suspicious),avg_top(legitimate)
    margin=s-l
    if max(s,l)<MIN_SIMILARITY or abs(margin)<CLASS_MARGIN:
        decision="UNCERTAIN"
    elif margin>=CLASS_MARGIN:
        decision="SUSPICIOUS"
    else:
        decision="LOWER CONCERN"
    # Candidate indicators only from strong, near-best suspicious references.
    # Do not claim that the indicator is proven present in the input.
    candidates={}
    if decision!="LOWER CONCERN":
        best=suspicious[0][1]
        for ref,score in suspicious:
            if score<INDICATOR_MIN or score<best-INDICATOR_WINDOW:
                continue
            for tag in ref["indicators"]:
                candidates[tag]=max(score,candidates.get(tag,-1))
    indicators=[{"id":tag,"description":INDICATORS[tag],"similarity":round(score,4)}
                for tag,score in sorted(candidates.items(),key=lambda p:-p[1])]
    return {"decision":decision,"suspicious_similarity":round(s,4),"legitimate_similarity":round(l,4),
            "margin":round(margin,4),"candidate_indicators":indicators,
            "nearest_suspicious":{"id":suspicious[0][0]["id"],"language":suspicious[0][0]["language"],"similarity":round(suspicious[0][1],4)},
            "nearest_legitimate":{"id":legitimate[0][0]["id"],"language":legitimate[0][0]["language"],"similarity":round(legitimate[0][1],4)}}

def analyze(text, key, records, vectors):
    clean=normalize_message(text)
    if len(clean)<12 or len(clean)>1200:
        return {"decision":"UNCERTAIN","reason":"Provide a complete message of 12–1200 characters.","candidate_indicators":[]}
    return classify(embed(clean,key),records,vectors)
