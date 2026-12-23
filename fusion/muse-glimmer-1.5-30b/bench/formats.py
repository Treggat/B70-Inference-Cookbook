"""Formats with thinking on. python bench/formats.py      48 requests, under a minute
A JSON schema, any JSON object, a named tool, a required tool, a tool of the model's own choice, a schema beside tools, a plain chat: each plain and streamed, three runs."""
import json
from concurrent.futures import ThreadPoolExecutor

from client import EFFORT, post, save, user

SCHEMA = {"type": "json_schema", "json_schema": {"name": "person", "strict": True, "schema": {
    "type": "object", "properties": {"name": {"type": "string"}, "age": {"type": "integer"}}, "required": ["name", "age"], "additionalProperties": False}}}
TOOLS = [{"type": "function", "function": {"name": "get_weather", "description": "Weather for a city", "parameters": {
    "type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
person = lambda text, calls: json.loads(text) == {"name": "Ada", "age": 36} and not calls
denver = lambda text, calls: len(calls) == 1 and calls[0][0] == "get_weather" and "denver" in json.loads(calls[0][1])["city"].lower()
WEATHER = user("What's the weather in Denver?")
CASES = {
    "JSON schema": ({"messages": user("Ada is 36 years old."), "response_format": SCHEMA}, person),
    "JSON schema, harder": ({"messages": user("Ada was born in 1990 and it is 2026; her birthday has passed. Work out her age carefully, then give name and age."),
                             "response_format": SCHEMA}, person),
    "JSON object": ({"messages": user("Ada is 36 years old. Give name and age as JSON with the keys name and age."),
                     "response_format": {"type": "json_object"}}, lambda text, calls: json.loads(text).get("age") == 36),
    "named tool": ({"messages": WEATHER, "tools": TOOLS, "tool_choice": {"type": "function", "function": {"name": "get_weather"}}}, denver),
    "required tool": ({"messages": WEATHER, "tools": TOOLS, "tool_choice": "required"}, denver),
    "own choice of tool": ({"messages": WEATHER, "tools": TOOLS}, denver),
    "schema beside tools": ({"messages": user("Ada is 36 years old. No tool is needed."), "tools": TOOLS, "response_format": SCHEMA}, person),
    "plain chat": ({"messages": user("What is 17*23? Number only.")}, lambda text, calls: "391" in text and not calls),
}


def ask(body, streamed):
    r = post("/v1/chat/completions", {"max_tokens": 4000, "temperature": 1.0, "reasoning_effort": EFFORT, "stream": streamed, **body})
    if not streamed:
        m = json.load(r)["choices"][0]["message"]
        calls = [(c["function"]["name"], c["function"]["arguments"]) for c in m.get("tool_calls") or []]
        return m.get("content") or "", calls, bool(m.get("reasoning") or m.get("reasoning_content"))
    text, thought, calls = "", False, {}
    for line in r:
        line = line.decode().strip()
        if not line.startswith("data:") or line.endswith("[DONE]"):
            continue
        for c in json.loads(line[5:]).get("choices") or []:
            d = c["delta"]
            text += d.get("content") or ""
            thought |= bool(d.get("reasoning") or d.get("reasoning_content"))
            for t in d.get("tool_calls") or []:
                name, args = calls.get(t["index"], ("", ""))
                f = t.get("function") or {}
                calls[t["index"]] = (name + (f.get("name") or ""), args + (f.get("arguments") or ""))
    return text, list(calls.values()), thought


def one(job):
    name, streamed, seed = job
    body, right = CASES[name]
    try:
        text, calls, thought = ask({**body, "seed": seed}, streamed)
        return name, bool(right(text, calls)), thought
    except (ValueError, KeyError, TypeError):  # no JSON, or not the JSON asked for
        return name, False, True


with ThreadPoolExecutor(4) as ex:
    runs = list(ex.map(one, [(n, s, i) for n in CASES for s in (False, True) for i in (1, 2, 3)]))
res = {n: {"right": sum(r[1] for r in runs if r[0] == n), "thought": sum(r[2] for r in runs if r[0] == n), "runs": 6} for n in CASES}
for n, r in res.items():
    print(f"{n}: {r['right']} of 6 right, thought first in {r['thought']}")
print(f"all: {sum(r['right'] for r in res.values())} of {len(runs)}")
save("formats", {"cases": res})
