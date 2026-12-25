"""Decode speed, one chat and several at once. python bench/speed.py      about 2 minutes on Fusion
t/s = tokens written / (last token - first token), thinking off unless EFFORT says otherwise. Each kind: one greedy run and three sampled ones, after a warm-up.
At once: 2, 3 and 4 different prompts, 500 tokens each, three rounds; t/s of all together."""
import json
import os
from concurrent.futures import ThreadPoolExecutor

from client import DATA, save, stream, user

with open(os.path.join(DATA, "speed_prompts.json"), encoding="utf-8") as f:
    P = json.load(f)
GREEDY, SAMPLED = {"temperature": 0}, {"temperature": 1.0, "top_p": 0.95, "top_k": 64}
KINDS = {"prose behind a long context": ([P["prose"]], 1100), "code": ([P["code"]], 900), "whole-file edit": ([P["edit"]], 3000), "short chats": (P["chats"], 800)}
rate = lambda rs: sum(r["out"] for r in rs) / sum(r["last"] - r["first"] for r in rs)
for ps, n in KINDS.values():  # warm-up: caches and recorded steps
    stream(user(ps[0]), max_tokens=min(n, 300), **SAMPLED, seed=99)
res = {}
for kind, (ps, n) in KINDS.items():
    greedy = [stream(user(p), max_tokens=n, **GREEDY) for p in ps]
    sampled = [stream(user(p), max_tokens=n, **SAMPLED, seed=s) for s in (1, 2, 3) for p in ps]
    res[kind] = {"greedy": round(rate(greedy), 1), "sampled": round(rate(sampled), 1), "prompt_tokens": greedy[0]["prompt"],
                 "runs": [[r["out"], round(r["last"] - r["first"], 3), round(r["first"] - r["start"], 3)] for r in greedy + sampled]}
    print(f"{kind}: greedy {res[kind]['greedy']} t/s, sampled {res[kind]['sampled']} t/s", flush=True)
for k in (2, 3, 4):
    rounds = []
    with ThreadPoolExecutor(k) as ex:
        for s in (1, 2, 3):
            rs = list(ex.map(lambda p: stream(user(p), max_tokens=500, ignore_eos=True, seed=s, **SAMPLED), P["chats"][:k]))
            rounds.append([sum(r["out"] for r in rs), round(max(r["last"] for r in rs) - min(r["first"] for r in rs), 3)])
    res[f"{k} at once"] = {"total": round(sum(r[0] for r in rounds) / sum(r[1] for r in rounds), 1), "rounds": rounds}
    print(f"{k} at once: {res[f'{k} at once']['total']} t/s together", flush=True)
save("speed", res)
