# The Christian Project architecture

## Request path

[Home](app/Home.py) chooses the runtime before loading the private retrieval modules. `SAMPLE_DEMO=1` enters [the sample demo](app/sample.py). It loads fictional Q&A pairs, embeds them locally with MiniLM and builds an in-memory FAISS IndexFlatIP. The normalized query is compared with stored vectors and the demo returns the top stored answer above its 0.50 threshold or a refusal. It shows the closest passages for inspection. The demo uses no OpenAI key. The optional [evaluation judge](evals/run.py) is a separate, explicitly paid path.

In the private Streamlit path, validation, duplicate checks and cooldown precede [quota reservation](app/limits.py). Session timestamps enforce rolling minute and hourly limits. SQLite updates a per-UTC-day counter in a transaction. Invalid quota configuration or a storage error blocks admission.

[Retrieval](scripts/query_rag.py) encodes the question, searches up to three doctrine and two contextual matches and builds an excerpt context. Missing context triggers a refusal. With context, the app sends the question and excerpts to the configured OpenAI model (default gpt-4o-mini). It attempts to sanitize the result and add pastoral guidance. If synthesis fails, the app can fall back to excerpts.

## Key decisions

| Decision | Why and tradeoff |
| --- | --- |
| Retrieval instead of fine-tuning | Keep source text separately inspectable and replace index data without retraining a language model. The generated answer still requires evaluation. |
| Local FAISS instead of a hosted vector database | The index and matching metadata can live alongside the app, with no extra vector database service. They must be trusted and kept in sync. |
| Isolated synthetic demo | Give a reviewer an inexpensive, reproducible retrieval path without access to private teaching or an API key. It quotes stored answers rather than attempting live synthesis. |
| Fail-closed quota admission | A failed quota check stops a question instead of silently admitting it. The SQLite file only coordinates processes that share its storage. |

The private corpus and the scheduled scrape workflow are retired and excluded from the public repository.

## Limitations

- Similarity measures relevance imperfectly. The private retrieval path can return matches even when those excerpts do not answer the question; grounding prompts cannot guarantee an accurate or supported answer. The [candidate evaluation](evals/RESULTS.md) evaluates the synthetic path, not live synthesis.
- Pattern-based email and phone redaction is incomplete. If sanitization fails, the fallback can pass the original input through. Do not enter sensitive information.
- A new Streamlit session resets the rolling limits. The daily counter is an accepted-question quota, not a monetary cap or authenticated per-user limit. Separate scripts are outside these controls.
- `ENABLE_REVIEW_LOGGING` enables local JSONL writes. Protect any such file as sensitive data. This repository provides no authenticated review dashboard.
- The sample does not test the retired private deployment.
