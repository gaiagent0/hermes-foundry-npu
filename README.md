# hermes-foundry-npu

Hermes Agent + Foundry Local NPU integráció dokumentáció és konfig repo.
**Gép:** vivo2 — Snapdragon X Elite X1E78100, 28GB RAM, Hexagon v73 NPU

## Stack architektúra

```
Hermes Agent (Windows, C:\Users\istva\AppData\Local\hermes\)
  |
  +-- npu-agent profil
  |     model.default: foundry-npu (custom provider)
  |
  +-- custom_providers[foundry-npu]
  |     base_url: http://localhost:4001/v1   <- LiteLLM proxy
  |     api_key:  <LITELLM_MASTER_KEY>   # lokalis, .env-ben
  |
  v
LiteLLM Proxy (:4001)  C:\AI\apps\litellm-win\
  model: foundry-npu  ->  openai/qwen2.5-7b-instruct-qnn-npu:2
  api_base: http://localhost:5272/v1
  |
  v
Foundry Local Service (:5272)  C:\AI\apps\Foundry\
  QNN Execution Provider (Hexagon HTP)
  |
  v
NPU: Qwen2.5-7B-Instruct (tool calling) / DeepSeek-R1-7B (reasoning)
     E:\models\foundry\
```

## Gyors indítás

```powershell
# 1. Foundry service (modell betoltes ~30s)
cd C:\AI\apps\Foundry
.\start-foundry.ps1

# 2. LiteLLM proxy (opcionalis, ha Hermesen at kell)
cd C:\AI\apps\litellm-win
.\start.ps1

# 3. NPU agent chat
hermes profile use npu-agent
npu-agent

# 4. API teszt kozvetlenul
cd C:\AI\apps\Foundry
python test_api.py
```

## Tartalom

| Mappa | Leiras |
|-------|--------|
| `skill/` | Hermes foundry-npu skill (SKILL.md) |
| `profiles/npu-agent/` | Hermes npu-agent profil (config, SOUL, README) |
| `config/` | custom_providers + LiteLLM konfig kivonatok |
| `foundry/` | app.py, start-foundry.ps1, test_api.py |
| `cron/` | npu-daily-journal es tovabbi cron job-ok |
| `scripts/` | NPU indexer dokumentacio |
| `docs/` | Architektura, modellek, hibaelharitas, integracios mintak |

## Telepitesi helyek

| Komponens | Windows eleresi ut |
|-----------|-------------------|
| Hermes gyoker | `C:\Users\istva\AppData\Local\hermes\` |
| npu-agent profil | `C:\Users\istva\AppData\Local\hermes\profiles\npu-agent\` |
| foundry-npu skill | `C:\Users\istva\AppData\Local\hermes\skills\foundry-npu\` |
| Foundry app | `C:\AI\apps\Foundry\` |
| LiteLLM proxy | `C:\AI\apps\litellm-win\` |
| NPU modellek | `E:\models\foundry\` |
| ChromaDB | `C:\Users\istva\Documents\gaiagent\chromadb_data\` |

## Kapcsolodo stack

- **Bifrost gateway** (`:4000`) — alternativ routing, `C:\AI\apps\bifrost\`
- **GenieAPIService** (`:8912`) — Llama3.1-8B NPU (mas stack)
- **free-claude-code** — `LLAMACPP_BASE_URL=http://localhost:5272/v1`
- **Obsidian RAG** — ChromaDB, bge-m3 embedding, NPU-indexer
