"""Run held-out synthetic challenges; no test vectors cached or labels fitted."""
import json
from pathlib import Path
from engine import ROOT,get_key,load_references,load_index,analyze,DetectorError

def main():
    key=get_key()
    refs=load_references()
    vectors=load_index(refs,key)
    challenges=json.loads((ROOT/"data"/"challenges.json").read_text(encoding="utf-8"))
    results=[]
    for t in challenges:
        result=analyze(t["text"],key,refs,vectors)
        row={**t,**result,"match":result["decision"]==t["expected"]}
        results.append(row)
        print(f'{t["id"]} {t["language"]}: expected {t["expected"]}, got {result["decision"]}')
    print(f"Matches with provisional expected labels: {sum(r['match'] for r in results)}/{len(results)}")
    known=[r for r in results if r["expected"]!="UNCERTAIN"]
    ambiguous=[r for r in results if r["expected"]=="UNCERTAIN"]
    report={"note":"Synthetic held-out challenges written with the prototype; not independent real-world fraud labels.",
            "known_label_matches":sum(r["match"] for r in known),"known_label_total":len(known),
            "ambiguous_uncertain":sum(r["match"] for r in ambiguous),"ambiguous_total":len(ambiguous),"results":results}
    (ROOT/"challenge_results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Saved challenge_results.json")
if __name__=="__main__":
    try: main()
    except DetectorError as e: print("Challenge run incomplete:",e)
