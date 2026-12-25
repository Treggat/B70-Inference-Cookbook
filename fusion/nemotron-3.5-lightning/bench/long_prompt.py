"""A fresh long prompt with planted codes. python bench/long_prompt.py [lines ...]      default 4770 and 14550 lines, about 123k and 381k tokens
Prints how long the first word took and how many codes came back. SEED=1 (2, ...) makes another text of the same length, so a second run is
fresh again. The first long prompt after a server starts can be slower: run it twice, the second time with another SEED."""
import os
import random
import sys

from client import save, stream, user

res = []
for lines in [int(x) for x in sys.argv[1:]] or [4770, 14550]:
    r = random.Random(lines + int(os.environ.get("SEED", "0")))
    text = [f"Record {i}: shelf {r.randint(1, 99)} holds {r.randint(100, 999)} units of part {r.randint(10000, 99999)}." for i in range(lines)]
    codes = {}
    for vault, share in zip((11, 22, 33, 44, 55), (.05, .27, .5, .73, .95)):
        codes[vault] = r.randint(100000, 999999)
        text.insert(int(lines * share), f"The access code for vault {vault} is {codes[vault]}.")
    a = stream(user("\n".join(text) + "\n\nList the access codes for vaults 11, 22, 33, 44 and 55."), temperature=0, max_tokens=1500)
    found, wait = sum(str(c) in a["text"] for c in codes.values()), a["first"] - a["start"]
    res.append({"tokens": a["prompt"], "cached": a["cached"], "seconds_to_first_word": round(wait, 1), "codes_found": found, "codes": 5})
    print(f"{a['prompt']} tokens: first word after {wait:.1f} s ({a['prompt'] / wait:.0f} t/s read), {found} of 5 codes", flush=True)
save("long_prompt", {"runs": res})
