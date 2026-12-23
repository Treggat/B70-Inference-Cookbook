"""Asks the graded questions that hit the token cap once more, with a higher one. python bench/again.py graded.jsonl again.jsonl [cap]      default 32000
graded.jsonl: a finished run of grade_eval.py (../../vllm/gpt-oss-20b/bench/). Same environment as that script; MODEL_NAME as for the other tests.
A second try can only add right answers: report both scores."""
import json
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "vllm", "gpt-oss-20b", "bench"))
import grade_eval as g  # noqa: E402

first, again = sys.argv[1:3]
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 32000
rows = [json.loads(line) for line in open(first, encoding="utf-8")]
cut = {r["id"] for r in rows if r["finish"] == "length"}
every = g.items
g.items = lambda seed: [i for i in every(seed) if i["id"] in cut]
g.run(types.SimpleNamespace(out=again, model=os.environ.get("MODEL_NAME", "glimmer"), seed=13, workers=6, max_tokens=cap, timeout=3000, effort=None))
new = [json.loads(line) for line in open(again, encoding="utf-8")]
before = sum(r["correct"] for r in rows)
after = sum(r["correct"] for r in rows if r["id"] not in cut) + sum(r.get("correct", False) for r in new)
print(f"{len(cut)} were cut off; again with {cap:,} tokens: {sum(r.get('correct', False) for r in new)} right, {sum(r.get('finish') == 'length' for r in new)} cut off again")
print(f"right: {before} -> {after} of {len(rows)}")
