"""
Foundry Local NPU Bridge — vivo2 / Snapdragon X Elite
SDK: foundry-local-sdk-winml
Endpoint: http://127.0.0.1:5272/v1

Hasznalat:
  python app.py                  # keep-alive mod
  python app.py --test           # SDK init + chat teszt
  python app.py --setup-only     # csak init, kilepes utan fut a service

Modell valtas:
  $env:FOUNDRY_MODEL = 'qwen2.5-7b'       # tool calling (Hermes agent)
  $env:FOUNDRY_MODEL = 'deepseek-r1-7b'   # reasoning (nincs tool calling)
"""

import time
import sys
import os

try:
    from foundry_local_sdk import Configuration, FoundryLocalManager
except ImportError:
    print("[HIBA] foundry-local-sdk-winml nincs telepitve.")
    print("Futtasd: python -m pip install foundry-local-sdk-winml openai")
    sys.exit(1)

MODEL_ALIAS  = os.environ.get("FOUNDRY_MODEL", "deepseek-r1-7b")
FOUNDRY_PORT = int(os.environ.get("FOUNDRY_PORT", "5272"))


def init_foundry() -> FoundryLocalManager:
    print(f"[Foundry] Inicializalas... model={MODEL_ALIAS}")
    config = Configuration(app_name="vivo2_agent")
    FoundryLocalManager.initialize(config)
    manager = FoundryLocalManager.instance

    # EP-ek (QNN, WinML 2.0)
    current_ep = ""
    def ep_progress(ep_name: str, percent: float):
        nonlocal current_ep
        if ep_name != current_ep:
            if current_ep:
                print()
            current_ep = ep_name
        print(f"\r  EP: {ep_name:<35} {percent:5.1f}%", end="", flush=True)

    print("[Foundry] EP ellenorzese (QNN/WinML)...")
    manager.download_and_register_eps(progress_callback=ep_progress)
    if current_ep:
        print()

    # Modell
    model = manager.catalog.get_model(MODEL_ALIAS)
    if model is None:
        print(f"[HIBA] Modell nem talalhato: {MODEL_ALIAS}")
        print("Elerheto modellek: foundry model list")
        sys.exit(1)

    print(f"[Foundry] Modell: {MODEL_ALIAS}")
    print(f"[Foundry] Variant ID: {model.id}")
    print(f"[Foundry] Device: {getattr(model, 'device', 'auto')}")

    def dl_progress(percent: float):
        print(f"\r  Letoltes: {percent:.1f}%", end="", flush=True)

    model.download(dl_progress)
    print()
    print("[Foundry] Betoltes NPU-ra...")
    model.load()
    print(f"[Foundry] Kesz — http://127.0.0.1:{FOUNDRY_PORT}/v1")
    print(f"[Foundry] Model ID: {model.id}")
    return manager


def print_integration_info(manager):
    m = manager.catalog.get_model(MODEL_ALIAS)
    mid = m.id if m else MODEL_ALIAS
    print()
    print("=" * 55)
    print("AGENT INTEGRACIO")
    print("=" * 55)
    print(f"  base_url : http://127.0.0.1:{FOUNDRY_PORT}/v1")
    print(f"  api_key  : foundry-local")
    print(f"  model    : {mid}")
    print()
    print("Hermes custom_providers:")
    print(f"  - name: foundry-npu")
    print(f"    base_url: http://localhost:{FOUNDRY_PORT}/v1")
    print(f"    api_key: foundry-local")
    print(f"    model: {mid}")
    print()
    print("LiteLLM litellm_config.yaml:")
    print(f"  model: openai/{mid}")
    print(f"  api_base: http://localhost:{FOUNDRY_PORT}/v1")
    print()
    print("free-claude-code .env:")
    print(f"  LLAMACPP_BASE_URL=http://localhost:{FOUNDRY_PORT}/v1")
    print("=" * 55)


def quick_test(manager):
    try:
        import openai
    except ImportError:
        print("[FIGYELEM] openai nincs telepitve, teszt kihagyva.")
        return

    m = manager.catalog.get_model(MODEL_ALIAS)
    mid = m.id if m else MODEL_ALIAS

    client = openai.OpenAI(
        base_url=f"http://127.0.0.1:{FOUNDRY_PORT}/v1",
        api_key="foundry-local",
    )
    print("[Teszt] Chat completion...")
    try:
        resp = client.chat.completions.create(
            model=mid,
            messages=[{"role": "user", "content": "Mondj egy rovid magyar koszontest!"}],
            max_tokens=60,
            stream=False,
        )
        print(f"[Teszt] Valasz: {resp.choices[0].message.content}")
    except Exception as e:
        print(f"[Teszt] Hiba: {e}")
        print("[INFO] foundry service status | foundry model load " + MODEL_ALIAS)


def main():
    print()
    print("=" * 55)
    print("Foundry Local NPU Bridge — vivo2 / Snapdragon X Elite")
    print(f"Model: {MODEL_ALIAS}  Port: {FOUNDRY_PORT}")
    print("=" * 55)
    print()

    manager = init_foundry()
    print_integration_info(manager)

    if "--test" in sys.argv:
        quick_test(manager)

    if "--setup-only" in sys.argv:
        print(f"[INFO] Setup kesz. Service fut: http://127.0.0.1:{FOUNDRY_PORT}/v1")
        return

    print(f"[Foundry] Fut — Ctrl+C a leallitashoz")
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n[Foundry] Leallitas...")
        m = manager.catalog.get_model(MODEL_ALIAS)
        if m:
            m.unload()
        print("[Foundry] Modell kiszallt a memoriabol.")


if __name__ == "__main__":
    main()
