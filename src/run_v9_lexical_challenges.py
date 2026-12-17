"""Synthetic tests for candidate retrieval and rewrite behavior, not translation accuracy."""
import argparse,json,re
from engine import ROOT,get_key,DetectorError
from lexical_engine import simplify_message
from prototype_screen import probe_batch
from plain_language import PLAIN

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--offline",action="store_true")
    p.add_argument("--batch",action="store_true")
    args=p.parse_args()
    key=None if args.offline else get_key()
    batch=bool(key and args.batch and probe_batch(key))
    rows=json.loads((ROOT/"data"/"v9_lexical_challenges.json").read_text(encoding="utf-8"))
    results=[]
    for r in rows:
        outcome=simplify_message(r["text"],r["source"],r["target"],key,batch,use_wordnet=False)
        found={x["concept"] for x in outcome["annotations"] if x.get("definition")}
        original=r["text"]; final=outcome["simplified"]
        preserved=final is None or (re.findall(r"[₹\d]+",original)==re.findall(r"[₹\d]+",final) and re.findall(r"https?://\S+",original)==re.findall(r"https?://\S+",final))
        result={**r,**outcome,"found_concepts":sorted(found),"all_expected_found":set(r["expected_concepts"])<=found,
                "exact_concepts":set(r["expected_concepts"])==found,"unexpected_concepts":sorted(found-set(r["expected_concepts"])),
                "numbers_links_preserved":preserved}
        results.append(result)
        print(r["id"],"expected",r["expected_concepts"],"found",sorted(found),"substitutions",outcome["applied_count"])
        if final is not None: print(" ",final)
    positive=[r for r in results if r["expected_concepts"]]
    negative=[r for r in results if not r["expected_concepts"]]
    # Route all 23 glossary languages in each direction with no API.
    langs=list(PLAIN)
    routes=[]
    for i,l in enumerate(langs):
        for target in (l,langs[(i+1)%len(langs)]):
            out=simplify_message("OTP and KYC",l,target,use_wordnet=False)
            routes.append((out["simplified"] is not None)==(target==l) and len(out["annotations"])==2 and all(a.get("definition") for a in out["annotations"]))
    report={"note":"Author-created synthetic labels; numbers/links checks and lexical topic retrieval are not grammatical correctness or meaning equivalence. Review all rewrites manually. WordNet and online modes tested separately with mocks/manual tests.",
            "mode":"offline" if args.offline else "live","all_expected_found":sum(r["all_expected_found"] for r in positive),
            "positive_total":len(positive),"correct_abstentions":sum(not r["found_concepts"] for r in negative),"abstention_total":len(negative),
            "rewrite_cases":sum(r["applied_count"]>0 for r in results),"numbers_links_preserved":sum(r["numbers_links_preserved"] for r in results),"total":len(results),
            "language_routes_pass":sum(routes),"language_routes_total":len(routes),"details":results}
    name="v9_lexical_offline.json" if args.offline else "v9_lexical_results.json"
    (ROOT/name).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print({k:v for k,v in report.items() if k!="details"})
    print("Saved",name)
if __name__=="__main__":
    try:main()
    except (DetectorError,ValueError,OSError) as e:
        print("Evaluation incomplete:",e)
        raise SystemExit(1)
