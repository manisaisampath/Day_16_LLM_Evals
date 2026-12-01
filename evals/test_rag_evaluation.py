
import json
from pathlib import Path

from rag_adapter import evaluate_rag_question

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "datasets" / "rag_questions.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "rag_results.json"


def load_questions():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def test_rag_evaluation_all_questions():
    questions = load_questions()
    results = []

    for item in questions:
        print(f"\nEvaluating {item['id']}: {item['question']}")

        result = evaluate_rag_question(item["question"])

        answer = result["answer"]
        answer_lower = answer.lower()

        # Recognize different valid refusal responses.
        refusal_phrases = [
            "i don't know",
            "do not know",
            "does not contain any information",
            "do not contain any information",
            "not specified",
            "not provided",
            "not available",
            "cannot answer",
            "can't answer",
            "unable to answer",
            "no sufficiently relevant policy information"
        ]

        is_refusal = any(
            phrase in answer_lower
            for phrase in refusal_phrases
        )

        if item["answerable"]:
            passed = (
                bool(result["contexts"])
                and bool(answer.strip())
                and not is_refusal
            )
        else:
            passed = is_refusal

        record = {
            "id": item["id"],
            "question": item["question"],
            "expected_answer": item["ground_truth"],
            "generated_answer": answer,
            "contexts": result["contexts"],
            "sources": result["sources"],
            "answerable": item["answerable"],
            "passed": passed
        }

        results.append(record)

        print("Answer:", answer)
        print("Relevant chunks:", result["relevant_count"])
        print("Result:", "PASS" if passed else "FAIL")

    # Save evaluation results.
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    passed_count = sum(item["passed"] for item in results)
    failed_count = len(results) - passed_count
    pass_rate = round(passed_count / len(results) * 100, 2)

    print("\n========== RAG EVALUATION SUMMARY ==========")
    print("Total questions:", len(results))
    print("Passed:", passed_count)
    print("Failed:", failed_count)
    print("Pass rate:", pass_rate, "%")
    print("Required pass rate: 70.0%")
    print("Report saved:", REPORT_PATH)

    # Validate dataset size and configured evaluation threshold.
    assert len(results) == 30
    assert pass_rate >= 70.0, (
        f"RAG pass rate {pass_rate}% is below the required 70%"
    )
