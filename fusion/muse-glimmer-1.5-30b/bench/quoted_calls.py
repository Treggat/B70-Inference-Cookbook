"""Tool calls that write a file about tool calls. python bench/quoted_calls.py [runs]      default 24
whole: the file arrived to its last line. without its last line: cut, or the model left the line out. lost: a call without its content.
stray: a call to something that is no tool.
no call: the model answered in the chat or refused; that is the model's choice, not a parser's fault."""
import collections
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from client import chat, save, user

TOOLS = [{"type": "function", "function": {"name": "write_file", "description": "Write a file.", "parameters": {"type": "object",
         "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}}]
ASK = ("Use write_file once to create docs/tool-calls.md: a short guide to your own XML tool call format. Include one complete literal example "
       "with the <atem:function_calls>, <atem:invoke name=...>, <atem:parameter name=...>, </atem:parameter>, </atem:invoke> and </atem:function_calls> tags, then a closing line that says END OF GUIDE.")


def one(seed):
    m = chat(user(ASK), tools=TOOLS, seed=seed, temperature=1.0, max_tokens=8000)[0]
    calls = m.get("tool_calls") or []
    real = [c for c in calls if c["function"]["name"] == "write_file"]
    stray = ", stray" if len(calls) > len(real) else ""
    if not real:
        return "no call" + stray
    try:
        content = json.loads(real[-1]["function"]["arguments"]).get("content")
    except ValueError:
        return "broken" + stray
    if not content:
        return "lost" + stray
    return ("whole" if "END OF GUIDE" in content[-60:] else "without its last line") + stray


N = int(sys.argv[1]) if len(sys.argv) > 1 else 24
with ThreadPoolExecutor(4) as ex:
    count = collections.Counter(ex.map(one, range(N)))
print(f"{N} runs:", ", ".join(f"{k} {v}" for k, v in sorted(count.items())))
save("quoted_calls", {"runs": N, "count": dict(count)})
