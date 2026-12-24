# Synthetic evaluation

2026-12-23 UTC · Candidate labels pending owner review.
Embedding: sentence-transformers/all-MiniLM-L6-v2 at 1110a243fdf4706b3f48f1d95db1a4f5529b4d41. CPU IndexFlatIP 919f24fff7f8, 384 dimensions.
40 Q&A pairs, one vector per pair. Generation: top passage verbatim, no generation model.
Judge: not run (use --judge for paid scoring).

| Metric | Result |
| --- | ---: |
| Recall@5 (48 answerable) | 1.000 |
| MRR@5 | 0.969 |
| Correct refusals | 11/12 |
| False refusals | 5/48 |
| Median warm encoding + search (60 queries) | 9.80 ms |
| Supported answers | unmeasured |

## Wrong first answers or refusal decisions

- Can I earn God's favor by doing enough good? → vocation
- Should I feel guilty if I cannot give money at church? → refused
- How do Christians reconcile after a fight? → refused
- How should I welcome a newcomer to worship? → refused
- What is the good news Christians talk about? → refused
- Why are branches carried on Palm Sunday? → refused
- Is a silent prayer still a prayer? → silence
- Why is time off for worship important? → silence
- What time is the Easter service at this parish? → easter

A quote can be supported and still answer the wrong question. This does not test private data or live synthesis.
