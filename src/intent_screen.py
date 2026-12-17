"""V8: three-way semantic evidence using only Param 2; experimental thresholds."""
import hashlib
import json
import numpy as np
from engine import ROOT, ENDPOINT, MODEL, DetectorError, unit, normalize_message, INDICATORS
from prototype_screen import PAIRS as OLD_PAIRS, RECORDS as OLD_RECORDS, embed_many, contextual_windows, combine, probe_batch

PAIRS = [p for p in OLD_PAIRS if p[1] != "ambiguous"]
PAIRED = [r for r in OLD_RECORDS if r["pair"] != "ambiguous"]
ORDINARY = [
    ("public_notice", "The community centre will remain closed on the public holiday and reopen next week."),
    ("workplace", "The team meeting has been rescheduled to Thursday morning in the conference room."),
    ("education", "Students should bring their notebooks to tomorrow's lesson."),
    ("personal", "I will be home later this evening. Let us meet for dinner."),
    ("appointment", "Your health check appointment is confirmed for Friday at ten in the morning."),
    ("routine_transaction", "The agreed purchase has been delivered. Here is the receipt for your records."),
]
AMBIGUOUS = [
    ("payment_question", "Have you seen my request about the money? Can you let me know about the payment?"),
    ("payment_timing", "Can you transfer the amount this afternoon? Please tell me when you can pay."),
    ("unclear_instruction", "Please complete the requested action and let me know when it is done."),
    ("unverified_identity", "Hello, this is someone you know. Please call me back when you can."),
    ("unclear_account", "There is a change concerning your account. Please contact me for details."),
]
RECORDS = PAIRED + [{"id": f"{side}:{name}", "side": side, "topic": side, "text": text}
                    for side, rows in (("ordinary",ORDINARY),("ambiguous",AMBIGUOUS)) for name,text in rows]

def fingerprint(records):
    return hashlib.sha256(json.dumps([ENDPOINT,MODEL,records],ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def read_cache(path, records):
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
        if data.get("fingerprint")==fingerprint(records) and isinstance(data.get("vectors"),dict):
            return {r["id"]:unit(data["vectors"][r["id"]]) for r in records if r["id"] in data["vectors"]}
    except (OSError,ValueError,TypeError,AttributeError,DetectorError):
        pass
    return {}

def intent_index(key,progress=print,use_batch=False,cache_path=None):
    path=cache_path or ROOT/".cache"/"intent_v8.json"
    vectors=read_cache(path,RECORDS)
    # Exact V7 fingerprint, and only unchanged records; no user texts cached.
    old=read_cache(path.parent/"contrastive_prototypes.json",OLD_RECORDS)
    for r in PAIRED:
        if r["id"] in old:
            vectors.setdefault(r["id"],old[r["id"]])
    path.parent.mkdir(parents=True,exist_ok=True)
    missing=[r for r in RECORDS if r["id"] not in vectors]
    step=8 if use_batch else 1
    for i in range(0,len(missing),step):
        chunk=missing[i:i+step]
        progress(f"Indexing semantic anchors {len(vectors)+1}–{len(vectors)+len(chunk)}/{len(RECORDS)}")
        new=embed_many([r["text"] for r in chunk],key,use_batch)
        vectors.update({r["id"]:v for r,v in zip(chunk,new,strict=True)})
        tmp=path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"fingerprint":fingerprint(RECORDS),"vectors":vectors}),encoding="utf-8")
        tmp.replace(path)
    return prepare_matrix([vectors[r["id"]] for r in RECORDS])

def prepare_matrix(vectors):
    try:
        m=np.asarray(vectors,dtype=float)
        if m.ndim!=2 or m.shape[0]!=len(RECORDS) or not np.isfinite(m).all():
            raise ValueError()
        norms=np.linalg.norm(m,axis=1)
        if not np.isfinite(norms).all() or (norms<=0).any(): raise ValueError()
        return m/norms[:,None]
    except (ValueError,TypeError):
        raise DetectorError("Invalid intent index; rebuild cache.") from None

def compare_intent(vector,matrix):
    q=np.asarray(unit(vector))
    if matrix.shape[1]!=len(q):
        raise DetectorError("Embedding dimension mismatch; rebuild the cache.")
    return classify_scores(matrix @ q)

def classify_scores(scores):
    """Paired direction, distinct-topic agreement, ordinary and ambiguity references.
    Scores are cosine similarities, not likelihoods; thresholds are hypotheses.
    """
    values=[float(s) for s in scores]
    if len(values)!=len(RECORDS) or not all(np.isfinite(values)):
        raise DetectorError("Invalid semantic scores.")
    paired=[]
    for i,(topic,name,_,_) in enumerate(PAIRS):
        r,p=values[2*i:2*i+2]
        paired.append(dict(topic=topic,pair=name,risk=r,protective=p,margin=r-p,relevance=max(r,p)))
    paired.sort(key=lambda a:a["relevance"],reverse=True)
    best=paired[0]
    ordinary=max(values[2*len(PAIRS):2*len(PAIRS)+len(ORDINARY)])
    ambiguity=max(values[-len(AMBIGUOUS):])
    peak=max(best["relevance"],ordinary,ambiguity)
    # Strong opposing same-topic pair is evidence, not simply vocabulary overlap.
    support={}
    oppose={}
    for a in paired:
        if a["risk"]>=max(.68,peak-.10) and a["margin"]>=.07:
            if a["topic"] not in support or a["margin"]>support[a["topic"]]["margin"]:
                support[a["topic"]]=a
        if a["protective"]>=max(.60,peak-.075) and a["margin"]<=-.06:
            if a["topic"] not in oppose or -a["margin"]>-oppose[a["topic"]]["margin"]:
                oppose[a["topic"]]=a
    stronger=max(support.values(),key=lambda a:a["margin"],default=None)
    safe=max(oppose.values(),key=lambda a:a["protective"],default=None)
    r=max(a["risk"] for a in paired)
    p=max(a["protective"] for a in paired)
    safe_score=max(ordinary,safe["protective"] if safe else -1)
    strong_risk=bool(stronger and stronger["risk"]>=.74 and stronger["margin"]>=.14)
    multi_risk=len(support)>=2
    # Neutral matches cannot prove safety; leave competing evidence uncertain.
    conflict=bool(stronger and safe and safe["protective"]>=stronger["risk"]-.035)
    ambiguous_close=ambiguity>=.62 and ambiguity>=max(safe_score,r)-.045
    if conflict:
        level,reason="UNCERTAIN","Strong risk and protective evidence conflict."
    elif (strong_risk or multi_risk) and stronger["risk"]>=ambiguity-.025 and stronger["risk"]>=ordinary-.035:
        level,reason=("HIGH CONCERN" if strong_risk else "ELEVATED"),"Strong paired risk evidence or agreement across distinct indicators."
    elif ambiguous_close:
        level,reason="UNCERTAIN","Related requests lack clear context."
    elif stronger and not safe and stronger["risk"]>=max(ordinary,ambiguity)+.035:
        level,reason="ELEVATED","A relevant paired risk indicator is present."
    elif not support and ((safe and safe_score>=ambiguity+.045) or
                            (ordinary>=.62 and ordinary>=max(r,ambiguity)+.05)):
        level,reason="LOWER CONCERN","Positive ordinary or protective evidence; sender not verified."
    else:
        level,reason="UNCERTAIN","Insufficient or competing semantic evidence."
    indicators=[{"id":a["topic"],"description":INDICATORS[a["topic"]],"similarity":round(a["risk"],4),
                 "paired_margin":round(a["margin"],4)} for a in support.values()] if level!="LOWER CONCERN" else []
    return {"level":level,"evidence_reason":reason,"risk_similarity":round(r,4),"protective_similarity":round(p,4),
            "ordinary_similarity":round(ordinary,4),"ambiguity_similarity":round(ambiguity,4),
            "margin":round(best["margin"],4),"closest_pair":best["pair"],"candidate_indicators":indicators,
            "distinct_risk_indicators":len(support),
            "nearby_pairs":[{k:round(v,4) if isinstance(v,float) else v for k,v in a.items()} for a in paired[:4]]}

def screen(text,key,vectors,use_batch=False,baseline=None):
    clean=normalize_message(text)
    if len(clean)<12 or len(clean)>4000:
        return {"level":"UNCERTAIN","reason":"Use a full sample message of 12–4000 characters."}
    windows=contextual_windows(clean)
    embeddings=embed_many(windows,key,use_batch)
    result=combine([compare_intent(v,vectors) for v in embeddings])
    if len(windows)>1:
        result["evidence_reason"]="Context windows combined conservatively; conflicting results remain uncertain."
    if baseline is not None and len(clean)<=1200:
        from engine import classify
        result["baseline"]=classify(embeddings[0],baseline[0],baseline[1])
    return result
