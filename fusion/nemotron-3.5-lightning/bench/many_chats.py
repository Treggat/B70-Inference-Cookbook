"""Six long chats at once (this recipe has 16 slots, so each keeps one). python bench/many_chats.py [chats] [lines]      default 6 chats of 5430 lines, about 128k tokens each
All at once, then a second message in each. A chat that lost its place would be read again: its second first word would take as long as the first. SEED=1 (2, ...) makes other text, so a second run is fresh again."""
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor

from client import save, stream, user

N, LINES = (int(x) for x in (sys.argv[1:] + ["6", "5430"][len(sys.argv) - 1:]))
chats, codes = [], []
for i in range(N):
    r = random.Random(100 + i + 1000 * int(os.environ.get("SEED", "0")))
    text = [f"Chat {i} log {j}: unit {r.randrange(999)} reported status {r.choice(['green', 'amber', 'calm', 'steady'])} at gate {r.randrange(99)}." for j in range(LINES)]
    codes.append(str(r.randrange(10**6, 10**7)))
    text[LINES // 3] = f"NOTE: the vault code is {codes[i]}."
    chats.append(user("\n".join(text) + "\n\nFirst give the vault code. Then tell a long story about a lighthouse keeper."))
with ThreadPoolExecutor(N) as ex:
    one = list(ex.map(lambda c: stream(c, temperature=0, max_tokens=1200), chats))
    two = list(ex.map(lambda c, a: stream(c + [{"role": "assistant", "content": a["text"]}] + user("Repeat the vault code only."), temperature=0, max_tokens=600), chats, one))
res = [{"tokens": a["prompt"], "code": codes[i] in a["text"], "first_word": round(a["first"] - a["start"], 1), "again_code": codes[i] in b["text"],
        "again_first_word": round(b["first"] - b["start"], 1), "again_cached": b["cached"]} for i, (a, b) in enumerate(zip(one, two))]
for i, x in enumerate(res):
    print(f"chat {i}: {x['tokens']} tokens, code {x['code']}, first word {x['first_word']} s; second message: code {x['again_code']}, first word {x['again_first_word']} s, {x['again_cached']} tokens cached")
took = max(a["last"] for a in one) - min(a["start"] for a in one)
print(f"codes {sum(x['code'] for x in res)} and {sum(x['again_code'] for x in res)} of {N}; all first answers after {took:.0f} s")
save("many_chats", {"chats": res, "seconds_all": round(took, 1)})
