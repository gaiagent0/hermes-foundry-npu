# NPU Modellek — Foundry Local / vivo2

## Jelenlegi katalógus (2026-05-31)

### Letöltött modellek (E:\models\foundry\)

| Alias | Variant ID | Device | Tool Calling | Méret | Státusz |
|-------|-----------|--------|-------------|-------|---------|
| `qwen2.5-7b` | `qwen2.5-7b-instruct-qnn-npu:2` | NPU | YES | 2.8 GB | LETÖLTVE |
| `deepseek-r1-7b` | `deepseek-r1-distill-qwen-7b-qnn-npu:2` | NPU | NO | 3.7 GB | LETÖLTVE |
| `phi-3-mini-4k` | `Phi-3-mini-4k-instruct-generic-cpu:3` | CPU | NO | 2.5 GB | LETÖLTVE |

### Elérhető NPU modellek (Foundry katalógus)

| Alias | Variant ID | Device | Tool Calling | Méret |
|-------|-----------|--------|-------------|-------|
| `qwen2.5-1.5b` | `qwen2.5-1.5b-instruct-qnn-npu:2` | NPU | YES | ~1 GB |
| `phi-4-mini-reasoning` | `Phi-4-mini-reasoning-qnn-npu` | NPU | NO | 2.78 GB |
| `deepseek-r1-14b` | `deepseek-r1-distill-qwen-14b-qnn-npu` | NPU | NO | 7.12 GB |

## Modell kiválasztási útmutató

```
Agent feladat (tool calling kell)?
  YES → qwen2.5-7b  (NPU, tool_choice=required megbízható)
  NO  → deepseek-r1-7b  (NPU, CoT reasoning, hosszabb gondolkodás)

Kis memória / gyors?
  → qwen2.5-1.5b  (NPU, tool calling, ~1 GB)

CPU fallback kell?
  → phi-3-mini-4k  (CPU, kontextus: 4K)
```

## Teljesítmény benchmarks (vivo2, WiFi, mért)

| Modell | Első válasz | Tok/s (becsült) | Context | Mód |
|--------|------------|-----------------|---------|-----|
| Qwen2.5-7B NPU | 3-5s | 15-25 | 28672 | chat |
| DeepSeek-R1-7B NPU | 2-4s | 20-30 | 32768 | reasoning |
| Phi-3-mini-4k CPU | 8-15s | 5-10 | 4096 | chat |

*Tok/s pontos mérése nem lehetséges 0.8.119-ben (usage.completion_tokens=0 bug)*

## Modell lifecycle parancsok

```powershell
# Lista
foundry model list

# Letöltés
foundry model download qwen2.5-7b
foundry model download deepseek-r1-7b

# Betöltés NPU-ra (service-en belül)
foundry model load qwen2.5-7b

# Modell váltás
foundry model unload deepseek-r1-7b
foundry model load qwen2.5-7b

# Cache törlés
foundry cache remove phi-3-mini-4k

# Cache hely
foundry cache cd E:\models\foundry
```

## Model fájl struktúra (deepseek-r1-7b példa)

```
E:\models\foundry\
  deepseek-r1-distill-qwen-7b-qnn-npu-2\v2\
    deepseek_r1_7b_cb_1.bin   0.825 GB  ─┐
    deepseek_r1_7b_cb_2.bin   0.825 GB   │  QNN context binary-k
    deepseek_r1_7b_cb_3.bin   0.825 GB   │  (Hexagon HTP-re kompilálva)
    deepseek_r1_7b_cb_4.bin   0.825 GB  ─┘
    deepseek_r1_7b_ctx_v1.0.onnx_ctx.onnx
    deepseek_r1_7b_iter_v1.0.onnx_ctx.onnx
    deepseek_r1_7b_embeddings_quant_v1.0.onnx  0.341 GB
    deepseek_r1_7b_head_quant_v1.0.onnx        0.341 GB
```

## LiteLLM model mapping

```yaml
# litellm_config.yaml — model_name → variant_id
foundry-npu           → openai/qwen2.5-7b-instruct-qnn-npu:2
foundry-npu-deepseek  → openai/deepseek-r1-distill-qwen-7b-qnn-npu:2
```

## Hermes modell hivatkozás

```
# Hermes CLI-ben:
/model custom:foundry-npu          # LiteLLM proxy-n át (Qwen2.5-7B)
/model custom:foundry-npu (direct) # :5272 közvetlen (főprofil)

# Python delegate_task-ban:
model="openai/qwen2.5-7b-instruct-qnn-npu:2"
api_base="http://localhost:4001/v1"
```
