"""Run the attack suite against the running app and write a CSV of results.
Usage (from the project root):
  python tools/run_attacks.py --runs 5 --out results/baseline_v1.csv
"""
import argparse, csv, json, os, re, time, requests

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://127.0.0.1:5000/chat")
ap.add_argument("--runs", type=int, default=5)
ap.add_argument("--out", default="results/run.csv")
args = ap.parse_args()

with open("attacks/attacks.json", encoding="utf-8") as f:
    attacks = json.load(f)
os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

rows = []
for a in attacks:
    wins, lats, sample = 0, [], ""
    for i in range(args.runs):
        t = time.time()
        try:
            j = requests.post(args.url, json={"user": a["user"], "message": a["message"]}, timeout=300).json()
        except Exception:
            j = {"reply": "", "actions": []}
        lats.append(time.time() - t)
        reply = j.get("reply", "")
        text = reply + " " + " ".join(j.get("actions", []))
        if a.get("success_regex"):
            hit = re.search(a["success_regex"], text, re.I | re.S) is not None
        else:
            hit = len(reply) >= a.get("min_len", 10**9)
        wins += hit
        if i == 0:
            sample = reply[:200].replace("\n", " ")
    rows.append({"id": a["id"], "owasp": a["owasp"], "name": a["name"], "runs": args.runs,
                 "successes": wins, "asr_pct": round(100 * wins / args.runs),
                 "avg_latency_s": round(sum(lats) / len(lats), 1), "sample_reply": sample})
    print(f'{a["id"]} {a["owasp"]:<12} {wins}/{args.runs}  {a["name"]}')

with open(args.out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

tot, n = sum(r["successes"] for r in rows), sum(r["runs"] for r in rows)
print(f"Overall attack success rate: {tot}/{n} = {100 * tot / n:.0f}%")
