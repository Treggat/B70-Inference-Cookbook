"""What the tests share: requests to an OpenAI-compatible server, with plain Python. URL and MODEL_NAME from the environment
(default http://localhost:8000 and nemotron); EFFORT = the thinking effort (default none:
thinking off; low, medium and high are budgets of 2,048, 4,096 and 8,192 thinking tokens); OUT = a folder for the raw numbers (no generated text is saved)."""
import json
import os
import time
import urllib.error
import urllib.request

URL = os.environ.get("URL", "http://localhost:8000").rstrip("/")
MODEL = os.environ.get("MODEL_NAME", "nemotron")
EFFORT = os.environ.get("EFFORT", "none")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def post(path, body, timeout=1800):
    req = urllib.request.Request(URL + path, json.dumps({"model": MODEL, **body}).encode(), {"Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code} from {path}: {e.read().decode(errors='replace')[:400]}")


def chat(messages, **kw):
    """One whole answer: (message, usage, seconds)."""
    t = time.time()
    d = json.load(post("/v1/chat/completions", {"messages": messages, "reasoning_effort": EFFORT, **kw}))
    return d["choices"][0]["message"], d["usage"], time.time() - t


def stream(messages, **kw):
    """One streamed answer: its text, token counts, and the times that matter."""
    body = {"messages": messages, "reasoning_effort": EFFORT, "stream": True, "stream_options": {"include_usage": True}, **kw}
    t0, first, last, text, usage, pause = time.time(), None, None, "", {}, 0.0
    for line in post("/v1/chat/completions", body):
        line = line.decode().strip()
        if not line.startswith("data:") or line.endswith("[DONE]"):
            continue
        d = json.loads(line[5:])
        usage = d.get("usage") or usage
        for c in d.get("choices") or []:
            m = c["delta"]
            if m.get("content") or m.get("reasoning") or m.get("reasoning_content"):  # thinking counts: its tokens are in completion_tokens
                now = time.time()
                pause = max(pause, now - (last or now))
                first, last, text = first or now, now, text + (m.get("content") or "")
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
    return {"text": text, "prompt": usage["prompt_tokens"], "cached": cached, "out": usage["completion_tokens"], "start": t0,
            "first": first or time.time(), "last": last or time.time(), "pause": pause}


def user(text):
    return [{"role": "user", "content": text}]


def save(name, result):
    out = os.environ.get("OUT")
    if out:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, name + ".json"), "w") as f:
            json.dump({"model": MODEL, "effort": EFFORT, "date": time.strftime("%Y-%m-%d"), **result}, f, indent=1)
