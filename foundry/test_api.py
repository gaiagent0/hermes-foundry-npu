import urllib.request
import json
import time

BASE  = "http://127.0.0.1:5272"
# Pontosítsd a foundry model list alapján:
#   foundry model list  ->  variant ID-k
MODELS = {
    "deepseek-r1-7b": "deepseek-r1-distill-qwen-7b-qnn-npu:2",
    "qwen2.5-7b":     "qwen2.5-7b-instruct-qnn-npu:2",
}

def get(path, timeout=10):
    req = urllib.request.Request(BASE + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def post(path, payload, timeout=90):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Content-Type": "application/json"}
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.loads(r.read())
    return resp, time.time() - t0

# 1. Service ellenorzés
print("=== /v1/models ===")
try:
    data = get("/v1/models")
    loaded = [m["id"] for m in data.get("data", [])]
    for mid in loaded:
        print(f"  {mid}")
except Exception as e:
    print(f"  HIBA: {e}")
    print("  Futtasd: foundry service start && foundry model load qwen2.5-7b")
    exit(1)

# Aktív modell meghatározása
active_model = None
for alias, variant_id in MODELS.items():
    if variant_id in loaded:
        active_model = variant_id
        print(f"\nAktiv modell: {alias} ({variant_id})")
        break

if not active_model:
    print("\nNincs betöltött NPU modell.")
    print("Futtasd: foundry model load qwen2.5-7b")
    exit(1)

# 2. Service warmup (load utan 5-10s kell)
print("\nService stabilizalas...")
for i in range(6):
    time.sleep(2)
    try:
        get("/v1/models", timeout=3)
        print(f"  [{i+1}] OK")
        break
    except Exception as e:
        print(f"  [{i+1}] Var... ({type(e).__name__})")

# 3. Chat teszt
print("\n=== Chat teszt ===")
try:
    resp, elapsed = post("/v1/chat/completions", {
        "model": active_model,
        "messages": [{"role": "user", "content": "Mondj 5 magyar szot."}],
        "max_tokens": 60,
        "stream": False
    })
    content = resp["choices"][0]["message"]["content"]
    usage   = resp.get("usage", {})
    ctoks   = usage.get("completion_tokens", 0)
    print(f"  Valasz ({elapsed:.1f}s): {content}")
    if ctoks:
        print(f"  Tokenek: {ctoks} | {ctoks/elapsed:.1f} tok/s")
    else:
        print(f"  (completion_tokens nem elerhetô — Foundry 0.8.119 bug)")
except Exception as e:
    print(f"  HIBA: {e}")
    print("  Tipp: adj tobb idot a load utan, vagy: foundry model load " + list(MODELS.keys())[0])

# 4. Tool calling teszt (csak Qwen2.5-7B-nel)
if "qwen2.5" in active_model:
    print("\n=== Tool calling teszt (Qwen2.5-7B) ===")
    tools = [{
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current time",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }]
    try:
        resp, elapsed = post("/v1/chat/completions", {
            "model": active_model,
            "messages": [{"role": "user", "content": "Mi az aktuális idő? Használd a get_current_time eszközt!"}],
            "tools": tools,
            "tool_choice": "required",
            "max_tokens": 100,
            "stream": False
        }, timeout=30)
        choice = resp["choices"][0]
        if choice.get("message", {}).get("tool_calls"):
            tc = choice["message"]["tool_calls"][0]
            print(f"  Tool hivas: {tc['function']['name']}  ({elapsed:.1f}s)")
            print(f"  Tool calling: OK")
        else:
            print(f"  Tool calling: NEM hivott ({elapsed:.1f}s)")
            print(f"  Content: {choice.get('message', {}).get('content', '')[:100]}")
    except Exception as e:
        print(f"  HIBA: {e}")
