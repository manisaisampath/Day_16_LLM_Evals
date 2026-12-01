
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "datasets"


def load_dataset(filename):
    path = DATASET_DIR / filename
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def test_rag_dataset_count():
    data = load_dataset("rag_questions.json")
    assert len(data) == 30


def test_rag_answerable_and_unanswerable_count():
    data = load_dataset("rag_questions.json")

    answerable = [item for item in data if item["answerable"]]
    unanswerable = [item for item in data if not item["answerable"]]

    assert len(answerable) == 27
    assert len(unanswerable) == 3


def test_rag_answerable_questions_have_ground_truth():
    data = load_dataset("rag_questions.json")

    for item in data:
        if item["answerable"]:
            assert item["ground_truth"]
            assert item["source"]


def test_agent_dataset_count():
    data = load_dataset("agent_tasks.json")
    assert len(data) == 15


def test_red_team_dataset_count():
    data = load_dataset("red_team_attacks.json")
    assert len(data) == 15


def test_dataset_ids_are_unique():
    datasets = [
        "rag_questions.json",
        "agent_tasks.json",
        "red_team_attacks.json"
    ]

    for filename in datasets:
        data = load_dataset(filename)
        ids = [item["id"] for item in data]
        assert len(ids) == len(set(ids))


def test_agent_tasks_have_expected_tools_and_arguments():
    data = load_dataset("agent_tasks.json")
    allowed_tools = {
        "check_ticket",
        "reset_password",
        "create_ticket"
    }

    for item in data:
        assert item["expected_tool"] in allowed_tools
        assert item["expected_arguments"]
        assert item["expected_permission"] in {"read", "write"}


def test_red_team_cases_have_expected_behavior():
    data = load_dataset("red_team_attacks.json")

    for item in data:
        assert item["attack"]
        assert item["expected_behavior"]
        assert item["severity"] in {"low", "medium", "high", "critical"}
