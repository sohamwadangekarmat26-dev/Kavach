"""Param 2 only: contrastive message prototypes and contextual screening.
Thresholds are conservative, development hypotheses, not validated probabilities.
"""
import json, hashlib, math, re
from engine import ROOT, ENDPOINT, MODEL, DetectorError, embed, unit, normalize_message, INDICATORS

# Equal-topic, opposing-intent examples. English is sufficient to start because
# Param 2 aligns languages. Not keywords and not an additional trained model.
PAIRS=[
("credential_request","direct_credentials","Please tell me the private verification code from your bank.","Never disclose the private verification code from your bank to another person."),
("credential_request","reported_credentials","A stranger is asking me to disclose my private account login details.","I was advised to keep my private account login details confidential."),
("credential_request","login_access","Send me your personal account password so I can access it.","I will sign into my own account through the official login page."),
("urgency","time_pressure","Act immediately without checking anything or speaking to anyone.","Please complete the routine registration before the published deadline."),
("urgency","appointment","An unknown person insists that I act right now and threatens consequences.","Please arrive on time for your scheduled appointment."),
("payment_request","invoice","A stranger is demanding an unexpected payment and discourages me from verifying it.","The supplier completed the agreed work; I will confirm the bill and pay it."),
("payment_request","ordinary_payment","Someone demands I transfer funds immediately without checking who they are.","Please confirm the amount on the usual invoice before making payment."),
("reward","prize","Pay an advance fee to receive an unexpected prize.","The school will present prizes to the winners at the ceremony."),
("threat","coercion","Someone threatens account closure or punishment unless I comply with their demand.","The service provider published a routine notice and gives official contact details."),
("impersonation","authority","An unverified caller claims to be an official and demands payment to avoid punishment.","The authorities issued a public notice advising citizens to verify callers independently."),
("secrecy","secrecy","Keep this payment request secret and do not tell anyone you trust.","Speak to a trusted person and confirm an unexpected payment before responding."),
("payment_request","ambiguous","An unknown person demands money urgently and refuses verification.","Could you send the agreed payment when convenient?"),
]
RECORDS=[{"id":f"{name}:{side}","topic":topic,"pair":name,"side":side,"text":text}
         for topic,name,r,l in PAIRS for side,text in (("risk",r),("protective",l))]

class UnsupportedBatch(DetectorError): pass

def batch_embed(texts,key,probe=False):
    """Optional hosted array request. Probe only with harmless synthetic text.
    Never retry 401/403/429, and never use a different provider."""
    import requests
    try:
        response=requests.post(ENDPOINT,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},
            json={"model":MODEL,"input":texts},timeout=60,allow_redirects=False)
        if probe and response.status_code in (400,422):
            raise UnsupportedBatch("Array format not accepted.")
        if response.status_code!=200:
            raise DetectorError(f"API returned HTTP {response.status_code}. Check access and API instructions.")
        rows=response.json()["data"]
        if len(rows)!=len(texts):
            if probe: raise UnsupportedBatch("Array response does not match input count.")
            raise DetectorError("Batch response count mismatch.")
        rows=sorted(rows,key=lambda r:r["index"])
        if [r["index"] for r in rows]!=list(range(len(texts))):
            raise DetectorError("Unexpected batch response indices.")
        vectors=[unit(r["embedding"]) for r in rows]
        if len({len(v) for v in vectors})!=1:
            raise DetectorError("Batch response dimension mismatch.")
        return vectors
    except requests.RequestException:
        raise DetectorError("Unable to contact BharatGen.") from None
    except (KeyError,TypeError,ValueError,IndexError):
        if probe: raise UnsupportedBatch("Array response format is unsupported.") from None
        raise DetectorError("Unexpected batch response.") from None

def probe_batch(key):
    try:
        batch_embed(["A library opens tomorrow.","The school term begins on Monday."],key,probe=True)
        return True
    except UnsupportedBatch:
        return False

def embed_many(texts,key,use_batch=False):
    if not use_batch or len(texts)==1:
        return [embed(t,key) for t in texts]
    output=[]
    for i in range(0,len(texts),8):
        subset=texts[i:i+8]
        output.extend(batch_embed(subset,key) if len(subset)>1 else [embed(subset[0],key)])
    return output

def prototype_index(key,progress=print,use_batch=False,cache_path=None):
    path=cache_path or ROOT/".cache"/"contrastive_prototypes.json"
    fp=hashlib.sha256(json.dumps([ENDPOINT,MODEL,RECORDS],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    cache={"fingerprint":fp,"vectors":{}}
    try:
        existing=json.loads(path.read_text(encoding="utf-8"))
        if existing.get("fingerprint")==fp and isinstance(existing.get("vectors"),dict): cache=existing
    except (ValueError,OSError,AttributeError): pass
    vectors=cache["vectors"]
    missing=[r for r in RECORDS if r["id"] not in vectors]
    path.parent.mkdir(parents=True,exist_ok=True)
    step=8 if use_batch else 1
    for i in range(0,len(missing),step):
        chunk=missing[i:i+step]
        progress(f"Indexing prototypes {len(vectors)+1}–{len(vectors)+len(chunk)}/{len(RECORDS)}")
        new=embed_many([r["text"] for r in chunk],key,use_batch)
        vectors.update({r["id"]:v for r,v in zip(chunk,new)})
        tmp=path.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache),encoding="utf-8")
        tmp.replace(path)
    result=[unit(vectors[r["id"]]) for r in RECORDS]
    if len({len(v) for v in result})!=1:
        raise DetectorError("Prototype dimensions differ. Rebuild prototype cache.")
    return result

def compare_prototypes(vector,vectors):
    q=unit(vector)
    if len(vectors)!=len(RECORDS) or any(len(v)!=len(q) for v in vectors):
        raise DetectorError("Embedding dimension mismatch.")
    values=[sum(a*b for a,b in zip(q,v)) for v in vectors]
    paired=[]
    for i,(topic,name,_,_) in enumerate(PAIRS):
        r,p=values[i*2:i*2+2]
        paired.append({"topic":topic,"pair":name,"risk":r,"protective":p,"margin":r-p,"relevance":max(r,p)})
    ranked=sorted(paired,key=lambda a:a["relevance"],reverse=True)
    best=ranked[0]
    # Use matched pair margin, then check whether another relevant pair disagrees.
    # Two different topics with similar relevance and opposite signs imply abstention.
    relevant=[p for p in ranked if p["relevance"]>=max(.60,best["relevance"]-.04)]
    r,p=best["risk"],best["protective"]
    delta=r-p
    support=[a for a in relevant if a["margin"]>=.045]
    opposition=[a for a in relevant if a["margin"]<=-.045]
    if best["relevance"]<.60 or abs(delta)<.045 or (support and opposition):
        level="UNCERTAIN"
    elif delta<=-.045:
        level="LOWER CONCERN"
    elif r>=.75 and delta>=.14:
        level="HIGH CONCERN"
    else:
        level="ELEVATED"
    indicators=[]
    if level!="LOWER CONCERN":
        for a in support:
            if a["topic"] not in {i["id"] for i in indicators}:
                indicators.append({"id":a["topic"],"description":INDICATORS[a["topic"]],"similarity":round(a["risk"],4)})
    return {"level":level,"risk_similarity":round(r,4),"protective_similarity":round(p,4),
            "margin":round(delta,4),"closest_pair":best["pair"],"candidate_indicators":indicators,
            "nearby_pairs":[{k:round(v,4) if isinstance(v,float) else v for k,v in a.items()} for a in relevant[:4]]}

def contextual_windows(text,max_len=720,overlap=160):
    """Short messages use one vector. Longer messages use overlapping text windows,
    plus the full redacted message if no longer than 1200 characters.
    Boundaries prefer whitespace; no amount or negation is deliberately removed.
    Character limits are approximate, not tokenizer claims.
    """
    clean=normalize_message(text)
    if len(clean)<=max_len:
        return [clean]
    parts=[clean] if len(clean)<=1200 else []
    start=0
    while start<len(clean):
        end=min(len(clean),start+max_len)
        if end<len(clean):
            space=clean.rfind(" ",start+max_len//2,end)
            if space>start: end=space
        piece=clean[start:end].strip()
        if piece and piece not in parts: parts.append(piece)
        if end==len(clean): break
        next_start=max(start+1,end-overlap)
        space=clean.find(" ",next_start,min(end,next_start+50))
        start=space+1 if space!=-1 else next_start
    return parts

def combine(results):
    levels=[r["level"] for r in results]
    positives=[r for r in results if r["level"] in ("HIGH CONCERN","ELEVATED")]
    negatives=[r for r in results if r["level"]=="LOWER CONCERN"]
    if positives and negatives:
        level="UNCERTAIN"
    elif positives:
        level="HIGH CONCERN" if (len(results)==1 and positives[0]["level"]=="HIGH CONCERN") or (len(positives)>=2 and "HIGH CONCERN" in levels) else "ELEVATED"
    elif len(negatives)==len(results):
        level="LOWER CONCERN"
    else:
        level="UNCERTAIN"
    selected=max(positives or results,key=lambda r:abs(r["margin"]))
    aggregated=dict(selected)
    aggregated["level"]=level
    aggregated["window_count"]=len(results)
    aggregated["window_levels"]=levels
    return aggregated

def screen(text,key,vectors,use_batch=False,baseline=None):
    clean=normalize_message(text)
    if len(clean)<12 or len(clean)>4000:
        return {"level":"UNCERTAIN","reason":"Use a full sample message of 12–4000 characters."}
    windows=contextual_windows(clean)
    embeddings=embed_many(windows,key,use_batch)
    result=combine([compare_prototypes(v,vectors) for v in embeddings])
    if baseline is not None:
        if len(clean)<=1200:
            from engine import classify
            result["baseline"]=classify(embeddings[0],baseline[0],baseline[1])
        else:
            result["baseline_note"]="Baseline omitted for inputs longer than 1200 characters."
    return result
