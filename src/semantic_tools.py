"""Fixed concept anchors and a localized plain-language retrieval catalog.
Only Param 2 is used for embeddings. No generated translations or verdicts.
"""
from engine import ROOT, load_index, unit, DetectorError, INDICATORS, load_references
from plain_language import PLAIN, simplify

RISK_ANCHORS = [
    ("urgency","risk","The sender pressures the recipient to act immediately without time to verify."),
    ("threat","risk","The sender threatens account suspension, arrest, punishment or loss unless the recipient complies."),
    ("impersonation","risk","An unverified sender claims to be a trusted authority and asks the recipient to comply."),
    ("credential_request","risk","The sender asks the recipient to disclose a private password, one-time verification code or PIN."),
    ("payment_request","risk","The sender pressures the recipient to send money or pay an unexpected charge without verification."),
    ("reward","risk","An unexpected reward is offered on condition that an advance fee is paid."),
    ("secrecy","risk","The sender pressures the recipient to keep a request secret and avoid consulting trusted people."),
    ("safety_advice","protective","A message warns the recipient not to share passwords or confidential codes and recommends checking official sources."),
    ("routine_payment","protective","A routine legitimate bill, agreed invoice or ordinary payment reminder with no threat or secrecy."),
    ("routine_deadline","protective","A normal school, work or appointment deadline with no request for confidential information."),
    ("routine_account","protective","Ordinary information about accessing an account or verifying identity yourself, without disclosing a secret to another person."),
]
RISK_RECORDS=[{"id":k,"text":text,"side":side} for k,side,text in RISK_ANCHORS]

TOPIC_ANCHORS=[
    ("OTP","One time password, temporary verification code, code sent to a phone for login"),
    ("PIN","Personal identification number, secret numeric code for account or card access"),
    ("KYC","Know your customer, checking identity, identity verification for financial services"),
    ("CVV","Card verification value, card security number used to verify a card"),
    ("URL","Web address, website link, internet address"),
    ("phishing","Deceptive message or website pretending to be trusted in order to obtain information"),
    ("protect_credentials","Safety advice: do not disclose private passwords or authentication codes to others"),
    ("verify_payment","Safety advice: independently confirm payment or bill details using an official or trusted channel"),
]
TOPIC_RECORDS=[{"id":k,"text":text} for k,text in TOPIC_ANCHORS]

def risk_index(key,progress=print):
    return load_index(RISK_RECORDS,key,progress,ROOT/".cache"/"risk_concepts.json")

def topic_index(key,progress=print):
    return load_index(TOPIC_RECORDS,key,progress,ROOT/".cache"/"explanation_topics.json")

def score(vector,records,vectors):
    query=unit(vector)
    if len(records)!=len(vectors) or any(len(q)!=len(query) for q in vectors):
        raise DetectorError("Concept and query dimensions differ; rebuild the cache.")
    return sorted([(r,sum(a*b for a,b in zip(query,unit(v)))) for r,v in zip(records,vectors)],key=lambda p:p[1],reverse=True)

def risk_assessment(vector,vectors):
    ranked=score(vector,RISK_RECORDS,vectors)
    risk=[(r,s) for r,s in ranked if r["side"]=="risk"]
    protective=[(r,s) for r,s in ranked if r["side"]=="protective"]
    r,p=risk[0][1],protective[0][1]
    margin=r-p
    indicators=[{"id":item["id"],"description":INDICATORS[item["id"]],"similarity":round(value,4)}
                for item,value in risk if value>=.66 and value>=r-.08]
    # Conservative uncalibrated heuristics, not risk probabilities.
    if max(r,p)<.68:
        level="UNCERTAIN"
    elif p>=.68 and margin<=-.08:
        level="LOWER CONCERN"
    elif r>=.75 and margin>=.12 and (len(indicators)>=2 or margin>=.16):
        level="HIGH CONCERN"
    elif r>=.68 and margin>=.06:
        level="ELEVATED"
    else:
        level="UNCERTAIN"
    if level=="LOWER CONCERN":
        indicators=[]
    return {"level":level,"risk_similarity":round(r,4),"protective_similarity":round(p,4),
            "margin":round(margin,4),"candidate_indicators":indicators,
            "closest_risk":risk[0][0]["id"],"closest_protective":protective[0][0]["id"]}

def catalog():
    """Use existing static local glossary entries and public-safety draft messages.
    English anchors are topic keys, not text sent to a translator.
    """
    refs=load_references()
    result={}
    for lang,terms in PLAIN.items():
        local={k:terms[k] for k,_ in TOPIC_ANCHORS[:6]}
        rows=[r for r in refs if r["language"]==lang and r["label"]=="legitimate"]
        protected=next((r for r in rows if r.get("parallel_concept")=="protective_code_advice"),rows[0])
        verify=next((r for r in rows if r.get("parallel_concept")=="verify_billing_source"),rows[5] if len(rows)>5 else rows[-1])
        local["protect_credentials"]=protected["text"]
        local["verify_payment"]=verify["text"]
        result[lang]=local
    return result

def retrieve_explanations(text,source_language,target_language,vector=None,vectors=None):
    """Return fixed explanations in target language, not an exact translation.
    Exact glossary matches work without API access; otherwise semantic topic matching.
    """
    if source_language not in PLAIN or target_language not in PLAIN:
        raise ValueError("Choose a supported source and target language.")
    direct=simplify(text,source_language)
    matches=[{"topic":topic,"match":"exact glossary term","similarity":None} for topic in direct["terms"]]
    used={x["topic"] for x in matches}
    if vector is not None:
        if vectors is None:
            raise DetectorError("Topic index needed for semantic retrieval.")
        ranked=score(vector,TOPIC_RECORDS,vectors)
        best=ranked[0][1]
        for row,value in ranked:
            topic=row["id"]
            # Abstain on weak or distant topic matches; no assertion of equivalence.
            if value<.68 or value<best-.065 or topic in used:
                continue
            if len(matches)>=3:
                break
            matches.append({"topic":topic,"match":"related semantic topic","similarity":round(value,4)})
            used.add(topic)
    local=catalog()[target_language]
    for match in matches:
        match["explanation"]=local[match["topic"]]
    return {"source_language":source_language,"target_language":target_language,
            "annotated_original":direct["text"] if source_language==target_language else None,
            "matches":matches,"semantic_used":vector is not None}
