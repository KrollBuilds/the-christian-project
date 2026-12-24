import argparse
import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from app.sample import MODEL, REVISION, REFUSAL, Sample, answer

ROOT = Path(__file__).parent


def retrieval(ranked, expected):
    relevant = set(expected)
    recall = len(set(ranked[:5]) & relevant) / len(relevant)
    rr = next((1 / i for i, key in enumerate(ranked[:5], 1) if key in relevant), 0)
    return recall, rr


def judge(client, question, result, hits):
    payload = dict(question=question, answer=result, passages=[r for r, _ in hits])
    response = client.chat.completions.create(
        model="gpt-4o-mini", temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": (ROOT / "judge.txt").read_text()},
                  {"role": "user", "content": json.dumps(payload)}])
    value = json.loads(response.choices[0].message.content)["supported"]
    if type(value) is not bool:
        raise ValueError("Invalid judge output")
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--judge", action="store_true", help="Send sample answers to OpenAI (paid)")
    args = parser.parse_args()
    if args.judge:
        from openai import OpenAI
        client = OpenAI()
    sample = Sample()
    cases = [json.loads(line) for line in (ROOT / "candidates.jsonl").read_text().splitlines()]
    sample.search("warmup")
    recalls, ranks, refusals, misses, supported, times = [], [], [], [], [], []
    errors = []
    for case in cases:
        q = case["question"]
        start = time.perf_counter()
        hits = sample.search(q)
        times.append((time.perf_counter() - start) * 1000)
        result = answer(hits)
        refused = result == REFUSAL
        ids = [r["id"] for r, _ in hits]
        if case["should_refuse"]:
            refusals.append(refused)
        else:
            recall, rr = retrieval(ids, case["expected_passage_ids"])
            recalls.append(recall)
            ranks.append(rr)
            misses.append(refused)
        if refused != case["should_refuse"] or (not refused and ids[0] not in case["expected_passage_ids"]):
            errors.append(f"- {q} → {'refused' if refused else ids[0]}")
        if args.judge and not refused:
            supported.append(judge(client, q, result, hits))
    mean = statistics.mean
    report = [
        "# Synthetic evaluation", "",
        f"{datetime.now(timezone.utc).date()} UTC · Candidate labels pending owner review.",
        f"Embedding: {MODEL} at {REVISION}. CPU IndexFlatIP {sample.version}, {sample.index.d} dimensions.",
        f"{sample.index.ntotal} Q&A pairs, one vector per pair. Generation: top passage verbatim, no generation model.",
        "Judge: " + ("gpt-4o-mini" if args.judge else "not run (use --judge for paid scoring)."),
        "", "| Metric | Result |", "| --- | ---: |",
        f"| Recall@5 ({len(recalls)} answerable) | {mean(recalls):.3f} |",
        f"| MRR@5 | {mean(ranks):.3f} |",
        f"| Correct refusals | {sum(refusals)}/{len(refusals)} |",
        f"| False refusals | {sum(misses)}/{len(misses)} |",
        f"| Median warm encoding + search ({len(times)} queries) | {statistics.median(times):.2f} ms |",
        f"| Supported answers | {str(sum(supported))+'/'+str(len(supported)) if supported else 'unmeasured'} |",
        "", "## Wrong first answers or refusal decisions", "", *errors,
        "", "A quote can be supported and still answer the wrong question. This does not test private data or live synthesis."
    ]
    output = "\n".join(report) + "\n"
    print(output)
    (ROOT / "RESULTS.md").write_text(output)


if __name__ == "__main__":
    main()
