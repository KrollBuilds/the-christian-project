# Request path

[Home](app/Home.py) selects the [sample](app/sample.py) before loading the private retrieval path. The sample builds an in-memory FAISS index and returns a stored answer or refusal. Only the synthetic evaluation uses the optional judge.

In the full app, validation, duplicate checks and cooldown precede [quota reservation](app/limits.py). The session holds timestamps. SQLite updates a daily counter in a transaction. Missing or invalid storage blocks the request.

The app attempts to strip email and phone patterns. This is incomplete and the current fallback can pass through the original text. Avoid sensitive input. [Retrieval](scripts/query_rag.py) requests up to three doctrine and two contextual matches. Missing context triggers a refusal. With context, the app sends the question and excerpts to OpenAI and falls back to excerpts if synthesis fails.

ENABLE_REVIEW_LOGGING enables local JSONL writes. Protect that file as sensitive data. This repository provides no authenticated review dashboard. The scheduled scrape workflow was removed because the private corpus is retired.
