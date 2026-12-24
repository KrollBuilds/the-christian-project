import json
from unittest.mock import Mock

from app.sample import DATA, REFUSAL, answer
from evals.run import ROOT, judge, retrieval


def test_cases():
    rows = [json.loads(line) for line in DATA.read_text().splitlines()]
    keys = {r["id"] for r in rows}
    assert len(rows) == len(keys) == 40
    cases = [json.loads(line) for line in (ROOT / "candidates.jsonl").read_text().splitlines()]
    assert len({c["question"] for c in cases}) == 60
    assert sum(c["should_refuse"] for c in cases) == 12
    for c in cases:
        assert c["category"]
        assert c["should_refuse"] == (not c["expected_passage_ids"])
        assert set(c["expected_passage_ids"]) <= keys


def test_ranking_and_threshold():
    assert retrieval(list("abcdef"), ["b", "f"]) == (0.5, 0.5)
    assert retrieval(["a"], ["b"]) == (0, 0)
    assert answer([]) == REFUSAL
    assert answer([({"answer": "excerpt"}, .5)]) == "excerpt"


def test_judge_contract():
    client = Mock()
    msg = Mock(content='{"supported":false}')
    client.chat.completions.create.return_value.choices = [Mock(message=msg)]
    assert judge(client, "question", "answer", []) is False
