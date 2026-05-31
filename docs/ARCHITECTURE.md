# Architektúra — Hermes Foundry NPU integráció

## Teljes rendszerterv (vivo2, 2026-05-31)

```
┌─────────────────────────────────────────────────────────────────┐
│                    HERMES AGENT (Windows)                        │
│         C:\Users\istva\AppData\Local\hermes\                     │
│                                                                  │
│  Profilok:                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐          │
│  │ default      │  │ npu-agent    │  │ coder/writer  │          │
│  │ owl-alpha    │  │ foundry-npu  │  │ openrouter    │          │
│  │ (openrouter) │  │ (NPU!)       │  │               │          │
│  └──────────────┘  └──────┬───────┘  └───────────────┘          │
│                           │                                      │
│  custom_providers:        │                                      │
│  foundry-npu → :4001/v1  ←┘                                     │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│                LiteLLM Proxy (:4001)                            │
│         C:\AI\apps\litellm-win\                                 │
│                                                                  │
│  model_list:                                                     │
│  foundry-npu      → openai/qwen2.5-7b-instruct-qnn-npu:2       │
│  foundry-npu-deepseek → openai/deepseek-r1-distill-...-npu:2   │
│  genie-npu        → openai/llama3.1-8b-8380-qnn2.38 (:8912)   │
│  lm-studio        → openai/local-model (:1234)                  │
│  hermes-groq      → openai/groq-fast (Bifrost :4000)           │
│                                                                  │
│  fallback: foundry-npu → lm-studio → hermes-groq               │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│              Foundry Local Service (:5272)                      │
│         C:\AI\apps\Foundry\                                     │
│                                                                  │
│  Telepítés: winget Microsoft.FoundryLocal v0.8.119.102          │
│  Cache: E:\models\foundry\                                      │
│  Port: 5272 (fix, foundry service set --port 5272)             │
│                                                                  │
│  Execution Providers:                                            │
│  ✅ QNNExecutionProvider    ← Hexagon HTP NPU                   │
│  ✅ CPUExecutionProvider    ← fallback                          │
│  ✅ WebGpuExecutionProvider ← GPU fallback                      │
│                                                                  │
│  REST API: OpenAI-kompatibilis /v1/chat/completions             │
└────────────────────┬───────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────────┐
│           Snapdragon X Elite X1E78100 NPU                       │
│           Hexagon v73 DSP / HTP                                 │
│                                                                  │
│  Betöltött modellek (E:\models\foundry\):                       │
│  ┌──────────────────────────────┬──────┬──────────┬────────┐   │
│  │ Model                        │ Size │ Tool Call│ Device │   │
│  ├──────────────────────────────┼──────┼──────────┼────────┤   │
│  │ qwen2.5-7b-instruct-qnn:2   │ 2.8G │   YES    │  NPU  │   │
│  │ deepseek-r1-7b-qnn:2        │ 3.7G │   NO     │  NPU  │   │
│  │ Phi-3-mini-4k-cpu:3         │ 2.5G │   NO     │  CPU  │   │
│  └──────────────────────────────┴──────┴──────────┴────────┘   │
└────────────────────────────────────────────────────────────────┘

Párhuzamos NPU stack (független):
┌────────────────────────────────────────────────────────────────┐
│  GenieAPIService (:8912) — llama3.1-8B QNN                     │
│  C:\AI\AI-hub\  |  QAIRT SDK 2.45.40                           │
│  LiteLLM genie-npu model → :8912                               │
└────────────────────────────────────────────────────────────────┘
```

## Adat flow — Hermes agent kérés

```
Hermes npu-agent profil
  |
  [1] Hermes → foundry-npu custom provider
      POST http://localhost:4001/v1/chat/completions
      model: foundry-npu
      api_key: sk-win-vivo2
  |
  [2] LiteLLM :4001 → model routing
      foundry-npu → openai/qwen2.5-7b-instruct-qnn-npu:2
      api_base: http://localhost:5272/v1
  |
  [3] Foundry :5272 → QNN EP
      modell betöltve NPU-ra (Hexagon HTP)
      válasz ~3-5s
  |
  [4] LiteLLM → Hermes
      OpenAI-kompatibilis JSON response
  |
  [5] Hermes → tool_calls feldolgozás
      (file, terminal, web toolsets)
```

## Alternatív elérési módok

```
# Közvetlen (LiteLLM nélkül) — főprofil custom_providers
Hermes → foundry-npu (direct) → http://localhost:5272/v1

# free-claude-code
fcc → LLAMACPP_BASE_URL=http://localhost:5272/v1

# Bifrost gateway
Bifrost :4000 → foundry-local provider → :5272

# Python SDK
from foundry_local_sdk import FoundryLocalManager
→ C:\AI\apps\Foundry\app.py
```

## Komponens státusz (2026-05-31)

| Komponens | Verzió | Státusz | Port |
|-----------|--------|---------|------|
| Foundry CLI | 0.8.119.102 | AKTÍV | — |
| Foundry Service | 0.8.119 | :5272 | 5272 |
| foundry-local-sdk | PyPI latest | TELEPÍTVE | — |
| LiteLLM | win | :4001 | 4001 |
| QNN EP | v2.45.40 | REGISZTRÁLVA | — |
| Qwen2.5-7B NPU | qnn-npu:2 | LETÖLTVE | — |
| DeepSeek-R1-7B NPU | qnn-npu:2 | LETÖLTVE | — |
| GenieAPIService | QAIRT 2.45.40 | :8912 | 8912 |

## Ismert limitációk

- Foundry v1.2.0 CLI nem elérhető winget-en (csak v0.8.119) — Python SDK v1.2.0 API-t használ
- `foundry cache list` → 500 Internal Server Error (0.8.119 bug, nem funkcionális)
- `usage.completion_tokens` = 0 REST válaszban (0.8.119 bug)
- Modell load után ~5-10s amíg REST API stabilan válaszol
- `DSP_INFO UNSUPPORTED_KEY: 49/50` — normális QNN warning, ignorálható
