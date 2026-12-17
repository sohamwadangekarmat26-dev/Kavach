"""Context-aware lexical substitution; Param 2 is the only AI model."""
import hashlib, json, re, sqlite3, unicodedata
import numpy as np
from engine import ROOT,ENDPOINT,MODEL,DetectorError,unit,normalize_message
from prototype_screen import embed_many
from dictionary_manager import Dictionary,wordnet_lookup,online_lookup

def boundary(ch):
    return bool(ch) and unicodedata.category(ch)[0] in "LMN"

def spans(text,rows,language):
    """Longest non-overlapping terms, Unicode letters and combining marks respected."""
    found=[]
    protected=[m.span() for m in re.finditer(r"https?://\S+|www\.\S+|[^\s@]+@[^\s@]+\.[^\s@]+",text,re.I)]
    for row in rows:
        for term in row["terms"].get(language,[]):
            if not term: continue
            for m in re.finditer(re.escape(term),text,re.I):
                a,b=m.span()
                if boundary(text[a-1] if a else "") or boundary(text[b] if b<len(text) else ""): continue
                if any(a<q and b>p for p,q in protected): continue
                found.append((a,b,row))
    chosen=[]
    for a,b,row in sorted(found,key=lambda x:(-(x[1]-x[0]),x[0])):
        if not any(a<q and b>p for p,q,_ in chosen):
            chosen.append((a,b,row))
    return sorted(chosen,key=lambda x:x[0])

def sim(a,b):
    a,b=np.asarray(unit(a)),np.asarray(unit(b))
    if a.shape!=b.shape: raise DetectorError("Embedding dimension mismatch.")
    return float(np.dot(a,b))

def cached_public(texts,key,batch=False,path=None,embedder=embed_many):
    """Cache public curated anchors only, never real input or reconstructed text."""
    path=path or ROOT/".cache"/"dictionary_vectors.sqlite"
    path.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("create table if not exists vectors (id text primary key, vector text)")
        ids=[hashlib.sha256(json.dumps([ENDPOINT,MODEL,t],ensure_ascii=False).encode()).hexdigest() for t in texts]
        values={}
        for i in set(ids):
            row=db.execute("select vector from vectors where id=?",(i,)).fetchone()
            if row:
                try: values[i]=unit(json.loads(row[0]))
                except (ValueError,DetectorError): pass
        missing={i:t for i,t in zip(ids,texts) if i not in values}
        if missing:
            for i,v in zip(missing,embedder(list(missing.values()),key,batch),strict=True):
                values[i]=unit(v)
                db.execute("insert or replace into vectors values (?,?)",(i,json.dumps(values[i])))
        return [values[i] for i in ids]

def case_like(orig,candidate):
    if orig.isupper(): return candidate.upper()
    if orig[:1].isupper(): return candidate[:1].upper()+candidate[1:]
    return candidate

def safe_candidate(value):
    return bool(value and len(value)<=60 and all(c.isalpha() or unicodedata.category(c).startswith("M") or c in " -'’" for c in value))

def difficult_words(text,language,occupied,common):
    """English-only automatic discovery heuristic. Never send guessed words online."""
    if language!="English": return []
    out=[]
    for m in re.finditer(r"\b[a-z]{8,30}\b",text):
        a,b=m.span()
        w=m.group()
        if w in common or any(a<q and b>p for p,q in occupied): continue
        if w not in out: out.append(w)
        if len(out)>=2: break
    return out

def simplify_message(text,source,target,key=None,batch=False,online_word="",use_wordnet=True,
                     dictionary=None,embedder=embed_many,cache_path=None,semantic_search=True,allow_external_rewrite=False):
    """External data supplies candidates; semantic comparisons determine acceptance.
    External words are suggestions by default; explicitly enabled WordNet-only base noun/adjective substitutions have stricter checks.
    Cross-language output is retrieved definitions only, not a generated translation.
    """
    d=dictionary or Dictionary()
    if len(text)>1200 or not text.strip(): raise ValueError("Enter 1–1200 characters of sample text.")
    hits=spans(text,d.rows,source)
    annotations=[]; replacements=[]; notes=[]; result=text
    calls=0
    query_cache={}
    def vectors(texts):
        nonlocal calls
        cleaned=[normalize_message(t) for t in texts]
        missing=list(dict.fromkeys(t for t in cleaned if t not in query_cache))
        if missing:
            for t,v in zip(missing,embedder(missing,key,batch),strict=True): query_cache[t]=v
            calls+=len(missing)
        return [query_cache[t] for t in cleaned]
    original_v=vectors([text])[0] if key else None
    # Try at most three local substitutions per operation, to bound network requests.
    for a,b,row in hits[:6]:
        term=text[a:b]
        definition=row["definitions"].get(target)
        item={"term":term,"concept":row["id"],"definition":definition,"source":"Kavach editable dictionary","options":[]}
        if source==target and key and len(replacements)<3:
            options=list(dict.fromkeys(case_like(term,c) for c in row["alternatives"].get(source,[]) if safe_candidate(c) and c.casefold()!=term.casefold() and d.ease(c,source)>=d.ease(term,source)-.025))[:3]
            if options:
                # Work from original context; preserve all surrounding text exactly.
                contexts=[text[:a]+c+text[b:] for c in options]
                scores=[sim(original_v,v) for v in vectors(contexts)]
                ranked=sorted(zip(options,scores),key=lambda x:x[1]+d.ease(x[0],source),reverse=True)
                item["options"]=[{"word":c,"context_similarity":round(s,4)} for c,s in ranked]
                candidate,score=ranked[0]
                # Do not assert semantic equivalence; abstain if weak or candidates conflict.
                # All original numbers, punctuation and text outside the exact term remain.
                if score>=.93:
                    replacements.append((a,b,candidate,item))
                    item["proposed"]=candidate
        annotations.append(item)
    # Unknown English words: lexical graph senses; rank by the complete context.
    external=[]
    selected=online_word.strip().lower()
    if selected and (source!="English" or selected not in re.findall(r"[a-z]+",text.lower())):
        notes.append("Online lookup word must occur in the English input.")
        selected=""
    if use_wordnet and source=="English":
        for word in difficult_words(text,source,[(a,b) for a,b,_ in hits],d.common.get("English",[])):
            senses,status=wordnet_lookup(word)
            if status not in notes: notes.append(status)
            if senses: external.append((word,senses))
    if selected:
        senses,status=online_lookup(selected)
        notes.append(status)
        if senses: external.append((selected,senses))
    for word,senses in external:
        senses=[s for s in senses if s.get("definition")]
        if not senses: continue
        if key:
            sense_vectors=vectors([word+": "+s["definition"] for s in senses])
            ranks=sorted(zip(senses,[sim(original_v,v) for v in sense_vectors]),key=lambda s:s[1],reverse=True)
        else:
            ranks=[(s,None) for s in senses]
        sense,value=ranks[0]
        # Weak or uncertain senses are not asserted as correct.
        if key and (value<.55 or (len(ranks)>1 and value-ranks[1][1]<.025)):
            notes.append(f"No clear dictionary sense for {word}.")
            continue
        if not key and len(ranks)>1:
            notes.append(f"Multiple dictionary senses for {word}; enable Param 2 to rank them.")
            continue
        item={"term":word,"concept":"external dictionary sense","source":sense["source"],"url":sense.get("url"),"license":sense.get("license"),"license_url":sense.get("license_url"),"definition":sense["definition"] if target=="English" else None,"options":[]}
        if target!="English":
            item["english_reference"]=sense["definition"]
            notes.append(f"No {target} translation from the English dictionary for {word}; English reference only.")
        if key and source==target:
            m=re.search(r"\b"+re.escape(word)+r"\b",text,re.I)
            choices=sorted({c for c in sense.get("candidates",[]) if isinstance(c,str) and safe_candidate(c) and c.casefold()!=word and d.ease(c,"English")>=d.ease(word,"English")},key=lambda c:(-d.ease(c,"English"),c))[:3]
            if m and choices:
                contexts=[text[:m.start()]+case_like(m.group(),c)+text[m.end():] for c in choices]
                ranked=sorted(zip(choices,[sim(original_v,v) for v in vectors(contexts)]),key=lambda x:x[1]+d.ease(x[0],"English"),reverse=True)
                item["options"]=[{"word":c,"context_similarity":round(s,4)} for c,s in ranked if s>=.88]
                best,score=ranked[0]
                # Experimental opt-in: only single-word lowercase WordNet nouns/adjectives.
                # Never rewrite online synonyms, URLs, digits or overlapping spans.
                if (allow_external_rewrite and sense["source"]=="Princeton WordNet"
                    and sense.get("pos") in ("n","a","s") and len(replacements)<3
                    and m.group()==word and re.fullmatch(r"[a-z]+",best)
                    and score>=.96 and d.ease(best,"English")>d.ease(word,"English")
                    and not any(m.start()<b and m.end()>a for a,b,_ in hits)
                    and not any(m.start()<u.end() and m.end()>u.start() for u in re.finditer(r"https?://\S+|www\.\S+|[^\s@]+@[^\s@]+\.[^\s@]+",text,re.I))):
                    replacements.append((m.start(),m.end(),best,item))
                    item["proposed"]=best

        annotations.append(item)
    # Semantic lookup for unfamiliar phrasings: search shared public lexical senses.
    if key and semantic_search and not hits:
        rows=[r for r in d.rows if target in r["definitions"]]
        if rows:
            v=cached_public([r["anchor"] for r in rows],key,batch,cache_path,embedder)
            ranked=sorted(zip(rows,[sim(original_v,x) for x in v]),key=lambda x:x[1],reverse=True)
            top,value=ranked[0]
            if value>=.70 and (len(ranked)==1 or value-ranked[1][1]>=.025):
                annotations.append({"term":"Related concept (not exact equivalence)","concept":top["id"],"definition":top["definitions"][target],"source":"Param 2 semantic dictionary retrieval","similarity":round(value,4),"options":[]})
            else: notes.append("No sufficiently distinct semantic dictionary match.")
    verified=None
    if replacements:
        for a,b,c,_ in sorted(replacements,reverse=True): result=result[:a]+c+result[b:]
        verified=sim(original_v,vectors([result])[0])
        if verified<.95:
            replacements=[]
            result=text
            notes.append("Combined rewrite was below the verification threshold; original retained.")
    for item in annotations:
        if "proposed" in item: item["applied"]=any(i is item for _,_,_,i in replacements)
    return {"source_language":source,"target_language":target,"original":text,
            "simplified":result if source==target else None,"annotations":annotations,
            "applied_count":len(replacements),"verification_similarity":round(verified,4) if verified is not None else None,
            "query_embedding_count":calls,"notes":list(dict.fromkeys(notes))}
