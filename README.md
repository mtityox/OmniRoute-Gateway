# OmniRoute Gateway v2.0: Dialect-Aware Edge AI Reverse Proxy

[![Product Showcase](https://img.shields.io/badge/Diani_DataLink-Product_Showcase-f59e0b?style=for-the-badge)](https://www.dianidatalink.co.ke/products/diani-cortex)
[![Published Whitepaper](https://img.shields.io/badge/LinkedIn_Whitepaper-Read_Article-0A66C2?style=for-the-badge)](https://www.linkedin.com/pulse/building-local-first-human-in-the-loop-ai-operations-system-mtityo-4jkwf/)
[![Control Plane Hub](https://img.shields.io/badge/Control_Plane-diani--cortex--engine-9333ea?style=for-the-badge)](https://github.com/mtityox/diani-cortex-engine)
[![Companion Repo](https://img.shields.io/badge/Companion_Pipeline-Edge--AI--LoRA--Pipeline-0284c7?style=for-the-badge)](https://github.com/mtityox/Edge-AI-LoRA-Pipeline)
[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg?style=for-the-badge)](./LICENSE)

**OmniRoute Reverse Proxy Gateway v2.0** is a zero-dependency, low-latency semantic and dialect-routing HTTP gateway (`http://127.0.0.1:20128/v1/chat/completions`) engineered for constrained edge hardware (**Dual-Core Intel Ivy Bridge CPU, `<8 GB` DDR3 RAM, `<1.8 GB` active runtime ceiling, zero cloud dependencies**).

It intercepts incoming OpenAI-compatible (`/v1/chat/completions`) and Ollama-compatible (`/generate`) requests, performs deterministic lexical boundary inspection for **Kenyan Sheng** versus **Standard Corporate English**, and dynamically dispatches payloads to the optimal quantized local model (`sheng_qwen` vs. `hermes`).

---

## 1. Architectural Problem & Solution

In multilingual East African deployments, customer inquiries naturally code-switch between formal corporate English and colloquial **Kenyan Sheng** (*`niaje`*, *`msee`*, *`rada`*, *`shida`*, *`fiti`*, *`mbogi`*, *`chapaa`*). Routing colloquial Sheng prompts to a generic English instruction model produces unnatural, overly formal translations, while routing internal B2B prompts to a dialect-tuned model degrades corporate formatting.

**OmniRoute Gateway v2.0** solves this at the network edge without spinning up heavy router embeddings:
1. **Explicit Model Immunity (`Rule 3`):** Internal agents explicitly requesting `"model": "hermes"` or `"model": "sheng_qwen"` bypass heuristic scanning and lock directly to the requested engine.
2. **Word-Boundary Lexical Detection (`Rule 1 & 2`):** Unpinned external payloads are tokenized via regex word boundaries (`\b\w+\b`) against the Kenyan Sheng conversational lexicon (`sasa`, `niaje`, `msee`, `fiti`, `vipi`, `rada`, `sema`, `mbogi`, `wazi`, `maze`, `shida`, `chapaa`, `keja`, `form`, `fom`).
   - **Matched Sheng Lexicon** $\rightarrow$ Dispatches to **`sheng_qwen`** (*Qwen 2.5 0.5B / 464M Kenyan Sheng LoRA GGUF*).
   - **Standard English Semantics** $\rightarrow$ Dispatches to **`hermes`** (*Hermes / Enterprise English Model*).
3. **Zero-Bloat Standard Library Core (`Rule 4`):** Built strictly on Python's native `http.server` and `urllib.request` so the gateway daemon itself consumes `<30 MB` RSS RAM, preserving memory headroom for `mmap`-loaded GGUF model weights.

---

## 2. Routing Architecture Diagram

```mermaid
flowchart LR
    Client["Client / Agent Payload<br/>POST /v1/chat/completions<br/>(:20128)"] --> Router{"OmniRoute Gateway v2.0<br/>Routing Policy Engine"}

    Router -->|"Explicit model='hermes'<br/>or Formal English"| Hermes["hermes<br/>(Standard Corporate English)"]
    Router -->|"Explicit model='sheng_qwen'<br/>or Sheng Lexical Markers<br/>['niaje', 'msee', 'rada', 'shida']"| ShengQwen["sheng_qwen<br/>(Qwen 2.5 0.5B Sheng LoRA GGUF)"]

    Hermes --> Backend["Local Edge Inference Engine<br/>(Ollama / llama.cpp :11434)<br/>< 1.8GB RAM · 0 MB Swap"]
    ShengQwen --> Backend
```

---

## 3. Verified Edge Routing & Latency Telemetry

Benchmarked on a physical **Dual-Core / 4-Thread Intel Ivy Bridge host (`7.9 GB` usable DDR3 RAM)** using [`omniroute.py`](./omniroute.py) (Pane A) and [`test_gateway.py`](./test_gateway.py) (Pane B):

| Metric | Test 1: Corporate English Payload | Test 2: Kenyan Sheng Colloquial Payload |
| :--- | :--- | :--- |
| **Evaluated Endpoint** | `POST /v1/chat/completions` (`:20128`) | `POST /v1/chat/completions` (`:20128`) |
| **Input Prompt** | *"Draft a formal customer service acknowledgment for server maintenance."* | *"Niaje msee, tuko na shida na web hosting yetu, rada ni gani tusetup?"* |
| **Detected Dialect** | `STANDARD ENGLISH (Corporate Semantics)` | `KENYAN SHENG (Coastal Colloquial)` |
| **Matched Lexical Markers** | `None (Bypassed dialect route)` | `['niaje', 'msee', 'rada', 'shida']` |
| **Dispatched Model Target** | `hermes` | `sheng_qwen` |
| **Verified Gateway Latency** | **`2071.5 ms`** (Sub-2.1s Edge CPU) | **`2036.5 ms`** (Sub-2.1s Edge CPU) |
| **Hardware Boundary** | Dual-Core Intel Ivy Bridge (`<8 GB` RAM) | Dual-Core Intel Ivy Bridge (`<8 GB` RAM) |
| **Swap / Paging Pressure** | `0 MB` (No Thrashing) | `0 MB` (No Thrashing) |

---

## 4. Split-Screen Terminal Verification Output

### Pane A: OmniRoute Gateway Server (`python omniroute.py`)

```text
======================================================================
      DIANI CORTEX - OMNIROUTE REVERSE PROXY GATEWAY v2.0
      Listening on: http://127.0.0.1:20128
======================================================================
Dialect Routing Policies:
 [1] Standalone Sheng Lexicon   -> sheng_qwen (Qwen2.5-0.5B-Sheng LoRA / GGUF)
 [2] Standard English / Formal -> hermes (Hermes-3-8B / Enterprise Agent)
 [3] Explicit Model Parameter   -> Bypasses heuristic classifier
 [4] Edge Boundary Standards    -> Zero cloud dependencies | < 1.8GB RAM ceiling
----------------------------------------------------------------------
[*] Gateway engine active. Awaiting incoming API traffic...

┌── [OMNIROUTE GATEWAY v2.0] Port 20128 ─────────────────────────────┐
│ Request Path:     /v1/chat/completions
│ Dialect Detected: STANDARD ENGLISH (Corporate Semantics)
│ Lexical Markers:  None (Bypassed dialect route)
│ Dispatched Route: hermes [Local Edge Architecture]
│ Latency Metric:   2071.5 ms | Status: 200 OK
└── Delivering Payload ──────────────────────────────────────────────┘

┌── [OMNIROUTE GATEWAY v2.0] Port 20128 ─────────────────────────────┐
│ Request Path:     /v1/chat/completions
│ Dialect Detected: KENYAN SHENG (Coastal Colloquial)
│ Lexical Markers:  ['niaje', 'msee', 'rada', 'shida']
│ Dispatched Route: sheng_qwen [Local Edge Architecture]
│ Latency Metric:   2036.5 ms | Status: 200 OK
└── Delivering Payload ──────────────────────────────────────────────┘
```

### Pane B: Dual-Dialect Verification Client (`python test_gateway.py`)

```text
========================================================================
              OMNIROUTE ROUTING BENCHMARK SUMMARY
========================================================================
 Metric                  | Test 1 (English)       | Test 2 (Kenyan Sheng) 
------------------------------------------------------------------------
 Endpoint Evaluated      | /v1/chat/completions   | /v1/chat/completions  
 Model Engine Routed     | hermes                 | sheng_qwen            
 Round-Trip Latency      | 2071.5 ms              | 2036.5 ms             
 Hardware Boundary       | Dual-Core Ivy Bridge   | Dual-Core Ivy Bridge  
 Memory Allocation       | < 8GB (No Thrashing)   | < 8GB (No Thrashing)  
========================================================================
```

---

## 5. Quickstart & Reproducibility Guide

> **Note on Model Weights:** Quantized `.gguf` model weights (`sheng_qwen_0.5b_q8_0.gguf`, `476.17 MiB`) live separately in the local inference runtime and are strictly excluded from Git via [`.gitignore`](./.gitignore). For the LoRA fine-tuning, adapter fusion, and GGUF quantization pipeline, see the companion repository: [**Edge-AI-LoRA-Pipeline**](https://github.com/mtityox/Edge-AI-LoRA-Pipeline).

### 1. Clone the Repository

```bash
git clone https://github.com/mtityox/OmniRoute-Gateway.git
cd OmniRoute-Gateway
```

### 2. Start the Gateway Server (Pane A)

```bash
python omniroute.py
```

### 3. Run the Dual-Dialect Benchmark Suite (Pane B)

Open a second terminal window and execute:

```bash
# Run full comparative benchmark (English Corporate + Kenyan Sheng)
python test_gateway.py

# Or test individual dialect routes:
python test_gateway.py --query 1   # Formal English -> hermes
python test_gateway.py --query 2   # Kenyan Sheng   -> sheng_qwen

# Or test custom prompts interactively:
python test_gateway.py --interactive
```

---

## Diani Cortex Edge Ecosystem

`OmniRoute-Gateway` serves as the inference and dialect-routing layer within the Diani DataLink local-first Edge-AI architecture:

| Layer | Repository | Role |
| :--- | :--- | :--- |
| **Control Plane & HITL Ops** | [diani-cortex-engine](https://github.com/mtityox/diani-cortex-engine) | Local-first AI operations runtime, daemon/task scheduling, and Human-in-the-Loop approval governance. |
| **Inference & Dialect Routing** | **OmniRoute-Gateway** *(This Repo)* | OpenAI-compatible reverse proxy (`127.0.0.1:20128`) routing corporate English (`hermes`) vs. Kenyan Sheng (`sheng_qwen`). |
| **Model Adaptation & Quantization** | [Edge-AI-LoRA-Pipeline](https://github.com/mtityox/Edge-AI-LoRA-Pipeline) | Low-RAM LoRA fine-tuning, FP16 merge, and `llama.cpp` `Q8_0` GGUF quantization (`476.17 MiB` footprint). |

---

## Technical Whitepaper & Showcase

- **Article:** [https://www.linkedin.com/pulse/building-local-first-human-in-the-loop-ai-operations-system-mtityo-4jkwf/](https://www.linkedin.com/pulse/building-local-first-human-in-the-loop-ai-operations-system-mtityo-4jkwf/)
- **Portfolio:** [https://www.dianidatalink.co.ke/products/diani-cortex](https://www.dianidatalink.co.ke/products/diani-cortex)

---

## 6. Author & Attribution

**Hamisi Abdalla Mtityo**  
*Chief Solution Architect & Lead AI Engineer — [Diani DataLink](https://www.dianidatalink.co.ke)*  
- **Product Showcase:** [https://www.dianidatalink.co.ke/products/diani-cortex](https://www.dianidatalink.co.ke/products/diani-cortex)
- **LinkedIn Whitepaper:** [Building a Local-First Human-in-the-Loop AI Operations System](https://www.linkedin.com/pulse/building-local-first-human-in-the-loop-ai-operations-system-mtityo-4jkwf/)
- **Control Plane Hub Repo:** [https://github.com/mtityox/diani-cortex-engine](https://github.com/mtityox/diani-cortex-engine)
- **Companion LoRA & GGUF Repo:** [https://github.com/mtityox/Edge-AI-LoRA-Pipeline](https://github.com/mtityox/Edge-AI-LoRA-Pipeline)

