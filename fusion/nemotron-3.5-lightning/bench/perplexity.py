"""Perplexity on 48 fixed windows of 1,024 tokens: prose, technical docs, code. python bench/perplexity.py
python bench/perplexity.py --compare A.json B.json      paired, window by window
The windows are stored as tokens of the Nemotron tokenizer, so every engine reads the same input. For Nemotron 3.5 Lightning only."""
import json
import math
import os
import sys

from client import DATA, post, save

ppl = lambda v: math.exp(sum(v) / len(v))
if sys.argv[1:2] == ["--compare"]:
    a, b = (json.load(open(p))["nll"] for p in sys.argv[2:4])
    for k in [*a, "all"]:
        x, y = (d[k] if k != "all" else sum(d.values(), []) for d in (a, b))
        d = [q - p for p, q in zip(x, y)]
        mean = sum(d) / len(d)
        err = 2 * math.sqrt(sum((v - mean) ** 2 for v in d) / (len(d) - 1) / len(d))
        print(f"{k}: {ppl(x):.3f} -> {ppl(y):.3f}, change {100 * (math.exp(mean) - 1):+.2f}% (+/- {100 * err:.2f}%), lower in {sum(v < 0 for v in d)} of {len(d)} windows")
    sys.exit()
with open(os.path.join(DATA, "perplexity_windows.json")) as f:
    windows = json.load(f)["windows"]
res = {}
for kind, ws in windows.items():
    res[kind] = []
    for ids in ws:  # one at a time: a row of the whole vocabulary per token takes memory
        d = json.load(post("/v1/completions", {"prompt": ids, "max_tokens": 1, "temperature": 0, "prompt_logprobs": 0}))
        lp = d["choices"][0]["prompt_logprobs"]
        v = [lp[i][str(ids[i])]["logprob"] for i in range(1, len(ids))]
        res[kind].append(-sum(v) / len(v))
    print(f"{kind}: {ppl(res[kind]):.3f}", flush=True)
print(f"all: {ppl(sum(res.values(), [])):.3f}")
save("perplexity", {"nll": res})
