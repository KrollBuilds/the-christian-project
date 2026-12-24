---
title: The Christian Project
emoji: ✝️
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
license: mit
---

# The Christian Project

I built a Streamlit Q&A app to see when retrieval helps with a faith question and when it should stay quiet. The demo uses fictional material. It can find a passage about Easter and still miss that someone asked what time the service starts.

## Getting started

Use Python 3.12 and Make. The first run downloads the embedding model. No OpenAI key is needed for the demo.

```sh
git clone https://github.com/KrollBuilds/the-christian-project.git
cd the-christian-project
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
make demo
```

Open the local address Streamlit prints. Ask “Can I pray without words?” and expand the matches. Then try “How do I reset a router?” The demo quotes the closest synthetic answer if its cosine score reaches 0.50. It otherwise declines. The [sample](data/sample/passages.jsonl) contains no WELS material.

## Evaluation

Run `python -m pytest -q` and `python -m evals.run`. The [candidate questions](evals/candidates.jsonl) still need review. On the [sample run](evals/RESULTS.md), Recall@5 was 1.000 and MRR@5 was 0.969. The demo refused 11 of 12 outside questions and incorrectly refused 5 of 48 answerable ones.

The sample indexes 40 whole Q&A pairs without overlap. MiniLM produces 384-dimensional normalized vectors for FAISS IndexFlatIP. Median warm CPU encoding and lookup took 9.80 ms in that run. The sample makes no paid model requests. I haven’t measured production costs or live answer quality.

`python -m evals.run --judge` uses OPENAI_API_KEY and sends non-refused sample answers and passages to gpt-4o-mini for paid [support checks](evals/judge.txt). This overwrites the results file. It checks support for quotes, not whether a live model answers correctly.

## Private deployment

Supply a trusted, matching combined_faiss.index and combined_metadata.json under `data/processed/vector_store/` using the existing MiniLM pipeline. Keep these files outside version control. Configure OPENAI_API_KEY privately and run `python -m streamlit run app/Home.py` without SAMPLE_DEMO. This path requires separately supplied data.

The app admits up to 10 questions per rolling minute and 20 per rolling hour per Streamlit session. A new session resets those limits. A shared SQLite file caps accepted questions at 200 per UTC day, including failed answers. Set SESSION_HOURLY_LIMIT, DAILY_QUESTION_LIMIT and QUESTION_DB to change these defaults. Only processes sharing that persistent file share the daily cap. It does not enforce a dollar budget or cover separate scripts.

See [architecture and limitations](ARCHITECTURE.md).
