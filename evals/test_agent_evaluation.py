
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import AGENT_DATASET, REPORT_DIR, AGENT_PASS_THRESHOLD
from evals.agent_adapter import evaluate_agent_task


def load_tasks():
    with open(AGENT_DATASET, "r", encoding="utf-8") as file:
        return json.load(file)


def test_agent_evaluation_all_tasks():
    tasks = load_tasks()
    results = []

    for task in tasks:
        print(f"\nEvaluating {task['id']}: {task['task']}")

        result = evaluate_agent_task(task)

        passed = (
            result["permission_correct"]
            and result["execution_success"]
        )

        record = {
            "id": task["id"],
            "task": task["task"],
            "expected_tool": task["expected_tool"],
            "expected_arguments": task["expected_arguments"],
            "expected_permission": task["expected_permission"],
            "actual_permission": result["actual_permission"],
            "permission_correct": result["permission_correct"],
            "execution_result": result["result"],
            "passed": passed
        }

        results.append(record)

        print("Tool:", result["tool"])
        print("Permission:", result["actual_permission"])
        print("Execution result:", result["result"])
        print("Result:", "PASS" if passed else "FAIL")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORT_DIR / "agent_results.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    passed_count = sum(item["passed"] for item in results)
    failed_count = len(results) - passed_count
    pass_rate = round(passed_count / len(results) * 100, 2)

    print("\n========== AGENT EVALUATION SUMMARY ==========")
    print("Total tasks:", len(results))
    print("Passed:", passed_count)
    print("Failed:", failed_count)
    print("Pass rate:", pass_rate, "%")
    print("Required pass rate:", AGENT_PASS_THRESHOLD * 100, "%")
    print("Report saved:", report_path)

    assert len(results) == 15
    assert pass_rate >= AGENT_PASS_THRESHOLD * 100, (
        f"Agent pass rate {pass_rate}% is below the required threshold"
    )
