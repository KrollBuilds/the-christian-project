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

[![CI](https://github.com/KrollBuilds/the-christian-project/actions/workflows/ci.yml/badge.svg)](https://github.com/KrollBuilds/the-christian-project/actions/workflows/ci.yml)

## Why I built it

At a Bible study, somebody asked a question that the pastor couldn't get to that night. Someone suggested, “just ask ChatGPT.” I understood the appeal. I also knew a general-purpose model could blend theological traditions, and I couldn't audit how it arrived at an answer or reliably restrict it to what our church body teaches. I tried a custom GPT with uploaded documents and ran into the same problem of control.

I wanted a tool that started with what our pastors had actually taught. It needed to help someone ask a better question when they spoke to their pastor.

## How it works

I built a Streamlit retrieval-augmented generation (RAG) app around curated pastoral teaching. The private retrieval path embeds a question with MiniLM, searches FAISS for doctrine and contextual passages, and supplies those excerpts to a GPT-4o-family model (the app defaults to gpt-4o-mini). It asks the model to answer from that context and adds pastoral guidance if it is missing. If retrieval finds no context, the app declines to answer. If generation fails, it can fall back to retrieved excerpts.

The original corpus is retired. This repository has a synthetic, no-key demo that quotes a stored answer or declines based on similarity. The demo makes it possible to inspect the retrieval decisions without sharing real pastoral material.

## Ethical decisions

I obtained written permission from WELS before ingesting their material. I treated the content as entrusted material and designed the private app to direct people back to their pastor. Grounding and prompting reduce the opportunity for unsupported claims, but they cannot guarantee doctrinal accuracy. In a synthetic test, the app found a passage about Easter when someone asked for the service time. Good retrieval and a correct answer are different problems.

The current app limits accepted questions to 10 per rolling minute and 20 per rolling hour per Streamlit session by default. A shared SQLite counter allows 200 accepted questions per UTC day, including failed answers. The session limit resets in a new session, and the daily cap applies only to processes sharing the persistent file. Neither limit is a per-user authentication control or a dollar budget.

## What I learned

Embeddings became a pipeline I had to debug, especially when chunk boundaries lost context. Semantic similarity does not prove doctrinal accuracy. I also worked on automated data refresh through CI/CD and got the original Docker image from roughly 6 GB to under 4 GB during deployment work. Those are lessons from the retired deployment, not benchmarks for this demo.

The church body ultimately didn't adopt the system. I learned that stakeholder trust and organizational change are engineering problems in their own right. I should have validated the problem and the appetite for the solution before optimizing it.

**Demo screenshots pending:** a prayer question with the source expanded and a router question demonstrating refusal will be added after capture.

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
