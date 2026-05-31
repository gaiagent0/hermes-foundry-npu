# Hermes Cron Jobs — Foundry NPU érintett job-ok

## npu-daily-journal

| Mező | Érték |
|------|-------|
| ID | `de72595f8c54` |
| Schedule | `0 8 * * *` (minden nap 08:00) |
| Profil | `npu-agent` |
| Skill | `foundry-npu` |
| Deliver | `local` |
| Státusz | enabled, next: 2026-05-31 08:00 |

**Mit csinál:** Qwen2.5-7B NPU-n naplóbejegyzést ír az Obsidian vault-ba
(`C:\Users\istva\Documents\gaiagent\gaiagent\ai\naplo\YYYY-MM-DD.md`)

**Feltétel:** Foundry service (:5272) + LiteLLM proxy (:4001) futnia kell 08:00-kor.

### Manuális futtatás
```powershell
hermes cron run npu-daily-journal
```

### Kezelés
```powershell
hermes cron list
hermes cron pause npu-daily-journal
hermes cron resume npu-daily-journal
```

---

## Kapcsolódó cron job-ok (NPU-t érintő)

### daily-system-reindex
- Schedule: `0 3 * * *`
- Script: `run_incremental_index.py` (ChromaDB NPU indexer)
- Státusz: **ERROR** — timeout 120s után (ChromaDB lassú)
- Fix: timeout növelés vagy `--incremental --batch-size 10` flag

### daily-vault-health
- Schedule: `0 6 * * *`
- Script: `vault_health_check.py`
- Státusz: **ERROR** — script path mismatch
- Fix: ellenőrizd a script elérési útját

### hermes-best-practices-sync
- Schedule: `0 6 * * 1` (hétfőnként)
- Model: `google/gemini-2.5-flash` (OpenRouter)
- NPU nem érintett, de foundry config auditot végez

---

## Startup sorend (hogy a cron job-ok működjenek)

```powershell
# 1. Foundry service (modell betöltés ~30-60s)
cd C:\AI\apps\Foundry
$env:FOUNDRY_MODEL = 'qwen2.5-7b'
.\start-foundry.ps1 --setup-only

# 2. LiteLLM proxy
cd C:\AI\apps\litellm-win
.\start.ps1

# 3. Hermes (cron futtatja a job-okat)
hermes
```
