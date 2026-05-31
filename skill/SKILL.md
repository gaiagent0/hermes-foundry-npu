---
name: foundry-npu
description: "Foundry Local NPU mukodtetes — Snapdragon X Elite NPU modellek inditasa, tool calling konfiguráció, LiteLLM proxy bridge, hibaelharitas. Qwen2.5-7B NPU agent hasznalat."
version: 1.1.0
author: OWL
tags: [npu, foundry, litellm, qwen, snapdragon, tool-calling, local-llm, windows]
---

# Foundry Local NPU — Skill

## Trigger feltételek

Használd ezt a skill-t amikor:
- "indítsd el a foundry-t" / "foundry service indítás"
- "npu modell betöltése" / "qwen npu indítás"
- "tool calling npu" / "qwen agent mód"
- "foundry hiba" / "connection refused 5272"
- "litellm foundry" / "npu proxy"
- "deepseek npu" / "deepseek-r1 helyi"

## Rendszer architektúra

```
Hermes Agent
  |
  +-- custom_providers[foundry-npu]  ->  http://localhost:4001/v1  (LiteLLM)
  |                                                 |
  |                                         LiteLLM :4001
  |                                                 |
  |                                         Foundry :5272
  |                                                 |
  |                                    QNN EP (Hexagon HTP NPU)
  |                                                 |
  |                             Qwen2.5-7B-Instruct NPU (tool calling)
  |                             DeepSeek-R1-7B NPU    (reasoning)
  |
  +-- DIREKT eleres (LiteLLM nelkul):
        custom_providers[foundry-npu-direct]  ->  http://localhost:5272/v1
```

## NPU Modellek (aktuális, 2026-05-31)

| Alias | Variant ID (Foundry) | Device | Tool Calling | Meret |
|-------|---------------------|--------|--------------|-------|
| `qwen2.5-7b` | `qwen2.5-7b-instruct-qnn-npu:2` | NPU | YES | 2.8 GB |
| `deepseek-r1-7b` | `deepseek-r1-distill-qwen-7b-qnn-npu:2` | NPU | NO | 3.7 GB |
| `qwen2.5-1.5b` | `qwen2.5-1.5b-instruct-qnn-npu:2` | NPU | YES | ~1 GB |
| `phi-4-mini-reasoning` | `Phi-4-mini-reasoning-qnn-npu` | NPU | NO | 2.78 GB |
| `phi-3-mini-4k` | `Phi-3-mini-4k-instruct-generic-cpu:3` | CPU | NO | 2.5 GB |

**Alapértelmezett agent modell:** `qwen2.5-7b` — NPU, tool calling, magyar nyelv ok
**Reasoning modell:** `deepseek-r1-7b` — NPU, CoT, tool calling NINCS

## Indítás

### 1. Foundry Service (kotelezo)

```powershell
cd C:\AI\apps\Foundry
$env:FOUNDRY_MODEL = 'deepseek-r1-7b'   # vagy 'qwen2.5-7b'
.\start-foundry.ps1
```

Sikeres indulas: `[Foundry] Kész — endpoint: http://127.0.0.1:5272/v1`

Modell betoltes utan (kulon lepesben, ha service mar fut):
```powershell
foundry model load deepseek-r1-7b
# Var: "Model deepseek-r1-7b loaded successfully"
```

### 2. LiteLLM Proxy (ha Hermesen at kell routing)

```powershell
cd C:\AI\apps\litellm-win
.\start.ps1
```

### 3. API teszt

```powershell
python C:\AI\apps\Foundry\test_api.py
```

## Hermes custom_providers konfig

### Via LiteLLM (ajanlott agent hasznalatra — tool calling routing)
```yaml
custom_providers:
- api_key: sk-win-vivo2
  api_mode: chat_completions
  base_url: http://localhost:4001/v1
  model: foundry-npu
  name: foundry-npu
```

### Közvetlen Foundry API (LiteLLM nelkul)
```yaml
custom_providers:
- api_key: foundry-local
  api_mode: chat_completions
  base_url: http://localhost:5272/v1
  model: deepseek-r1-distill-qwen-7b-qnn-npu:2
  name: foundry-npu
```

## Tool Calling

| Mode | Qwen2.5-7B | DeepSeek-R1-7B |
|------|------------|----------------|
| `required` | YES | NO |
| `auto` | korlatozott | NO |
| `none` | YES | YES |

A Foundry nativan konvertalja a Qwen `<tool_call>` XML-t OpenAI `tool_calls` JSON-ra.

## Teljesitmeny (vivo2, mert WiFi-n)

| Modell | Valaszido | Tok/s (becslés) | Context |
|--------|-----------|-----------------|---------|
| Qwen2.5-7B NPU | 3-5s | ~15-25 | 28672 |
| DeepSeek-R1-7B NPU | 2-4s | ~20-30 | 32768 |

## Ismert problemak

- `DSP_INFO UNSUPPORTED_KEY: 49/50` — normalis QNN warning, ignoralando
- `Failed to process model #0 on page 1` — Foundry 0.8.119 catalog 500 bug, nem befolyasolja a mukodest
- Modell load utan ~5s amig a REST API elerheto (service belso restart)
- `usage.completion_tokens` nemad vissza 0.8.119-ben — nem szamolhato tok/s automatikusan

## Hibaelharitas

### Connection refused :5272
```powershell
foundry service status
# Ha piros: foundry service start
cd C:\AI\apps\Foundry && .\start-foundry.ps1
```

### Connection refused :4001
```powershell
cd C:\AI\apps\litellm-win && .\start.ps1
```

### Modell nem valaszol (WinError 10054)
```powershell
# Adj 5-10s-t a load utan, majd ujra probald
foundry model load qwen2.5-7b
Start-Sleep 8
python C:\AI\apps\Foundry\test_api.py
```

### Modell valtas
```powershell
foundry model unload deepseek-r1-7b
foundry model load qwen2.5-7b
```
