# NPU Indexer dokumentáció
# Forrás: C:\Users\istva\AppData\Local\hermes\scripts\NPU_INDEXER_README.md

## system_doc_indexer_npu.py — NPU-optimalizált ChromaDB indexer

**Script helye:** `C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py`
**Python:** `C:\Users\istva\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`

### Teljesítmény

| Metrika | CPU verzió | NPU batch verzió |
|---------|-----------|-----------------|
| Embedding hívások | 28.780 db (1/chunk) | ~68 db (25/chunk) |
| Időtartam | ~12 óra | ~5-8 perc |
| CPU hőmérséklet | 90°C | 60-70°C |

**Gyorsulás oka:** Ollama `/api/embed` batch endpoint — 25 chunk/kérés.

### Indexelt scope (alapértelmezett vault-only)

| Label | Mappa | Fájlok |
|-------|-------|--------|
| VAULT | `C:\Users\istva\Documents\gaiagent\gaiagent` | 293 |
| HERMES-skills | `C:\Users\istva\AppData\Local\hermes\skills` | 506 |
| HERMES-config | `C:\Users\istva\AppData\Local\hermes` | 33 |
| **Összesen** | | **832** |

### Kimenet

ChromaDB: `C:\Users\istva\Documents\gaiagent\chromadb_data\`
Collection: `gaiagent_system_docs` (bge-m3, 1024 dim)

### Használat

```powershell
$py = 'C:\Users\istva\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe'

# Első indexelés
& $py C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py

# Napi karbantartás (inkrementális)
& $py C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py --incremental

# Teljes újraépítés
& $py C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py --force

# Száraz futtatás
& $py C:\Users\istva\AppData\Local\hermes\scripts\system_doc_indexer_npu.py --dry-run
```

### Cron integrációs problémák (2026-05-31)

- `daily-system-reindex` — **TIMEOUT** 120s-nál: a `run_incremental_index.py` wrapper lassú
- Fix: cron `script` mező átírása közvetlenül `system_doc_indexer_npu.py --incremental`-ra,
  vagy a Hermes cron timeout növelése

### Feltétel

Ollama service fut + bge-m3 modell elérhető:
```powershell
ollama serve
ollama pull bge-m3
```
