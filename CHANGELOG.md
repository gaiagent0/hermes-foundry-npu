# Changelog — hermes-foundry-npu

## [1.1.0] - 2026-05-31

### Fixed
- README: `sk-win-vivo2` LiteLLM master key eltávolítva (placeholder-re cserélve)
- `.gitignore`: `check_secrets.py` kizárva

### Added
- `docs/INTEGRATION.md`: Windows Task Scheduler startup példa
- `CHANGELOG.md`: verziókövetes

---

## [1.0.0] - 2026-05-31

### Added
- Foundry Local v0.8.119 telepítés és konfiguráció (port 5272, cache E:\models\foundry)
- QNN Execution Provider regisztrálás (Hexagon v73 HTP)
- `deepseek-r1-distill-qwen-7b-qnn-npu:2` letöltve és tesztelve (3.7 GB)
- `qwen2.5-7b-instruct-qnn-npu:2` — agent modell (tool calling)
- `foundry/app.py` — foundry-local-sdk-winml alapú bridge
- `foundry/start-foundry.ps1` — service indítószkript SDK auto-check-kel
- `foundry/test_api.py` — REST API + tool calling teszt
- `skill/SKILL.md` — Hermes foundry-npu skill (OWL v1.1.0)
- `profiles/npu-agent/` — dedikált Hermes profil (SOUL, config, README)
- `config/hermes-custom-providers.yaml` — főprofil custom_providers blokk
- `config/litellm-foundry-excerpt.yaml` — LiteLLM proxy modell definíciók
- `cron/npu-daily-journal.json` — napi napló cron job (08:00, Qwen NPU)
- `cron/README.md` — cron job dokumentáció és startup sorrend
- `scripts/NPU_INDEXER.md` — ChromaDB NPU-indexer dokumentáció
- `docs/ARCHITECTURE.md` — teljes rendszerterv ASCII diagrammal
- `docs/MODELS.md` — NPU modell táblázat, lifecycle parancsok
- `docs/TROUBLESHOOTING.md` — hibaelhárítási útmutató
- `docs/INTEGRATION.md` — 8 integrációs minta (Hermes, LiteLLM, Bifrost, fcc, SDK, cron)

### Known Issues
- Foundry CLI v0.8.119 (v1.2.0 nem elérhető winget-en)
- `foundry cache list` → 500 Internal Server Error (0.8.119 bug)
- `usage.completion_tokens` = 0 REST válaszban (0.8.119 bug)
- Modell load után ~5-10s warmup szükséges
