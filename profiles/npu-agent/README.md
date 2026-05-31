# NPU Agent Profile — Delegálási útmutató

## Profil: `npu-agent`

Specialist Hermes profil — Snapdragon X Elite NPU-n futó modellek használata
Foundry Local + LiteLLM proxy-n keresztül.

**Default modell:** `qwen2.5-7b-instruct-qnn-npu:2` (tool calling, 28K context)
**Reasoning modell:** `deepseek-r1-distill-qwen-7b-qnn-npu:2` (CoT, no tool calling)

## Architektúra

```
Default Hermes / Orchestrator profil
  |
  delegate_task(model="npu-agent")  OR  kanban assignee: npu-agent
  |
  v
npu-agent profil
  model.default: foundry-npu
  custom_providers[foundry-npu] -> http://localhost:4001/v1 (LiteLLM)
                                              |
                                    Foundry :5272 -> Qwen2.5-7B NPU
```

## Delegálás — orchestratortól

```python
# Orchestrator/Hermes-bol:
result = delegate_task(
    model="npu-agent",
    prompt="A te feladatod: ...",
    toolsets=["file", "terminal"],
)
```

```yaml
# Kanban task:
assignee: npu-agent
title: "Napi naplóbejegyzés"
skill: foundry-npu
```

## Mikor használd

| Eset | NPU-agent? |
|------|-----------|
| Napi rutin feladatok (napló, összefoglaló) | YES |
| Helyi/szenzitív adat (nem megy cloud-ba) | YES |
| Nagy context window kell (28K) | YES |
| Tool calling required módban | YES (Qwen2.5-7B) |
| Komplex multi-turn, magas reasoning | NO -> orchestrator/cloud |
| Ollama model kell | NO -> Ollama ki van kapcsolva |

## Profile korlátok

| Korlát | Érték |
|--------|-------|
| Max output tokens | 4096 |
| Context window | 28672 |
| Tool calling | required módban megbízható |
| Válaszidő | 3-8s |
| Reasoning effort | medium (config.yaml) |

## Hermes parancsok

```powershell
# Profil váltás
hermes profile use npu-agent

# Direkt elindítás
npu-agent

# Cron kezelés
hermes cron list
hermes cron run npu-daily-journal
hermes cron pause npu-daily-journal
```

## Referenciák

- Skill: `C:\Users\istva\AppData\Local\hermes\skills\foundry-npu\SKILL.md`
- Config: `C:\Users\istva\AppData\Local\hermes\profiles\npu-agent\config.yaml`
- Foundry app: `C:\AI\apps\Foundry\`
- LiteLLM: `C:\AI\apps\litellm-win\`
