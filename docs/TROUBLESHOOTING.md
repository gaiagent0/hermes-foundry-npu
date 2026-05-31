# Hibaelhárítás — Hermes Foundry NPU integráció

## Gyors diagnosztika

```powershell
# 1. Foundry service státusz
foundry service status
# Elvárt: "Model management service is running on http://127.0.0.1:5272"
# + "Valid EPs: CPUExecutionProvider, QNNExecutionProvider"

# 2. Betöltött modellek
foundry model list
# HIBA: cache list 500 error (0.8.119 bug) — nem blokkoló

# 3. LiteLLM proxy
curl http://localhost:4001/health
# Elvárt: {"status": "healthy"}

# 4. Foundry REST API
curl http://localhost:5272/v1/models
# Elvárt: JSON lista betöltött modellekkel

# 5. Python API teszt
python C:\AI\apps\hermes-foundry-npu\foundry\test_api.py
```

---

## Hibák és megoldások

### "Connection refused: localhost:5272"

Foundry service nem fut.

```powershell
foundry service status   # piros?
cd C:\AI\apps\Foundry
.\start-foundry.ps1
```

### "Connection refused: localhost:4001"

LiteLLM proxy nem fut.

```powershell
cd C:\AI\apps\litellm-win
.\start.ps1
```

### "WinError 10054 — remote host forcefully closed"

Modell nincs betöltve (load előtt vagy load után közvetlenül).

```powershell
foundry model load qwen2.5-7b
# Var: "Model qwen2.5-7b loaded successfully"
Start-Sleep -Seconds 8   # warmup!
python C:\AI\apps\hermes-foundry-npu\foundry\test_api.py
```

### "WinError 10061 — connection refused" (load után)

Service belső restart zajlik a modell betöltésekor. ~5-10s-t kell várni.

```powershell
Start-Sleep -Seconds 10
curl http://localhost:5272/v1/models
```

### "Failed to process model #0 on page 1" (4x)

**Nem hiba.** Foundry 0.8.119 catalog API bug — a modell betöltés és az inferencia ettől függetlenül működik. Ignorálható.

### "DSP_INFO UNSUPPORTED_KEY: 49" / "50"

**Nem hiba.** Qualcomm QNN SDK diagnosztikai üzenet — az NPU inferencia fut. Ignorálható.

### "foundry cache list → 500 Internal Server Error"

Foundry 0.8.119 bug. A modellek ténylegesen le vannak töltve.

```powershell
# Fájlrendszer alapú ellenőrzés:
python C:\AI\apps\Foundry\check_download.py
```

### Foundry service crash modell betöltés közben

Memória ellenőrzés:

```python
import subprocess, json
r = subprocess.run(['powershell', '-Command',
    'Get-CimInstance Win32_OperatingSystem | ConvertTo-Json'],
    capture_output=True, text=True)
d = json.loads(r.stdout)
free = d['FreePhysicalMemory'] / 1048576
print(f"Szabad RAM: {free:.1f} GB")
```

Ha < 8 GB szabad: zárd be az Open WebUI-t, Bifrost-ot, más nagy alkalmazást.

### "foundry service set --port" nem veszi figyelembe

Winget verzió korlátja. Fix:

```powershell
foundry service stop
foundry service set --port 5272
foundry service start
foundry service status   # ellenőrzés
```

### Tool calling nem működik (Hermes npu-agent-ben)

1. DeepSeek-R1-7B-et használod? → Válts Qwen2.5-7B-re:
   ```powershell
   foundry model unload deepseek-r1-7b
   foundry model load qwen2.5-7b
   ```

2. `tool_choice: auto` és Qwen nem hív tool-t? → Hermes config:
   ```yaml
   agent:
     tool_use_enforcement: required   # auto helyett
   ```

3. LiteLLM proxy nélkül próbálod? → `supports_function_calling: true` hiányzik.
   Használj LiteLLM proxy-t (:4001) az npu-agent profilban.

### Hermes npu-agent: "Provider not found: foundry-npu"

LiteLLM proxy nem fut, vagy a custom_providers konfig hibás.

```powershell
# 1. LiteLLM indítás
cd C:\AI\apps\litellm-win
.\start.ps1

# 2. Config ellenőrzés
# profiles/npu-agent/config.yaml:
#   custom_providers[0].base_url: http://localhost:4001/v1
#   model.default: foundry-npu
```

### ChromaDB indexer timeout (daily-system-reindex cron)

A `run_incremental_index.py` wrapper 120s-nál timeout-ol.

Közvetlen hívás a Hermes venv-ből:

```powershell
$py = 'C:\Users\istva\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe'
& $py C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py --incremental --batch-size 10
```

Vagy: Hermes cron timeout növelése a `jobs.json`-ban.

### vault_health_check.py script not found (daily-vault-health cron)

```json
// jobs.json javítás — ellenőrizd a script elérési utat:
"script": "vault_health_check.py --dir C:\\Users\\istva\\Documents\\gaiagent\\gaiagent"
// VS a tényleges hely:
// C:\Users\istva\AppData\Local\hermes\scripts\vault_health_check.py
```

---

## Startup sorrend (teljes stack)

```powershell
# 1. Foundry (NPU, modell betöltés ~30-60s)
cd C:\AI\apps\Foundry
$env:FOUNDRY_MODEL = 'qwen2.5-7b'
.\start-foundry.ps1 --setup-only

# 2. LiteLLM proxy
cd C:\AI\apps\litellm-win
.\start.ps1   # háttérben marad

# 3. Bifrost (opcionális, ha fcc vagy más kell)
cd C:\AI\apps\bifrost
.\start-bifrost.ps1

# 4. Hermes
hermes

# 5. Ellenőrzés
python C:\AI\apps\hermes-foundry-npu\foundry\test_api.py
```
