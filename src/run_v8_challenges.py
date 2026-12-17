"""Run fresh synthetic development-followup challenges; no tuning on this set."""
import argparse,json
from engine import ROOT,get_key,DetectorError
from intent_screen import intent_index,probe_batch,screen
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--batch",action="store_true",help="Probe optional array input using harmless synthetic text")
    parser.add_argument("--development",action="store_true",help="Revisit the 16 already-inspected v6 challenges; not independent")
    args=parser.parse_args()
    key=get_key()
    batch=args.batch and probe_batch(key)
    print("Batch mode:",batch)
    vectors=intent_index(key,use_batch=batch)
    filename="fresh_challenges.json" if args.development else "v8_challenges.json"
    cases=json.loads((ROOT/"data"/filename).read_text(encoding="utf-8"))
    results=[]
    for row in cases:
        result=screen(row["text"],key,vectors,batch)
        collapsed="SUSPICIOUS" if result["level"] in ("HIGH CONCERN","ELEVATED") else result["level"]
        outcome={**row,**result,"collapsed":collapsed,"match":collapsed==row["expected"]}
        results.append(outcome)
        print(f'{row["id"]} expected {row["expected"]}, got {result["level"]} · margin {result.get("margin","n/a")}')
    known=[r for r in results if r["expected"]!="UNCERTAIN"]
    ambiguous=[r for r in results if r["expected"]=="UNCERTAIN"]
    report={"note":"Synthetic not real-world labels. Development set was previously inspected; fresh set is newly authored but not independent real-world evidence.",
            "dataset":filename,"known_matches":sum(r["match"] for r in known),"known_total":len(known),
            "known_uncertain":sum(r["level"]=="UNCERTAIN" for r in known),
            "wrong_definitive":sum(not r["match"] and r["level"]!="UNCERTAIN" for r in known),
            "ambiguous_uncertain":sum(r["match"] for r in ambiguous),"ambiguous_total":len(ambiguous),"details":results}
    path=ROOT/("v8_development_results.json" if args.development else "v8_results.json")
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{report['known_matches']}/{report['known_total']} known matches; {report['known_uncertain']} known uncertain; {report['wrong_definitive']} known wrong definitive; {report['ambiguous_uncertain']}/{report['ambiguous_total']} ambiguous uncertain.")
    print("Saved",path.name)
if __name__=="__main__":
    try: main()
    except (DetectorError,OSError) as e:
        print("Evaluation incomplete:",e)
        raise SystemExit(1)
