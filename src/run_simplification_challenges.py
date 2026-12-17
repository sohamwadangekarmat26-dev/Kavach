"""Evaluate semantic topic retrieval and deterministic language routing separately.
No automated claim that explanations are correct translations or easier to read.
"""
import argparse
import json
from engine import ROOT,get_key,DetectorError,normalize_message
from plain_language import PLAIN
from semantic_tools import retrieve_explanations,topic_index,catalog
from prototype_screen import embed_many,probe_batch

def exact_cases():
    languages=list(PLAIN)
    for i,source in enumerate(languages):
        for target in (source,languages[(i+1)%len(languages)]):
            yield dict(id=f"G{i+1:02}-{target}",source_language=source,target_language=target,
                       text="OTP, KYC and URL. Do not share OTP.",expected_topics=["OTP","KYC","URL"])

def evaluate(row,vector=None,vectors=None):
    out=retrieve_explanations(row["text"],row["source_language"],row["target_language"],vector,vectors)
    actual=[m["topic"] for m in out["matches"]]
    expected=row["expected_topics"]
    target=out["target_language"]
    language_ok=target==row["target_language"] and all(
        m["explanation"]==catalog()[row["target_language"]][m["topic"]] for m in out["matches"])
    same=row["source_language"]==row["target_language"]
    routing_ok=(out["annotated_original"] is not None)==same
    preserved=None
    if same:
        from plain_language import simplify
        preserved=out["annotated_original"]==simplify(row["text"],row["source_language"])["text"]
    return {**row,**out,"actual_topics":actual,"top1_match":actual[:1]==expected[:1],
            "all_expected_found":set(expected)<=set(actual),
            "exact_topic_set":set(actual)==set(expected),
            "unrelated_topics":sorted(set(actual)-set(expected)),
            "target_catalog_ok":language_ok,"routing_ok":routing_ok,"annotation_ok":preserved}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--offline",action="store_true",help="Run 46 glossary and language routing checks without API")
    parser.add_argument("--batch",action="store_true",help="Probe optional batch array support")
    args=parser.parse_args()
    glossary=[evaluate(row) for row in exact_cases()]
    print(f"Glossary: {sum(r['exact_topic_set'] and r['target_catalog_ok'] and r['routing_ok'] and r['annotation_ok'] is not False for r in glossary)}/{len(glossary)} checks passed.")
    results=[]
    if not args.offline:
        key=get_key()
        batch=args.batch and probe_batch(key)
        vectors=topic_index(key)
        cases=json.loads((ROOT/"data"/"simplification_challenges.json").read_text(encoding="utf-8"))
        queries=embed_many([normalize_message(r["text"]) for r in cases],key,batch)
        for row,vector in zip(cases,queries,strict=True):
            result=evaluate(row,vector,vectors)
            results.append(result)
            print(f'{row["id"]} {row["source_language"]} > {row["target_language"]}: expected {row["expected_topics"]}, got {result["actual_topics"]}')
            for match in result["matches"]: print(" ",match["explanation"])
    positive=[r for r in results if r["expected_topics"]]
    negative=[r for r in results if not r["expected_topics"]]
    report={"note":"Synthetic topic labels, catalog routing only. Native speaker review still required for meaning and readability. No generated paraphrase or exact translation.",
            "glossary_total":len(glossary),"glossary_pass":sum(r["exact_topic_set"] and r["target_catalog_ok"] and r["routing_ok"] and r["annotation_ok"] is not False for r in glossary),
            "semantic_evaluated":not args.offline,"semantic_positive_total":len(positive),
            "semantic_top1_correct":sum(r["top1_match"] for r in positive),
            "semantic_all_expected_found":sum(r["all_expected_found"] for r in positive),
            "semantic_exact_topic_set":sum(r["exact_topic_set"] for r in positive),
            "unrelated_topics_returned":sum(len(r["unrelated_topics"]) for r in positive),
            "no_match_total":len(negative),"correct_abstentions":sum(not r["actual_topics"] for r in negative),
            "semantic_target_routing_pass":sum(r["target_catalog_ok"] and r["routing_ok"] for r in results),
            "glossary_details":glossary,"semantic_details":results}
    filename="simplification_offline_results.json" if args.offline else "simplification_results.json"
    (ROOT/filename).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    if not args.offline:
        print(f"Top topic correct: {report['semantic_top1_correct']}/{len(positive)}; exact topic set: {report['semantic_exact_topic_set']}/{len(positive)}; correct abstentions: {report['correct_abstentions']}/{len(negative)}.")
    print("Saved",filename)

if __name__=="__main__":
    try: main()
    except (DetectorError,OSError) as e:
        print("Evaluation incomplete:",e)
        raise SystemExit(1)
