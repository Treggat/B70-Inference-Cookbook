"""A quick check that the server answers correctly: maths, a picture, a tool call and its result, a schema, memory of an earlier turn.
python bench/sanity.py      prints one line per check; exit code 1 if one fails. Run it after every change, before any speed test."""
import base64
import json
import struct
import sys
import zlib

from client import chat, user


def picture():
    """A 640 x 320 PNG: left half red, right half blue."""
    row = b"\0" + b"\xdc\x1e\x1e" * 320 + b"\x1e\x3c\xdc" * 320
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    png = b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", 640, 320, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(row * 320)) + part(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


TOOL = [{"type": "function", "function": {"name": "get_weather", "description": "Weather for a city", "parameters": {
    "type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
SCHEMA = {"type": "object", "properties": {"name": {"type": "string"}, "age": {"type": "integer"}}, "required": ["name", "age"], "additionalProperties": False}
bad = 0


def check(name, ok, got):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + name + ("" if ok else f": {got!r}"[:300]), flush=True)


ask = lambda m, **k: chat(m, temperature=0, max_tokens=3000, **k)[0]
a = ask(user("What is 17*23? Number only."))["content"]
check("maths", "391" in a, a)
a = ask([{"role": "user", "content": [{"type": "image_url", "image_url": {"url": picture()}},
                                      {"type": "text", "text": "Which colour is the left half, and which the right half? Two words."}]}])["content"].lower()
check("picture", "red" in a and "blue" in a and a.index("red") < a.index("blue"), a)
q = user("What's the weather in Denver?")
m = ask(q, tools=TOOL)
calls = m.get("tool_calls") or []
check("tool call", len(calls) == 1 and json.loads(calls[0]["function"]["arguments"]).get("city", "").startswith("Denver"), m)
if calls:
    a = ask(q + [{"role": "assistant", "content": m.get("content") or "", "tool_calls": calls},
                 {"role": "tool", "tool_call_id": calls[0]["id"], "content": "Snow, 19 F"}], tools=TOOL)["content"]
    check("tool result", "19" in a and "snow" in a.lower(), a)
a = ask(user("Ada is 36 years old."), response_format={"type": "json_schema", "json_schema": {"name": "person", "schema": SCHEMA, "strict": True}})["content"]
check("schema", json.loads(a or "null") == {"name": "Ada", "age": 36}, a)
a = ask(user("The code word is walnut.") + [{"role": "assistant", "content": "Noted."}] + user("What is the code word? One word."))["content"]
check("earlier turn", "walnut" in a.lower(), a)
sys.exit(1 if bad else 0)
