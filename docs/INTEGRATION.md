# Integrációs minták — Hermes + Foundry NPU

## 1. Hermes npu-agent profil (ajánlott)

**Mikor:** napi rutinfeladatok, Obsidian napló, helyi/szenzitív adat, tool calling

```yaml
# profiles/npu-agent/config.yaml
model:
  provider: custom
  default: foundry-npu

custom_providers:
- api_key: sk-win-vivo2
  api_mode: chat_completions
  base_url: http://localhost:4001/v1   # LiteLLM proxy
  model: foundry-npu
  name: foundry-npu

providers:
  foundry-npu:
    request_timeout_seconds: 180
```

**Elindítás:**
```powershell
hermes profile use npu-agent
npu-agent
```

---

## 2. Default Hermes profil — közvetlen foundry-npu

**Mikor:** alkalmi NPU hívás a főprofilból, LiteLLM nélkül

```yaml
# config.yaml (főprofil)
custom_providers:
- api_key: foundry-local
  api_mode: chat_completions
  base_url: http://localhost:5272/v1   # közvetlen Foundry
  model: deepseek-r1-distill-qwen-7b-qnn-npu:2
  name: foundry-npu
```

**Használat:**
```
/model custom:foundry-npu
```

---

## 3. Orchestrator → NPU agent delegálás

**Mikor:** Hermes orchestrator profil NPU munkát delegál

```python
# Orchestrator session-ben:
result = delegate_task(
    model="npu-agent",           # npu-agent profil Qwen2.5-7B-et használ
    prompt="Írd meg a napi összefoglalót és mentsd el az Obsidian vault-ba.",
    toolsets=["file", "terminal"],
    timeout=300,
)
```

**Kanban-ban:**
```yaml
assignee: npu-agent
title: "Heti riport generálás"
skill: foundry-npu
prompt: |
  Generálj heti riportot a logs/ mappából...
```

---

## 4. LiteLLM proxy — modell routing

**Mikor:** több különböző kliensnek kell NPU elérés (Hermes, fcc, OpenWebUI)

```yaml
# litellm_config.yaml
- model_name: foundry-npu
  litellm_params:
    model: openai/qwen2.5-7b-instruct-qnn-npu:2
    api_base: http://localhost:5272/v1
    api_key: foundry-local
    timeout: 180
  model_info:
    mode: chat
    supports_function_calling: true
```

Kliensek:
```
Hermes npu-agent  → :4001  → :5272  (foundry-npu)
free-claude-code  → :4001  → :5272  (llamacpp provider)
OpenWebUI         → :4001  → :5272  (OpenAI endpoint)
```

---

## 5. free-claude-code integráció

**Mikor:** fcc coding agent NPU-n fusson (korlátozott reasoning miatt csak egyszerű feladatokhoz)

```env
# C:\Users\istva\free-claude-code\.env
LLAMACPP_BASE_URL="http://localhost:5272/v1"
```

Modell mapping a fcc `.env`-ben (ha szükséges):
```env
MODEL_HAIKU=llamacpp/deepseek-r1-distill-qwen-7b-qnn-npu:2
```

---

## 6. Bifrost gateway integráció

**Mikor:** Bifrost-on átmenő kérések NPU-ra routolása

```json
// C:\AI\apps\bifrost\config.json
"foundry-local": {
  "keys": [{
    "name": "foundry-npu",
    "value": "foundry-key",
    "weight": 1,
    "models": [
      "deepseek-r1-7b",
      "deepseek-r1-distill-qwen-7b-qnn-npu:2",
      "qwen2.5-7b",
      "qwen2.5-7b-instruct-qnn-npu:2"
    ]
  }],
  "network_config": {
    "base_url": "http://localhost:5272",
    "default_request_timeout_in_seconds": 300
  },
  "custom_provider_config": {
    "base_provider_type": "openai",
    "is_key_less": true
  }
}
```

---

## 7. Python SDK — direkt hívás (app.py)

**Mikor:** SDK-szintű modell lifecycle kontroll kell (EP download, load/unload)

```python
from foundry_local_sdk import Configuration, FoundryLocalManager
import openai

config = Configuration(app_name="vivo2_agent")
FoundryLocalManager.initialize(config)
manager = FoundryLocalManager.instance
manager.download_and_register_eps()

model = manager.catalog.get_model("qwen2.5-7b")
model.download()
model.load()

client = openai.OpenAI(
    base_url="http://127.0.0.1:5272/v1",
    api_key="foundry-local",
)
resp = client.chat.completions.create(
    model=model.id,   # "qwen2.5-7b-instruct-qnn-npu:2"
    messages=[{"role": "user", "content": "Hello!"}],
    max_tokens=100,
)
print(resp.choices[0].message.content)
```

---

## 8. Cron job NPU-n

**Mikor:** ütemezett feladat NPU-n fusson (pl. napi napló, összefoglaló)

```json
// hermes cron jobs.json entry
{
  "name": "npu-daily-journal",
  "prompt": "...",
  "skills": ["foundry-npu"],
  "model": null,           // npu-agent profil modelljét használja
  "profile": "npu-agent",  // Qwen2.5-7B NPU
  "schedule": {"kind": "cron", "expr": "0 8 * * *"},
  "deliver": "local",
  "enabled_toolsets": ["file", "terminal"]
}
```

**Feltétel:** Foundry service + LiteLLM proxy futnia kell 08:00-kor.

---

## 9. Windows Task Scheduler — automatikus startup

**Mikor:** Foundry + LiteLLM automatikusan induljanak login utan, hogy a cron job-ok (pl. npu-daily-journal 08:00) mar futo service-t taljanak.

### Task letrehozasa (PowerShell, admin)

```powershell
# 1. Foundry startup task
$foundryAction = New-ScheduledTaskAction `
    -Execute 'powershell.exe' `
    -Argument '-WindowStyle Hidden -File "C:\AI\apps\Foundry\start-foundry.ps1" --setup-only'
$trigger  = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10) `
    -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask `
    -TaskName 'FoundryNPUStartup' `
    -Action $foundryAction -Trigger $trigger `
    -Settings $settings -RunLevel Highest -Force
```

```powershell
# 2. LiteLLM proxy startup task (60s kesleltetés — Foundry betoltes utan)
$litellmAction = New-ScheduledTaskAction `
    -Execute 'powershell.exe' `
    -Argument '-WindowStyle Hidden -File "C:\AI\apps\litellm-win\start.ps1"'
$trigger2 = New-ScheduledTaskTrigger -AtLogOn
$trigger2.Delay = 'PT60S'
Register-ScheduledTask `
    -TaskName 'LiteLLMProxyStartup' `
    -Action $litellmAction -Trigger $trigger2 `
    -Settings $settings -RunLevel Highest -Force
```

### Ellenorzes es kezeles

```powershell
# Statusz
Get-ScheduledTask | Where-Object TaskName -match 'Foundry|LiteLLM' | Select TaskName, State

# Manualis inditas
Start-ScheduledTask -TaskName 'FoundryNPUStartup'
Start-ScheduledTask -TaskName 'LiteLLMProxyStartup'

# Letiltas / Torles
Disable-ScheduledTask -TaskName 'FoundryNPUStartup'
Unregister-ScheduledTask -TaskName 'FoundryNPUStartup' -Confirm:$false
```

### Megjegyzesek

- `PT60S` delay: Foundry modell betoltes ~30-60s, LiteLLM csak utana
- `-WindowStyle Hidden`: hatterben fut, nem ugrik fel ablak loginkor
- `-RunLevel Highest`: szukseges portproxy es service parancsokhoz
- Modell env var task-ban: adjuk hozza az Argument-hez: `$env:FOUNDRY_MODEL='qwen2.5-7b';`
