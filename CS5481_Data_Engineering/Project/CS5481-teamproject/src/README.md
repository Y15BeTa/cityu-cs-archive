# src/

| File | Owner | Purpose |
|---|---|---|
| `prepare.py` | **M1** | Loading, cleaning and A/B chunking |
| `embed_index.py` | **M2** | Document embedding and A/B index build/load/rebuild |
| `vector_store.py` | **M2** | Vector store wrapper and `search()` |
| `retrieval.py` | **M3** | Question embedding, top-k retrieval |
| `generate.py` | **M4** | LLM call, citation checking, no-answer handling |
| `evaluate.py` | **M5** | Batch run, Hit@k and answer accuracy |

Shared entry point `main.py` lives in the repository root.
